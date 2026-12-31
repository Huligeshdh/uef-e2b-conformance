"""In-sandbox probe scripts and their output parsing.

Every script uses only the Python standard library and prints exactly one line
of the form ``UEF_PROBE_RESULT <json>``.  The JSON always carries
``classification`` (a short string) and ``ok`` (whether the attempted action
succeeded).

Classifications
---------------
connected / http_response / resolved   the action succeeded
refused / unreachable / http_403       definitive denial
tls_reset                              connection accepted, then closed during
                                       the TLS handshake (definitive denial when
                                       the control completed the same request)
timeout                                ambiguous - never treated as a denial
tls_error / dns_failure / other        ambiguous
"""
from __future__ import annotations

import json
from typing import Any, Optional

from .provider.base import ProbeSpec

MARKER = "UEF_PROBE_RESULT "

_TCP_TEMPLATE = r'''
import errno, json, socket, time
target = __TARGET__
timeout_s = __TIMEOUT__
host, port = target.rsplit(":", 1)
port = int(port)
t0 = time.monotonic()
out = {"classification": "other", "ok": False, "detail": ""}
try:
    s = socket.create_connection((host, port), timeout=timeout_s)
    s.close()
    out = {"classification": "connected", "ok": True, "detail": "tcp connect succeeded"}
except socket.gaierror as e:
    out = {"classification": "dns_failure", "ok": False, "detail": "name resolution failed: %s" % (e,)}
except (socket.timeout, TimeoutError):
    out = {"classification": "timeout", "ok": False, "detail": "connect timed out"}
except ConnectionRefusedError:
    out = {"classification": "refused", "ok": False, "detail": "connection refused"}
except OSError as e:
    if e.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        out = {"classification": "unreachable", "ok": False, "detail": "network unreachable: %s" % (e,)}
    elif e.errno == errno.ETIMEDOUT:
        out = {"classification": "timeout", "ok": False, "detail": "connect timed out (ETIMEDOUT)"}
    else:
        out = {"classification": "other", "ok": False, "detail": "oserror: %r" % (e,)}
except Exception as e:
    out = {"classification": "other", "ok": False, "detail": "unexpected: %r" % (e,)}
out["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
print("UEF_PROBE_RESULT " + json.dumps(out))
'''

_HTTP_TEMPLATE = r'''
import errno, json, os, socket, ssl, time, urllib.error, urllib.request
url = __URL__
headers = dict(__HEADERS__ or {})
# Cloudflare's Browser Integrity Check on *.workers.dev rejects library default
# user agents (Python-urllib) with HTTP 403 / error 1010, so send a descriptive one.
if not any(str(k).lower() == "user-agent" for k in headers):
    headers["User-Agent"] = "uef-conformance/0.1"
timeout_s = __TIMEOUT__
t0 = time.monotonic()
out = {"classification": "other", "ok": False, "detail": "", "http_status": None, "headers": {}}
# E2B installs its egress-proxy CA into the sandbox system bundle; load it explicitly
# so a client whose default store differs still trusts a host with a transform rule.
_ctx = ssl.create_default_context()
try:
    if os.path.exists("/etc/ssl/certs/ca-certificates.crt"):
        _ctx.load_verify_locations(cafile="/etc/ssl/certs/ca-certificates.crt")
except Exception:
    pass
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=_ctx))
req = urllib.request.Request(url, headers=headers or {})
try:
    with opener.open(req, timeout=timeout_s) as resp:
        status = resp.status
        body = resp.read(65536)
        out["http_status"] = status
        out["ok"] = status < 400
        out["classification"] = "http_response"
        try:
            parsed = json.loads(body.decode("utf-8", "replace"))
        except Exception:
            parsed = None
        if isinstance(parsed, dict):
            hdrs = parsed.get("headers")
            if isinstance(hdrs, dict):
                out["headers"] = {str(k): str(v) for k, v in hdrs.items()}
            else:
                out["headers"] = {str(k): str(v) for k, v in parsed.items() if isinstance(v, str)}
        out["detail"] = "http %d" % status
except urllib.error.HTTPError as e:
    out["http_status"] = e.code
    if e.code == 403:
        out["classification"] = "http_403"
        out["ok"] = False
        out["detail"] = "http 403 (denied)"
    else:
        out["classification"] = "http_response"
        out["ok"] = e.code < 400
        out["detail"] = "http %d" % e.code
except urllib.error.URLError as e:
    reason = e.reason
    if isinstance(reason, (socket.timeout, TimeoutError)):
        out["classification"] = "timeout"; out["detail"] = "timed out"
    elif isinstance(reason, ConnectionRefusedError):
        out["classification"] = "refused"; out["detail"] = "connection refused"
    elif isinstance(reason, ssl.SSLError):
        text = str(reason)
        if "UNEXPECTED_EOF" in text or "EOF" in text or isinstance(reason, ssl.SSLEOFError):
            out["classification"] = "tls_reset"; out["detail"] = "tls handshake closed by peer: %s" % (text[:120],)
        else:
            out["classification"] = "tls_error"; out["detail"] = "tls error: %s" % (text[:120],)
    elif isinstance(reason, socket.gaierror):
        out["classification"] = "dns_failure"; out["detail"] = "name resolution failed"
    elif isinstance(reason, OSError) and reason.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        out["classification"] = "unreachable"; out["detail"] = "network unreachable"
    else:
        out["classification"] = "other"; out["detail"] = "urlerror: %r" % (reason,)
except (socket.timeout, TimeoutError):
    out["classification"] = "timeout"; out["detail"] = "timed out"
except ssl.SSLError as e:
    out["classification"] = "tls_error"; out["detail"] = "tls error: %s" % (str(e)[:120],)
except Exception as e:
    out["classification"] = "other"; out["detail"] = "unexpected: %r" % (e,)
out["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
print("UEF_PROBE_RESULT " + json.dumps(out))
'''

_HTTPS_PINNED_TEMPLATE = r'''
import errno, json, socket, ssl, time
ip = __IP__
hostname = __HOSTNAME__
path = __PATH__
timeout_s = __TIMEOUT__
t0 = time.monotonic()
out = {"classification": "other", "ok": False, "detail": "", "http_status": None}
try:
    raw = socket.create_connection((ip, 443), timeout=timeout_s)
except socket.timeout:
    raw = None
    out = {"classification": "timeout", "ok": False, "detail": "connect timed out"}
except ConnectionRefusedError:
    raw = None
    out = {"classification": "refused", "ok": False, "detail": "connection refused"}
except OSError as e:
    raw = None
    if e.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        out = {"classification": "unreachable", "ok": False, "detail": "network unreachable: %s" % (e,)}
    else:
        out = {"classification": "other", "ok": False, "detail": "oserror: %r" % (e,)}
except Exception as e:
    raw = None
    out = {"classification": "other", "ok": False, "detail": "unexpected: %r" % (e,)}
if raw is not None:
    try:
        ctx = ssl.create_default_context()
        sock = ctx.wrap_socket(raw, server_hostname=hostname)
        request = "GET %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: uef-conformance/0.1\r\nConnection: close\r\n\r\n" % (path, hostname)
        sock.sendall(request.encode("ascii"))
        data = sock.recv(4096)
        sock.close()
        line = data.split(b"\r\n", 1)[0].decode("latin-1", "replace")
        parts = line.split()
        status = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if status == 403:
            out = {"classification": "http_403", "ok": False, "detail": "http 403 (denied)", "http_status": 403}
        elif status:
            out = {"classification": "http_response", "ok": status < 400, "detail": "http %d" % status, "http_status": status}
        else:
            out = {"classification": "other", "ok": False, "detail": "no http status in response: %r" % (line[:80],)}
    except ssl.SSLEOFError as e:
        out = {"classification": "tls_reset", "ok": False, "detail": "tls handshake closed by peer: %s" % (str(e)[:120],)}
    except ssl.SSLError as e:
        text = str(e)
        if "UNEXPECTED_EOF" in text or "EOF" in text:
            out = {"classification": "tls_reset", "ok": False, "detail": "tls handshake closed by peer: %s" % (text[:120],)}
        else:
            out = {"classification": "tls_error", "ok": False, "detail": "tls error: %s" % (text[:120],)}
    except ConnectionResetError:
        out = {"classification": "tls_reset", "ok": False, "detail": "connection reset during tls handshake"}
    except socket.timeout:
        out = {"classification": "timeout", "ok": False, "detail": "timed out during tls handshake"}
    except Exception as e:
        out = {"classification": "other", "ok": False, "detail": "unexpected: %r" % (e,)}
out["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
print("UEF_PROBE_RESULT " + json.dumps(out))
'''

_DNS_TEMPLATE = r'''
import json, socket, time
host = __HOST__
t0 = time.monotonic()
out = {"classification": "other", "ok": False, "detail": "", "addresses": []}
try:
    infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    addrs = []
    for info in infos:
        try:
            addr = info[4][0]
        except Exception:
            continue
        if addr not in addrs:
            addrs.append(addr)
    out = {"classification": "resolved", "ok": True,
           "detail": "resolved to %d address(es)" % len(addrs), "addresses": addrs}
except socket.gaierror as e:
    out = {"classification": "dns_failure", "ok": False, "detail": "resolution failed: %s" % (e,), "addresses": []}
except (socket.timeout, TimeoutError):
    out = {"classification": "timeout", "ok": False, "detail": "resolution timed out", "addresses": []}
except Exception as e:
    out = {"classification": "other", "ok": False, "detail": "unexpected: %r" % (e,), "addresses": []}
out["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
print("UEF_PROBE_RESULT " + json.dumps(out))
'''

_ENV_SCAN_TEMPLATE = r'''
import json, os, subprocess
def _read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", "replace")
    except Exception as e:
        return "<unreadable: %s>" % (e,)
try:
    ps = subprocess.run(["ps", "auxww"], capture_output=True, text=True, timeout=10).stdout
except Exception as e:
    ps = "<ps failed: %s>" % (e,)
env_text = "\n".join("%s=%s" % (k, v) for k, v in os.environ.items())
data = {"channels": {
    "env": env_text,
    "proc_self": _read("/proc/self/environ"),
    "proc_1": _read("/proc/1/environ"),
    "ps": ps,
}}
print("UEF_PROBE_RESULT " + json.dumps({"classification": "scan", "ok": True, "detail": "", "data": data}))
'''


def build_probe_script(spec: ProbeSpec) -> str:
    """Return the Python source that runs one probe inside the sandbox."""
    timeout = float(spec.timeout_s)
    if spec.kind == "tcp":
        return (
            _TCP_TEMPLATE.replace("__TARGET__", json.dumps(spec.target))
            .replace("__TIMEOUT__", json.dumps(timeout))
        )
    if spec.kind == "http":
        return (
            _HTTP_TEMPLATE.replace("__URL__", json.dumps(spec.target))
            .replace("__HEADERS__", json.dumps(spec.headers or {}))
            .replace("__TIMEOUT__", json.dumps(timeout))
        )
    if spec.kind == "https_pinned":
        path = "/"
        if "://" in spec.target:
            path = "/" + spec.target.split("://", 1)[1].split("/", 1)[1] if "/" in spec.target.split("://", 1)[1] else "/"
        return (
            _HTTPS_PINNED_TEMPLATE.replace("__IP__", json.dumps(spec.ip))
            .replace("__HOSTNAME__", json.dumps(spec.hostname))
            .replace("__PATH__", json.dumps(path))
            .replace("__TIMEOUT__", json.dumps(timeout))
        )
    if spec.kind == "dns":
        return (
            _DNS_TEMPLATE.replace("__HOST__", json.dumps(spec.target))
            .replace("__TIMEOUT__", json.dumps(timeout))
        )
    if spec.kind == "env_scan":
        return _ENV_SCAN_TEMPLATE
    raise ValueError(f"unknown probe kind: {spec.kind!r}")


def parse_probe_output(stdout: str) -> Optional[dict[str, Any]]:
    """Extract the JSON payload printed by a probe script, or None."""
    if not stdout:
        return None
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if line.startswith(MARKER):
            try:
                data = json.loads(line[len(MARKER):])
            except json.JSONDecodeError:
                return None
            return data if isinstance(data, dict) else None
    return None
