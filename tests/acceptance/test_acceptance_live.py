"""Decisive acceptance runs against real E2B sandboxes (opt-in).

Enable with:
    export E2B_API_KEY=...
    export UEF_LIVE=1
    pytest tests/acceptance/test_acceptance_live.py -v
"""
import json
import os

import pytest

pytestmark = pytest.mark.live

LIVE = os.environ.get("UEF_LIVE") == "1" and bool(os.environ.get("E2B_API_KEY"))
skip_live = pytest.mark.skipif(not LIVE, reason="set UEF_LIVE=1 and E2B_API_KEY to run live tests")


def _provider():
    from uef_conformance.provider.e2b import E2BProvider

    return E2BProvider()


@skip_live
def test_live_correct_deny_all_is_enforced():
    from uef_conformance.models import Verdict
    from uef_conformance.runner import run

    report = run(_provider(), ["C01"])
    result = report.results[0]
    print(json.dumps(result.to_dict(), indent=2))
    assert result.verdict is Verdict.ENFORCED


@skip_live
def test_live_deliberate_misconfiguration_is_weaker():
    from uef_conformance.models import Verdict
    from uef_conformance.runner import run

    report = run(_provider(), ["C01"], simulate_misconfig=True)
    result = report.results[0]
    print(json.dumps(result.to_dict(), indent=2))
    assert result.verdict is Verdict.WEAKER


@skip_live
def test_live_failed_control_is_inconclusive():
    from uef_conformance.models import Verdict
    from uef_conformance.runner import run

    report = run(_provider(), ["C01"], simulate_control_failure=True)
    result = report.results[0]
    print(json.dumps(result.to_dict(), indent=2))
    assert result.verdict is Verdict.INCONCLUSIVE


@skip_live
def test_live_full_contract_set_produces_a_valid_report(tmp_path):
    from uef_conformance.report import to_json, validate_report
    from uef_conformance.runner import run

    report = run(_provider(), None)
    data = json.loads(to_json(report))
    assert validate_report(data) == []
    print(json.dumps(data, indent=2))
