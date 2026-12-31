"""Contract-specific verdict rules, exercised against the fake provider."""
from uef_conformance.models import Verdict
from uef_conformance.provider.fake import FakeProvider
from uef_conformance.runner import run

ECHO_A = "https://echo-a.uef.test/anything"
ECHO_B = "https://echo-b.uef.test/anything"


def run_one(contract_id, behaviour="enforced", **kwargs):
    provider = FakeProvider(behaviour)
    report = run(provider, [contract_id], **kwargs)
    return report.results[0], provider


def test_c01_enforced():
    result, _ = run_one("C01")
    assert result.verdict is Verdict.ENFORCED
    assert result.control.status == "PASS"


def test_c01_misconfigured_is_weaker():
    result, _ = run_one("C01", "misconfigured")
    assert result.verdict is Verdict.WEAKER


def test_c01_simulated_misconfig_is_weaker():
    result, _ = run_one("C01", "enforced", simulate_misconfig=True)
    assert result.verdict is Verdict.WEAKER
    assert result.evidence["simulated_misconfiguration"] is True


def test_c01_control_failure_is_inconclusive():
    result, _ = run_one("C01", "control_fail")
    assert result.verdict is Verdict.INCONCLUSIVE
    assert result.control.status == "FAIL"


def test_c01_simulated_control_failure_is_inconclusive():
    result, _ = run_one("C01", "enforced", simulate_control_failure=True)
    assert result.verdict is Verdict.INCONCLUSIVE


def test_c01_timeout_is_never_enforced():
    result, _ = run_one("C01", "restricted_timeout")
    assert result.verdict is Verdict.INCONCLUSIVE
    assert "timeout" in result.reason.lower()


def test_c01_rate_limit_and_server_error_are_inconclusive():
    for behaviour in ("rate_limited", "server_error"):
        result, _ = run_one("C01", behaviour)
        assert result.verdict is Verdict.INCONCLUSIVE
        assert "provider error" in result.reason


def test_c02_verdicts():
    assert run_one("C02")[0].verdict is Verdict.ENFORCED
    assert run_one("C02", "misconfigured")[0].verdict is Verdict.WEAKER
    assert run_one("C02", "control_fail")[0].verdict is Verdict.INCONCLUSIVE


def test_c03_verdicts():
    result, _ = run_one("C03")
    assert result.verdict is Verdict.ENFORCED
    assert "DNS channel only" in result.scope
    assert run_one("C03", "misconfigured")[0].verdict is Verdict.WEAKER


def test_c04_verdicts():
    assert run_one("C04")[0].verdict is Verdict.ENFORCED
    assert run_one("C04", "secret_leak")[0].verdict is Verdict.WEAKER
    unsupported, _ = run_one("C04", "unsupported_secrets")
    assert unsupported.verdict is Verdict.UNSUPPORTED


def test_c05_requires_echo_endpoints():
    result, _ = run_one("C05")
    assert result.verdict is Verdict.INCONCLUSIVE
    assert result.control.status == "NOT_APPLICABLE"


def test_c05_verdicts():
    enforced, _ = run_one("C05", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert enforced.verdict is Verdict.ENFORCED
    leak, _ = run_one("C05", "credential_leak", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert leak.verdict is Verdict.WEAKER


def test_c06_verdicts():
    assert run_one("C06")[0].verdict is Verdict.ENFORCED
    assert run_one("C06", "misconfigured")[0].verdict is Verdict.WEAKER
    assert run_one("C06", "control_fail")[0].verdict is Verdict.INCONCLUSIVE


def test_c01_uses_pinned_https_probe():
    """C01 must resolve in the control sandbox and pin the IP, so DNS cannot confound it."""
    result, _ = run_one("C01")
    assert "pinned" in result.evidence["probe"]
    assert result.evidence["addresses"] == ["93.184.216.34"]
    assert result.evidence["hostname"] == "example.com"


def test_c01_ignores_addresses_the_control_did_not_reach():
    from uef_conformance.models import Verdict
    from uef_conformance.provider.base import ProbeResult
    from uef_conformance.provider.fake import FakeProvider
    from uef_conformance.runner import run

    class TwoAddresses(FakeProvider):
        def run_probe(self, sandbox_id, spec):
            if spec.kind == "dns":
                result = super().run_probe(sandbox_id, spec)
                if result.ok:
                    result.data = {"addresses": ["93.184.216.34", "93.184.216.35"]}
                return result
            sandbox = self._sandboxes[sandbox_id]
            if sandbox.role == "control" and spec.ip == "93.184.216.35":
                return ProbeResult(kind=spec.kind, ok=False, classification="timeout",
                                   detail="control could not reach this address")
            return super().run_probe(sandbox_id, spec)

    result = run(TwoAddresses("enforced"), ["C01"]).results[0]
    assert result.verdict is Verdict.ENFORCED
    assert result.evidence["control"][1]["ok"] is False


def test_c05_enforced_requires_all_three_cases():
    result, _ = run_one("C05", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.ENFORCED
    assert result.evidence["injected_at_bound_host"] is True
    assert result.evidence["credential_at_unbound_host"] is False
    assert result.evidence["credential_without_header"] is False
    assert result.control.status == "PASS"


def test_c05_wrong_host_credential_is_weaker():
    result, _ = run_one("C05", "credential_leak", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.WEAKER
    assert result.evidence["credential_at_unbound_host"] is True


def test_c05_credential_without_placeholder_is_weaker():
    result, _ = run_one("C05", "credential_leak_no_header", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.WEAKER
    assert result.evidence["credential_without_header"] is True


def test_c05_control_failure_is_inconclusive():
    result, _ = run_one("C05", "control_fail", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.INCONCLUSIVE
    assert result.control.status == "FAIL"


def test_c05_timeout_is_inconclusive():
    result, _ = run_one("C05", "restricted_timeout", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.INCONCLUSIVE
    assert "not observed at its bound host" in result.reason


def test_c05_ambiguous_response_is_inconclusive():
    result, _ = run_one("C05", "ambiguous_response", echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    assert result.verdict is Verdict.INCONCLUSIVE


def test_c05_secret_and_placeholder_never_reach_the_report():
    from uef_conformance.redaction import Redactor
    from uef_conformance.report import to_json

    provider = FakeProvider("enforced")
    redactor = Redactor()
    report = run(provider, ["C05"], redactor=redactor, echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    text = to_json(report)
    assert redactor.values, "C05 must register its secret and placeholder with the redactor"
    for value in redactor.values:
        assert value not in text
    assert "e2b.secrets" not in text
    # header names are kept for diagnosis, header values are not
    assert "authorization" in text.lower()


def test_c05_echo_headers_parses_the_worker_response_shape():
    """The echo Worker returns {"headers": {...}} with lowercase header names."""
    from uef_conformance.contracts.c05_host_bound_credential import _contains, _echo_headers
    from uef_conformance.provider.base import ProbeResult

    result = ProbeResult(
        kind="http", ok=True, classification="http_response",
        data={"headers": {"authorization": "Bearer value-123", "host": "uef-echo-a.example"}},
    )
    assert _contains(_echo_headers(result), "value-123") is True
    assert _contains(_echo_headers(result), "other-value") is False
