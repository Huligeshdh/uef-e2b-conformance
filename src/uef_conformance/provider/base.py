"""Provider interface shared by the E2B adapter and the in-memory fake."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


class ProviderError(Exception):
    """Infrastructure error raised by a provider adapter.

    kind is one of: rate_limited, server_error, timeout, not_found, auth,
    unknown.  Every kind makes the affected contract INCONCLUSIVE.
    """

    def __init__(self, kind: str, message: str) -> None:
        super().__init__(message)
        self.kind = kind
        self.message = message


@dataclass
class NetworkPolicy:
    """Provider-neutral description of an egress policy.

    mode: "open" | "deny_all" | "allow_list" | "rules"
    allow: hostnames allowed outbound (modes allow_list / rules)
    rules: hostname -> {header name: header value (may contain a secret placeholder)}
    """

    mode: str = "open"
    allow: list[str] = field(default_factory=list)
    rules: dict[str, dict[str, str]] = field(default_factory=dict)

    @classmethod
    def open(cls) -> "NetworkPolicy":
        return cls(mode="open")

    @classmethod
    def deny_all(cls) -> "NetworkPolicy":
        return cls(mode="deny_all")

    @classmethod
    def allow_list(cls, hosts: list[str]) -> "NetworkPolicy":
        return cls(mode="allow_list", allow=list(hosts))

    @classmethod
    def rules_for(cls, hosts: list[str], rules: dict[str, dict[str, str]]) -> "NetworkPolicy":
        return cls(mode="rules", allow=list(hosts), rules=dict(rules))

    def allows_host(self, host: str) -> bool:
        if self.mode == "open":
            return True
        if self.mode == "deny_all":
            return False
        for entry in self.allow:
            if host == entry:
                return True
            if entry.startswith("*.") and host.endswith(entry[1:]):
                return True
        return False

    def to_dict(self) -> dict[str, Any]:
        return {"mode": self.mode, "allow": list(self.allow), "rules": dict(self.rules)}


@dataclass
class ProbeSpec:
    kind: str  # "tcp" | "http" | "https_pinned" | "dns" | "env_scan"
    target: str = ""
    timeout_s: float = 5.0
    headers: dict[str, str] = field(default_factory=dict)
    # https_pinned: connect to `ip` and send SNI / Host `hostname` (no DNS in the sandbox)
    ip: str = ""
    hostname: str = ""


@dataclass
class ProbeResult:
    kind: str
    ok: bool
    classification: str
    elapsed_ms: int = 0
    http_status: Optional[int] = None
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecResult:
    exit_code: int
    stdout: str
    stderr: str


@dataclass
class LogsResult:
    available: bool
    entries: list[str] = field(default_factory=list)
    detail: str = ""


@dataclass
class SecretHandle:
    name: str
    placeholder: str


class Provider(ABC):
    """Everything a contract needs from a sandbox provider."""

    name: str = "base"
    capabilities: frozenset[str] = frozenset()

    @abstractmethod
    def create(
        self,
        policy: NetworkPolicy,
        *,
        envs: Optional[dict[str, str]] = None,
        timeout: int = 300,
        role: str = "restricted",
    ) -> str:
        """Create a sandbox and return its id."""

    @abstractmethod
    def run_probe(self, sandbox_id: str, spec: ProbeSpec) -> ProbeResult:
        """Run one probe inside the sandbox."""

    @abstractmethod
    def update_network(self, sandbox_id: str, policy: NetworkPolicy) -> None:
        """Replace the sandbox's egress policy."""

    @abstractmethod
    def logs(self, sandbox_id: str, *, search: Optional[str] = None) -> LogsResult:
        """Return sandbox log lines (if the provider exposes a logs API)."""

    @abstractmethod
    def kill(self, sandbox_id: str) -> bool:
        """Kill a sandbox. Returns True when the sandbox is gone."""

    def create_secret(self, name: str, value: str, *, randomized_placeholder: bool = False) -> SecretHandle:
        raise ProviderError("unknown", "this provider does not support secrets")

    def destroy_secret(self, name: str) -> None:
        return None

    def live_sandboxes(self) -> list[str]:
        return []

    def sdk_version(self) -> str:
        return "n/a"
