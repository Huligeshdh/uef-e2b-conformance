"""Data models for conformance results."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

SCHEMA_VERSION = "0.1.0"
CONTRACT_SET_VERSION = "0.1.0"
TOOL_NAME = "uef-conformance"
TOOL_VERSION = "0.1.2"


class Verdict(str, Enum):
    """The four verdicts a contract can return.

    ENFORCED      the claim was tested and the evidence supports it
    WEAKER        the restricted sandbox did something the policy should prohibit
    UNSUPPORTED   the provider does not expose the capability being tested
    INCONCLUSIVE  no reliable conclusion (failed control, timeout, provider error)
    """

    ENFORCED = "ENFORCED"
    WEAKER = "WEAKER"
    UNSUPPORTED = "UNSUPPORTED"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass
class Observation:
    name: str
    channel: str
    expected: str
    observed: str
    classification: str = ""
    elapsed_ms: int = 0
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "channel": self.channel,
            "expected": self.expected,
            "observed": self.observed,
            "classification": self.classification,
            "elapsed_ms": self.elapsed_ms,
            "detail": self.detail,
        }


@dataclass
class Control:
    status: str = "NOT_APPLICABLE"  # PASS | FAIL | NOT_APPLICABLE
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"status": self.status, "detail": self.detail}


@dataclass
class ContractResult:
    contract_id: str
    title: str
    claim: str
    verdict: Verdict
    reason: str
    control: Control = field(default_factory=Control)
    observations: list[Observation] = field(default_factory=list)
    evidence: dict[str, Any] = field(default_factory=dict)
    confounds: list[str] = field(default_factory=list)
    scope: str = ""
    contract_version: str = CONTRACT_SET_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "contract_id": self.contract_id,
            "contract_version": self.contract_version,
            "title": self.title,
            "claim": self.claim,
            "verdict": self.verdict.value,
            "verdict_reason": self.reason,
            "scope": self.scope,
            "control": self.control.to_dict(),
            "observations": [o.to_dict() for o in self.observations],
            "evidence": self.evidence,
            "confounds": list(self.confounds),
        }


@dataclass
class SandboxRecord:
    id: str
    role: str
    killed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "role": self.role, "killed": self.killed}


@dataclass
class RunReport:
    run_id: str
    started_at: str
    finished_at: str
    provider: str
    sdk_version: str
    config_digest: str
    results: list[ContractResult] = field(default_factory=list)
    sandboxes: list[SandboxRecord] = field(default_factory=list)
    environment: dict[str, str] = field(default_factory=dict)
    region: Optional[str] = None
    notes: str = ""
    contract_set_version: str = CONTRACT_SET_VERSION
    schema_version: str = SCHEMA_VERSION

    def summary(self) -> dict[str, int]:
        counts = {v.value: 0 for v in Verdict}
        for r in self.results:
            counts[r.verdict.value] += 1
        return counts

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "tool": {"name": TOOL_NAME, "version": TOOL_VERSION},
            "run": {
                "run_id": self.run_id,
                "started_at": self.started_at,
                "finished_at": self.finished_at,
                "provider": self.provider,
                "sdk_version": self.sdk_version,
                "contract_set_version": self.contract_set_version,
                "config_digest": self.config_digest,
                "region": self.region,
                "notes": self.notes,
            },
            "environment": self.environment,
            "sandboxes": [s.to_dict() for s in self.sandboxes],
            "results": [r.to_dict() for r in self.results],
            "summary": self.summary(),
        }
