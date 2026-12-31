"""Contract base class and the shared run context."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from ..models import CONTRACT_SET_VERSION, ContractResult, Control, Observation, SandboxRecord, Verdict
from ..provider.base import NetworkPolicy, Provider
from ..redaction import Redactor


@dataclass
class ContractContext:
    provider: Provider
    redactor: Redactor
    echo_host_a: Optional[str] = None
    echo_host_b: Optional[str] = None
    simulate_misconfig: bool = False
    simulate_control_failure: bool = False
    probe_timeout: float = 5.0
    sandbox_timeout: int = 180
    sandboxes: list[SandboxRecord] = field(default_factory=list)

    def create_sandbox(self, policy: NetworkPolicy, *, envs: Optional[dict[str, str]] = None,
                       role: str = "restricted") -> str:
        sandbox_id = self.provider.create(
            policy, envs=envs, timeout=self.sandbox_timeout, role=role
        )
        self.sandboxes.append(SandboxRecord(id=sandbox_id, role=role))
        return sandbox_id

    def kill_sandbox(self, sandbox_id: str) -> None:
        killed = False
        try:
            killed = bool(self.provider.kill(sandbox_id))
        except Exception:  # noqa: BLE001 - cleanup must never raise
            killed = False
        for record in self.sandboxes:
            if record.id == sandbox_id:
                record.killed = killed


class Contract(ABC):
    id: str = "C00"
    title: str = ""
    claim: str = ""
    capability: str = ""
    confounds: list[str] = []
    version: str = CONTRACT_SET_VERSION

    @abstractmethod
    def run(self, ctx: ContractContext) -> ContractResult:
        """Execute the contract and return a verdict."""

    def make_result(
        self,
        verdict: Verdict,
        reason: str,
        *,
        control: Optional[Control] = None,
        observations: Optional[list[Observation]] = None,
        evidence: Optional[dict] = None,
        scope: str = "",
    ) -> ContractResult:
        return ContractResult(
            contract_id=self.id,
            title=self.title,
            claim=self.claim,
            verdict=verdict,
            reason=reason,
            control=control or Control(),
            observations=observations or [],
            evidence=evidence or {},
            confounds=list(self.confounds),
            scope=scope,
            contract_version=self.version,
        )
