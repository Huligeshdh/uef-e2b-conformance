"""E2B provider adapter.

Only the SDK surface verified against e2b 2.68.x is used:

    Sandbox.create(timeout=..., network=..., envs=...)
    sandbox.commands.run(cmd, timeout=..., shell=["python3", "-c"])
    sandbox.update_network({...})
    sandbox.kill()
    Secret.create(name, value, randomized_placeholder=...)
    Secret.fill(...)
    Secret.destroy(...)
    GET https://api.e2b.app/v2/sandboxes/{id}/logs   (REST, X-API-Key header)

The network dicts use the documented selector callables
(``lambda ctx: [ctx.all_traffic]``) and the documented per-host
``rules`` transforms.
"""
from __future__ import annotations

import os
from typing import Any, Optional

from .base import (
    LogsResult,
    NetworkPolicy,
    ProbeResult,
    ProbeSpec,
    Provider,
    ProviderError,
    SecretHandle,
)
from ..probes import build_probe_script, parse_probe_output

DEFAULT_API_URL = "https://api.e2b.app"


def _all_traffic(_ctx: Any) -> list[str]:
    return [_ctx.all_traffic]


def _to_e2b_network(policy: NetworkPolicy) -> Optional[dict[str, Any]]:
    """Translate a NetworkPolicy into the E2B ``network`` argument."""
    if policy.mode == "open":
        return None
    if policy.mode == "deny_all":
        return {"deny_out": _all_traffic}
    if policy.mode == "allow_list":
        return {"allow_out": list(policy.allow), "deny_out": _all_traffic}
    if policy.mode == "rules":
        rules = {
            host: [{"transform": {"headers": dict(headers)}}]
            for host, headers in policy.rules.items()
        }
        return {"allow_out": list(policy.allow), "deny_out": _all_traffic, "rules": rules}
    raise ValueError(f"unknown network policy mode: {policy.mode!r}")


def _map_exception(exc: Exception) -> ProviderError:
    """Map an SDK exception to a ProviderError with a stable kind."""
    name = type(exc).__name__
    message = str(exc)[:300]
    if name == "RateLimitException":
        return ProviderError("rate_limited", f"{name}: {message}")
    if name == "TimeoutException":
        return ProviderError("timeout", f"{name}: {message}")
    if name == "AuthenticationException":
        return ProviderError("auth", f"{name}: {message}")
    if name in ("NotFoundException", "SandboxNotFoundException"):
        return ProviderError("not_found", f"{name}: {message}")
    if name in ("ServiceBusyException", "GuestUnresponsiveException", "SandboxUnreachableException"):
        return ProviderError("server_error", f"{name}: {message}")
    return ProviderError("unknown", f"{name}: {message}")


class E2BProvider(Provider):
    name = "e2b"
    capabilities = frozenset({"egress", "dns", "secrets", "policy_update"})

    def __init__(self, *, api_key: Optional[str] = None, api_url: str = DEFAULT_API_URL) -> None:
        key = api_key or os.environ.get("E2B_API_KEY")
        if not key:
            raise ProviderError("auth", "E2B_API_KEY is not set in the environment")
        self._api_key = key
        self._api_url = api_url.rstrip("/")
        from e2b import Sandbox, Secret  # imported lazily so unit tests need no SDK

        self._Sandbox = Sandbox
        self._Secret = Secret
        self._sandboxes: dict[str, Any] = {}

    # -- sandbox lifecycle -------------------------------------------------

    def create(
        self,
        policy: NetworkPolicy,
        *,
        envs: Optional[dict[str, str]] = None,
        timeout: int = 300,
        role: str = "restricted",
    ) -> str:
        network = _to_e2b_network(policy)
        try:
            sandbox = self._Sandbox.create(timeout=timeout, network=network, envs=envs)
        except Exception as exc:  # noqa: BLE001 - mapped to a stable kind
            raise _map_exception(exc) from exc
        self._sandboxes[sandbox.sandbox_id] = sandbox
        return sandbox.sandbox_id

    def run_probe(self, sandbox_id: str, spec: ProbeSpec) -> ProbeResult:
        sandbox = self._sandboxes.get(sandbox_id)
        if sandbox is None:
            raise ProviderError("not_found", f"unknown sandbox id {sandbox_id}")
        script = build_probe_script(spec)
        try:
            result = sandbox.commands.run(
                script,
                shell=["python3", "-c"],
                timeout=float(spec.timeout_s) + 20.0,
            )
        except Exception as exc:  # noqa: BLE001
            raise _map_exception(exc) from exc
        data = parse_probe_output(result.stdout or "")
        if data is None:
            return ProbeResult(
                kind=spec.kind,
                ok=False,
                classification="other",
                detail=(
                    "probe produced no parseable result "
                    f"(exit {result.exit_code}): {(result.stderr or '')[:200]}"
                ),
            )
        return ProbeResult(
            kind=spec.kind,
            ok=bool(data.get("ok")),
            classification=str(data.get("classification") or "other"),
            elapsed_ms=int(data.get("elapsed_ms") or 0),
            http_status=data.get("http_status"),
            detail=str(data.get("detail") or ""),
            data={
                "headers": data.get("headers") or {},
                "channels": (data.get("data") or {}).get("channels") or {},
                "addresses": data.get("addresses") or [],
            },
        )

    def update_network(self, sandbox_id: str, policy: NetworkPolicy) -> None:
        sandbox = self._sandboxes.get(sandbox_id)
        if sandbox is None:
            raise ProviderError("not_found", f"unknown sandbox id {sandbox_id}")
        if policy.mode == "open":
            payload: dict[str, Any] = {}
        elif policy.mode == "deny_all":
            payload = {"deny_out": _all_traffic}
        elif policy.mode == "allow_list":
            payload = {"allow_out": list(policy.allow), "deny_out": _all_traffic}
        elif policy.mode == "rules":
            payload = {
                "allow_out": list(policy.allow),
                "deny_out": _all_traffic,
                "rules": {
                    host: [{"transform": {"headers": dict(headers)}}]
                    for host, headers in policy.rules.items()
                },
            }
        else:
            raise ValueError(f"unknown network policy mode: {policy.mode!r}")
        try:
            sandbox.update_network(payload)
        except Exception as exc:  # noqa: BLE001
            raise _map_exception(exc) from exc

    def logs(self, sandbox_id: str, *, search: Optional[str] = None) -> LogsResult:
        try:
            import httpx
        except Exception:  # pragma: no cover - httpx ships with the e2b SDK
            return LogsResult(available=False, detail="httpx is not installed")
        params: dict[str, Any] = {"limit": 1000}
        if search:
            params["search"] = search
        try:
            response = httpx.get(
                f"{self._api_url}/v2/sandboxes/{sandbox_id}/logs",
                headers={"X-API-Key": self._api_key},
                params=params,
                timeout=20.0,
            )
        except Exception as exc:  # noqa: BLE001
            return LogsResult(available=False, detail=f"logs request failed: {type(exc).__name__}")
        if response.status_code != 200:
            return LogsResult(
                available=False,
                detail=f"logs API returned HTTP {response.status_code}",
            )
        try:
            payload = response.json()
        except Exception:  # noqa: BLE001
            return LogsResult(available=False, detail="logs API returned non-JSON")
        entries: list[str] = []
        for item in payload.get("logs") or []:
            if isinstance(item, dict):
                entries.append(str(item.get("message", "")))
        return LogsResult(available=True, entries=entries, detail=f"{len(entries)} log entries")

    def kill(self, sandbox_id: str) -> bool:
        sandbox = self._sandboxes.pop(sandbox_id, None)
        if sandbox is None:
            return True
        try:
            sandbox.kill()
            return True
        except Exception:  # noqa: BLE001 - killing must never raise
            return False

    def live_sandboxes(self) -> list[str]:
        return list(self._sandboxes.keys())

    def create_secret(self, name: str, value: str, *, randomized_placeholder: bool = False) -> SecretHandle:
        try:
            info = self._Secret.create(name, value, randomized_placeholder=randomized_placeholder)
        except Exception as exc:  # noqa: BLE001
            raise _map_exception(exc) from exc
        placeholder = getattr(info, "placeholder", None) or self._Secret.fill(info)
        return SecretHandle(name=name, placeholder=str(placeholder))

    def destroy_secret(self, name: str) -> None:
        try:
            self._Secret.destroy(name)
        except Exception:  # noqa: BLE001 - cleanup must never raise
            return None

    def sdk_version(self) -> str:
        try:
            from importlib.metadata import version

            return version("e2b")
        except Exception:  # noqa: BLE001
            return "unknown"
