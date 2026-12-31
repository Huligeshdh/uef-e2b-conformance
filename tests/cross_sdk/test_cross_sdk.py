"""Cross-SDK conformance: the Python SDK and the TypeScript SDK must agree.

Both SDKs drive the same contract engine; these tests prove it on shared
fixtures.  They are fake-provider (offline) tests.  Real-E2B parity is NOT
claimed here (it needs credentials; see reports/sdk-compatibility-report.md).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from uef import UEF, overall_verdict
from uef_conformance.report import validate_report

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures"
TS_DIST = ROOT / "sdks" / "typescript" / "dist" / "index.js"
TS_RUNNER = ROOT / "sdks" / "typescript" / "scripts" / "run-fixture.mjs"

RUN_FIXTURES = sorted(p for p in FIXTURES.glob("*.json") if p.stem != "malformed_report")


def _normalise(report: dict) -> dict:
    """Semantic view: contract verdicts, control status and observations only."""
    results = {}
    for result in report["results"]:
        results[result["contract_id"]] = {
            "verdict": result["verdict"],
            "control": result["control"]["status"],
            "observations": [
                [o["name"], o["expected"], o["observed"], o.get("classification", "")]
                for o in result["observations"]
            ],
        }
    return {
        "overall": overall_verdict([r["verdict"] for r in report["results"]]),
        "results": results,
    }


def _python_report(fixture: dict) -> dict:
    inp = fixture["input"]
    uef = UEF(
        fake=inp["fake"],
        echo_host_a=inp.get("echo_host_a"),
        echo_host_b=inp.get("echo_host_b"),
    )
    return uef.run_sync(inp["contracts"]).to_dict()


def _typescript_report(fixture_path: Path) -> dict:
    if not TS_DIST.exists():
        pytest.skip("TypeScript SDK is not built (run `npm run build` in sdks/typescript)")
    env = {**os.environ, "UEF_PYTHON": sys.executable}
    proc = subprocess.run(
        ["node", str(TS_RUNNER), str(fixture_path)],
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )
    if proc.returncode != 0:
        pytest.fail(f"TypeScript SDK failed: {proc.stderr[:500]}")
    return json.loads(proc.stdout)


@pytest.mark.parametrize("fixture_path", RUN_FIXTURES, ids=lambda p: p.stem)
def test_python_and_typescript_agree(fixture_path: Path) -> None:
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    python_report = _python_report(fixture)
    typescript_report = _typescript_report(fixture_path)

    assert _normalise(python_report) == _normalise(typescript_report)

    for result in python_report["results"]:
        assert result["verdict"] == fixture["expected"][result["contract_id"]]
    assert _normalise(python_report)["overall"] == fixture["expected_overall"]

    assert validate_report(python_report) == []
    assert validate_report(typescript_report) == []


def test_malformed_report_is_rejected_by_the_shared_schema() -> None:
    data = json.loads((FIXTURES / "malformed_report.json").read_text(encoding="utf-8"))
    problems = validate_report(data)
    assert problems, "an unknown verdict must fail schema validation"
