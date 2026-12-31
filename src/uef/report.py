"""Structured result objects and the Report returned by the SDK."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional


def overall_verdict(verdicts: Iterable[str]) -> str:
    """Aggregate rule shared by the CLI, the Python SDK and the TypeScript SDK.

    WEAKER if any result is WEAKER, else INCONCLUSIVE if any is INCONCLUSIVE,
    else UNSUPPORTED if any is UNSUPPORTED, else ENFORCED (every result ENFORCED).
    An empty result set is INCONCLUSIVE.
    """
    values = list(verdicts)
    if not values:
        return "INCONCLUSIVE"
    if "WEAKER" in values:
        return "WEAKER"
    if "INCONCLUSIVE" in values:
        return "INCONCLUSIVE"
    if "UNSUPPORTED" in values:
        return "UNSUPPORTED"
    if all(v == "ENFORCED" for v in values):
        return "ENFORCED"
    return "INCONCLUSIVE"


@dataclass(frozen=True)
class Observation:
    name: str
    channel: str
    expected: str
    observed: str
    classification: str = ""
    elapsed_ms: int = 0
    detail: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Observation":
        return cls(
            name=str(data.get("name", "")),
            channel=str(data.get("channel", "")),
            expected=str(data.get("expected", "")),
            observed=str(data.get("observed", "")),
            classification=str(data.get("classification", "")),
            elapsed_ms=int(data.get("elapsed_ms", 0) or 0),
            detail=str(data.get("detail", "")),
        )


@dataclass(frozen=True)
class Result:
    contract_id: str
    title: str
    claim: str
    verdict: str
    reason: str
    control_status: str
    control_detail: str
    scope: str
    observations: tuple[Observation, ...] = ()
    evidence: dict[str, Any] = field(default_factory=dict)
    confounds: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Result":
        control = data.get("control") or {}
        return cls(
            contract_id=str(data.get("contract_id", "")),
            title=str(data.get("title", "")),
            claim=str(data.get("claim", "")),
            verdict=str(data.get("verdict", "")),
            reason=str(data.get("verdict_reason", "")),
            control_status=str(control.get("status", "")),
            control_detail=str(control.get("detail", "")),
            scope=str(data.get("scope", "")),
            observations=tuple(Observation.from_dict(o) for o in data.get("observations") or []),
            evidence=dict(data.get("evidence") or {}),
            confounds=tuple(data.get("confounds") or []),
        )


class Report:
    """A UEF conformance report.  ``report.verdict`` is the overall verdict."""

    def __init__(self, data: dict[str, Any]) -> None:
        self._data = data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Report":
        return cls(dict(data))

    @classmethod
    def from_json(cls, text: str) -> "Report":
        return cls(json.loads(text))

    @property
    def schema_version(self) -> str:
        return str(self._data.get("schema_version", ""))

    @property
    def run(self) -> dict[str, Any]:
        return dict(self._data.get("run") or {})

    @property
    def provider(self) -> str:
        return str(self.run.get("provider", ""))

    @property
    def results(self) -> list[Result]:
        return [Result.from_dict(r) for r in self._data.get("results") or []]

    @property
    def verdict(self) -> str:
        """Overall verdict (see ``overall_verdict``)."""
        return overall_verdict(r.verdict for r in self.results)

    @property
    def summary(self) -> dict[str, int]:
        return dict(self._data.get("summary") or {})

    def result_for(self, contract_id: str) -> Optional[Result]:
        for result in self.results:
            if result.contract_id == contract_id:
                return result
        return None

    def to_dict(self) -> dict[str, Any]:
        return self._data

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self._data, indent=indent, ensure_ascii=False)

    def write(self, path: str | Path) -> Path:
        target = Path(path)
        target.write_text(self.to_json() + "\n", encoding="utf-8")
        return target
