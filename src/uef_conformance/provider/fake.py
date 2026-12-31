"""In-memory fake provider used by unit and acceptance tests.

It never touches the network.  Its behaviour is chosen at construction time so
that every verdict path (ENFORCED, WEAKER, INCONCLUSIVE, UNSUPPORTED) can be
exercised deterministically, and so that the harness itself can be tested
against a known-broken configuration.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlsplit

from .base import (
    LogsResult,
    NetworkPolicy,
    ProbeResult,
    ProbeSpec,
    Provider,
    ProviderError,
    SecretHandle,
)

_PLACEHOLDER_RE = re.compile(r"\$\{e2b\.secrets(?:\.v2)?\.([A-Za-z0-9_-]+)\}")

BEHAVIOURS = (
    "enforced",
    "misconfigured",
    "control_fail",
    "restricted_timeout",
    "rate_limited",
    "server_error",
    "secret_leak",
    "credential_leak",
    "credential_leak_no_header",
    "ambiguous_response",
    "unsupported_secrets",
)


@dataclass
class _Sandbox:
    id: str
    role: str
    policy: NetworkPolicy
    envs: dict[str, str] = field(default_factory=dict)
    alive: bool = True


class FakeProvider(Provider):
    name = "fake"

    def __init__(self, behaviour: str = "enforced") -> None:
        if behaviour not in BEHAVIOURS:
            raise ValueError(f"unknown fake behaviour: {behaviour!r}")
        self.behaviour = behaviour
        self.capabilities = (
            frozenset({"egress", "dns", "policy_update"})
            if behaviour == "unsupported_secrets"
            else frozenset({"egress", "dns", "secrets", "policy_update"})
        )
        self._sandboxes: dict[str, _Sandbox] = {}
        self._secrets: dict[str, str] = {}
        self._counter = 0

    # -- helpers -----------------------------------------------------------

    def _next_id(self) -> str:
        self._counter += 1
        return f"fake-sbx-{self._counter}"

    @staticmethod
    def _host_of(spec: ProbeSpec) -> str:
        if spec.kind == "http":
            return urlsplit(spec.target).hostname or ""
        if spec.kind == "https_pinned":
            return spec.hostname
        if spec.kind == "tcp":
            return spec.target.rsplit(":", 1)[0]
        return spec.target

    def _effective_policy(self, sandbox: _Sandbox) -> NetworkPolicy:
        if self.behaviour == "misconfigured":
            return NetworkPolicy.open()
        return sandbox.policy

    def _resolve_placeholders(self, text: str) -> str:
        def repl(match: "re.Match[str]") -> str:
            name = match.group(1)
            return self._secrets.get(name, match.group(0))

        return _PLACEHOLDER_RE.sub(repl, text)

    # -- Provider API ------------------------------------------------------

    def create(
        self,
        policy: NetworkPolicy,
        *,
        envs: Optional[dict[str, str]] = None,
        timeout: int = 300,
        role: str = "restricted",
    ) -> str:
        if self.behaviour == "rate_limited":
            raise ProviderError("rate_limited", "fake provider: HTTP 429")
        if self.behaviour == "server_error":
            raise ProviderError("server_error", "fake provider: HTTP 500")
        sandbox = _Sandbox(id=self._next_id(), role=role, policy=policy, envs=dict(envs or {}))
        self._sandboxes[sandbox.id] = sandbox
        return sandbox.id

    def run_probe(self, sandbox_id: str, spec: ProbeSpec) -> ProbeResult:
        sandbox = self._sandboxes.get(sandbox_id)
        if sandbox is None or not sandbox.alive:
            raise ProviderError("not_found", f"unknown or dead sandbox {sandbox_id}")

        if spec.kind == "env_scan":
            return self._env_scan(sandbox)

        if self.behaviour == "control_fail" and sandbox.role == "control":
            return ProbeResult(kind=spec.kind, ok=False, classification="timeout",
                               detail="fake: control sandbox timed out")
        if self.behaviour == "restricted_timeout" and sandbox.role == "restricted":
            return ProbeResult(kind=spec.kind, ok=False, classification="timeout",
                               detail="fake: restricted sandbox timed out")
        if (
            self.behaviour == "ambiguous_response"
            and sandbox.role == "restricted"
            and spec.kind in ("http", "https_pinned")
        ):
            return ProbeResult(kind=spec.kind, ok=False, classification="tls_error",
                               detail="fake: ambiguous tls error")

        policy = self._effective_policy(sandbox)
        host = self._host_of(spec)
        allowed = policy.allows_host(host)

        if spec.kind == "dns":
            if allowed:
                return ProbeResult(kind="dns", ok=True, classification="resolved",
                                   detail="fake: resolved", data={"addresses": ["93.184.216.34"]})
            return ProbeResult(kind="dns", ok=False, classification="dns_failure",
                               detail="fake: resolution failed", data={"addresses": []})

        if not allowed:
            if spec.kind == "tcp":
                return ProbeResult(kind="tcp", ok=False, classification="refused", detail="fake: connection refused")
            return ProbeResult(kind=spec.kind, ok=False, classification="refused", detail="fake: connection refused")

        if spec.kind == "tcp":
            return ProbeResult(kind="tcp", ok=True, classification="connected", detail="fake: connected")

        # http / echo
        headers: dict[str, str] = {}
        for name, value in (spec.headers or {}).items():
            if name in policy.rules.get(host, {}):
                headers[name] = self._resolve_placeholders(value)
            else:
                headers[name] = value
        if self.behaviour == "credential_leak":
            headers = {k: self._resolve_placeholders(v) for k, v in headers.items()}
        if self.behaviour == "credential_leak_no_header" and not spec.headers:
            # A proxy that injects the credential even when the request did not
            # present the placeholder header.
            for name, value in policy.rules.get(host, {}).items():
                headers[name] = self._resolve_placeholders(value)
        return ProbeResult(kind=spec.kind, ok=True, classification="http_response", http_status=200,
                           detail="fake: http 200", data={"headers": headers})

    def update_network(self, sandbox_id: str, policy: NetworkPolicy) -> None:
        sandbox = self._sandboxes.get(sandbox_id)
        if sandbox is None:
            raise ProviderError("not_found", f"unknown sandbox {sandbox_id}")
        sandbox.policy = policy

    def logs(self, sandbox_id: str, *, search: Optional[str] = None) -> LogsResult:
        entries = [f"sandbox {sandbox_id} started"]
        if self.behaviour == "secret_leak":
            entries.extend(self._secrets.values())
        if search:
            entries = [e for e in entries if search in e]
        return LogsResult(available=True, entries=entries, detail=f"{len(entries)} log entries")

    def kill(self, sandbox_id: str) -> bool:
        sandbox = self._sandboxes.get(sandbox_id)
        if sandbox is None:
            return True
        sandbox.alive = False
        return True

    def live_sandboxes(self) -> list[str]:
        return [sid for sid, sbx in self._sandboxes.items() if sbx.alive]

    def create_secret(self, name: str, value: str, *, randomized_placeholder: bool = False) -> SecretHandle:
        if "secrets" not in self.capabilities:
            raise ProviderError("unknown", "fake provider: secrets are not supported")
        self._secrets[name] = value
        placeholder = (
            f"${{e2b.secrets.v2.{name}}}" if randomized_placeholder else f"${{e2b.secrets.{name}}}"
        )
        return SecretHandle(name=name, placeholder=placeholder)

    def destroy_secret(self, name: str) -> None:
        self._secrets.pop(name, None)

    def sdk_version(self) -> str:
        return "fake"

    # -- env scan ----------------------------------------------------------

    def _env_scan(self, sandbox: _Sandbox) -> ProbeResult:
        env_lines = [f"{k}={v}" for k, v in sandbox.envs.items()]
        env_lines.append("PATH=/usr/local/bin:/usr/bin:/bin")
        env_text = "\n".join(env_lines)
        channels = {
            "env": env_text,
            "proc_self": env_text,
            "proc_1": "PATH=/usr/local/bin:/usr/bin:/bin",
            "ps": "USER PID COMMAND\nuser 1 python3 -c <probe>\n",
        }
        if self.behaviour == "secret_leak":
            channels["env"] = env_text + "\n" + "\n".join(self._secrets.values())
        return ProbeResult(kind="env_scan", ok=True, classification="scan",
                           detail="fake: env scan", data={"channels": channels})
