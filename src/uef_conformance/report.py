"""Report serialization and validation."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import RunReport, Verdict

REQUIRED_TOP_LEVEL = ("schema_version", "tool", "run", "environment", "sandboxes", "results", "summary")
REQUIRED_RESULT_KEYS = (
    "contract_id",
    "contract_version",
    "title",
    "claim",
    "verdict",
    "verdict_reason",
    "control",
    "observations",
    "evidence",
    "confounds",
)


def to_json(report: RunReport) -> str:
    return json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n"


def write_report(report: RunReport, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(to_json(report), encoding="utf-8")
    return target


def validate_report(data: Any) -> list[str]:
    """Structural validation of a report dict. Returns a list of problems (empty = valid)."""
    problems: list[str] = []
    if not isinstance(data, dict):
        return ["report is not a JSON object"]
    for key in REQUIRED_TOP_LEVEL:
        if key not in data:
            problems.append(f"missing top-level key: {key}")
    results = data.get("results")
    if not isinstance(results, list):
        problems.append("results is not a list")
        return problems
    verdicts = {v.value for v in Verdict}
    for index, result in enumerate(results):
        if not isinstance(result, dict):
            problems.append(f"results[{index}] is not an object")
            continue
        for key in REQUIRED_RESULT_KEYS:
            if key not in result:
                problems.append(f"results[{index}] missing key: {key}")
        verdict = result.get("verdict")
        if verdict not in verdicts:
            problems.append(f"results[{index}] has invalid verdict: {verdict!r}")
    summary = data.get("summary")
    if isinstance(summary, dict):
        total = sum(v for v in summary.values() if isinstance(v, int))
        if total != len(results):
            problems.append(f"summary counts {total} results but there are {len(results)}")
    return problems
