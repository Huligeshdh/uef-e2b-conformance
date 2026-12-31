"""Tests for the public Python SDK (``from uef import UEF``)."""
import asyncio
import json

import pytest

from uef import UEF, Report, list_contracts, overall_verdict
from uef.errors import UEFConfigError
from uef_conformance.report import validate_report

ECHO_A = "https://echo-a.uef.test/anything"
ECHO_B = "https://echo-b.uef.test/anything"


def test_fake_enforced_returns_all_six_contracts():
    report = UEF(fake="enforced", echo_host_a=ECHO_A, echo_host_b=ECHO_B).run_sync()
    assert report.verdict == "ENFORCED"
    assert [r.contract_id for r in report.results] == ["C01", "C02", "C03", "C04", "C05", "C06"]
    assert all(r.verdict == "ENFORCED" for r in report.results)
    assert report.provider == "fake"


def test_async_run():
    report = asyncio.run(UEF(fake="enforced").run(["C01", "C03"]))
    assert report.verdict == "ENFORCED"
    assert [r.contract_id for r in report.results] == ["C01", "C03"]


def test_misconfigured_fake_is_weaker():
    report = UEF(fake="misconfigured").run_sync(["C01"])
    assert report.verdict == "WEAKER"
    assert report.result_for("C01").verdict == "WEAKER"


def test_control_failure_is_inconclusive():
    report = UEF(fake="control_fail").run_sync(["C01"])
    assert report.verdict == "INCONCLUSIVE"


def test_unsupported_capability_is_unsupported():
    report = UEF(fake="unsupported_secrets").run_sync(["C04"])
    assert report.verdict == "UNSUPPORTED"


def test_unknown_contract_raises_config_error():
    with pytest.raises(UEFConfigError):
        UEF(fake="enforced").run_sync(["C99"])


def test_unknown_fake_behaviour_raises_config_error():
    with pytest.raises(UEFConfigError):
        UEF(fake="nope")


def test_missing_api_key_raises_config_error(monkeypatch):
    monkeypatch.delenv("E2B_API_KEY", raising=False)
    with pytest.raises(UEFConfigError):
        UEF().run_sync(["C01"])


def test_report_is_json_serialisable_and_schema_valid(tmp_path):
    report = UEF(fake="enforced", echo_host_a=ECHO_A, echo_host_b=ECHO_B).run_sync(["C01", "C05"])
    data = json.loads(report.to_json())
    assert validate_report(data) == []
    assert Report.from_json(report.to_json()).verdict == "ENFORCED"
    path = report.write(tmp_path / "report.json")
    assert Report.from_json(path.read_text(encoding="utf-8")).verdict == "ENFORCED"


def test_report_contains_no_secret_values():
    report = UEF(fake="enforced", echo_host_a=ECHO_A, echo_host_b=ECHO_B).run_sync(["C04", "C05"])
    text = report.to_json()
    assert "e2b.secrets" not in text
    assert "uef-canary-value" not in text
    assert "uef-cred-value" not in text


def test_overall_verdict_rule():
    assert overall_verdict([]) == "INCONCLUSIVE"
    assert overall_verdict(["ENFORCED", "ENFORCED"]) == "ENFORCED"
    assert overall_verdict(["ENFORCED", "INCONCLUSIVE"]) == "INCONCLUSIVE"
    assert overall_verdict(["ENFORCED", "UNSUPPORTED"]) == "UNSUPPORTED"
    assert overall_verdict(["WEAKER", "INCONCLUSIVE"]) == "WEAKER"


def test_contract_catalogue_matches_shared_schema():
    from pathlib import Path

    schema = json.loads(
        (Path(__file__).resolve().parents[2] / "schemas" / "contracts.json").read_text(encoding="utf-8")
    )
    assert [c["id"] for c in schema["contracts"]] == [c["id"] for c in list_contracts()]
    for a, b in zip(schema["contracts"], list_contracts()):
        assert a["title"] == b["title"]
        assert a["claim"] == b["claim"]
        assert a["capability"] == b["capability"]
