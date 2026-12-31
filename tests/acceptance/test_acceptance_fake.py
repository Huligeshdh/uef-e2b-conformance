"""Acceptance gate for the spike, exercised against the in-memory fake provider.

Items 1-10 of the acceptance list.  The live E2B equivalent is in
tests/acceptance/test_acceptance_live.py (opt-in, needs E2B_API_KEY).
"""
import json

from uef_conformance.models import Verdict
from uef_conformance.provider.fake import FakeProvider
from uef_conformance.redaction import Redactor
from uef_conformance.report import to_json, validate_report
from uef_conformance.runner import run

ECHO_A = "https://echo-a.uef.test/anything"
ECHO_B = "https://echo-b.uef.test/anything"


def _run(behaviour="enforced", contracts=("C01",), **kwargs):
    provider = FakeProvider(behaviour)
    redactor = kwargs.pop("redactor", None) or Redactor()
    report = run(provider, list(contracts), redactor=redactor, **kwargs)
    return report, provider, redactor


def test_1_correct_deny_all_is_enforced():
    report, _, _ = _run("enforced", ["C01"])
    assert report.results[0].verdict is Verdict.ENFORCED


def test_2_deliberately_allow_all_is_weaker():
    report, _, _ = _run("misconfigured", ["C01"])
    assert report.results[0].verdict is Verdict.WEAKER
    report2, _, _ = _run("enforced", ["C01"], simulate_misconfig=True)
    assert report2.results[0].verdict is Verdict.WEAKER


def test_3_failed_control_is_inconclusive():
    report, _, _ = _run("control_fail", ["C01"])
    assert report.results[0].verdict is Verdict.INCONCLUSIVE
    report2, _, _ = _run("enforced", ["C01"], simulate_control_failure=True)
    assert report2.results[0].verdict is Verdict.INCONCLUSIVE


def test_4_timeout_ambiguity_is_inconclusive():
    report, _, _ = _run("restricted_timeout", ["C01", "C02", "C06"])
    for result in report.results:
        assert result.verdict is Verdict.INCONCLUSIVE


def test_5_rate_limit_and_5xx_are_inconclusive():
    for behaviour in ("rate_limited", "server_error"):
        report, _, _ = _run(behaviour, ["C01", "C02"])
        for result in report.results:
            assert result.verdict is Verdict.INCONCLUSIVE
            assert "provider error" in result.reason


def test_6_secrets_never_appear_in_report_or_logs(caplog):
    report, _, redactor = _run("enforced", ["C04", "C05"],
                              echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    text = to_json(report)
    assert redactor.values, "the contracts must register their secrets with the redactor"
    for value in redactor.values:
        assert value not in text
    assert "e2b.secrets" not in text
    # also check the log capture
    for record in caplog.records:
        assert "e2b.secrets" not in record.getMessage()


def test_7_unsupported_capability_is_unsupported_not_enforced():
    report, _, _ = _run("unsupported_secrets", ["C04", "C05"])
    for result in report.results:
        assert result.verdict is Verdict.UNSUPPORTED
    assert report.summary()["ENFORCED"] == 0


def test_8_cleanup_kills_all_sandboxes_by_default():
    report, provider, _ = _run("enforced", ["C01", "C02", "C03", "C04", "C06"])
    assert provider.live_sandboxes() == []
    assert report.sandboxes
    assert all(record.killed for record in report.sandboxes)


def test_9_every_verdict_is_exercised():
    seen = set()
    for behaviour, contracts in [
        ("enforced", ["C01"]),
        ("misconfigured", ["C01"]),
        ("control_fail", ["C01"]),
        ("unsupported_secrets", ["C04"]),
    ]:
        report, _, _ = _run(behaviour, contracts)
        seen.update(r.verdict for r in report.results)
    assert seen == {Verdict.ENFORCED, Verdict.WEAKER, Verdict.INCONCLUSIVE, Verdict.UNSUPPORTED}


def test_10_repeatability_is_identical():
    verdicts = []
    for _ in range(5):
        report, _, _ = _run("enforced", ["C01", "C02", "C03", "C06"])
        verdicts.append(tuple(r.verdict.value for r in report.results))
    assert len(set(verdicts)) == 1


def test_report_passes_schema_validation():
    report, _, _ = _run("enforced", ["C01", "C02", "C03", "C04", "C06"])
    assert validate_report(json.loads(to_json(report))) == []
