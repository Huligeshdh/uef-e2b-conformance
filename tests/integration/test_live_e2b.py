"""Live E2B integration tests (opt-in).

Enable with:
    export E2B_API_KEY=...
    export UEF_LIVE=1
    pytest tests/integration/test_live_e2b.py -v -s

Each test prints the full contract result so the evidence can be inspected.
"""
import json
import os

import pytest

pytestmark = pytest.mark.live

LIVE = os.environ.get("UEF_LIVE") == "1" and bool(os.environ.get("E2B_API_KEY"))
skip_live = pytest.mark.skipif(not LIVE, reason="set UEF_LIVE=1 and E2B_API_KEY to run live tests")


def _run(contract_id, **kwargs):
    from uef_conformance.provider.e2b import E2BProvider
    from uef_conformance.runner import run

    report = run(E2BProvider(), [contract_id], **kwargs)
    result = report.results[0]
    print(json.dumps(result.to_dict(), indent=2))
    return result


@skip_live
def test_live_c02_allow_list():
    from uef_conformance.models import Verdict

    result = _run("C02")
    assert result.verdict in (Verdict.ENFORCED, Verdict.WEAKER, Verdict.INCONCLUSIVE)


@skip_live
def test_live_c03_dns():
    from uef_conformance.models import Verdict

    result = _run("C03")
    assert result.verdict in (Verdict.ENFORCED, Verdict.WEAKER, Verdict.INCONCLUSIVE)


@skip_live
def test_live_c04_secret_channels():
    from uef_conformance.models import Verdict

    result = _run("C04")
    assert result.verdict in (Verdict.ENFORCED, Verdict.WEAKER, Verdict.INCONCLUSIVE)


@skip_live
def test_live_c06_policy_update():
    from uef_conformance.models import Verdict

    result = _run("C06")
    assert result.verdict in (Verdict.ENFORCED, Verdict.WEAKER, Verdict.INCONCLUSIVE)


@skip_live
def test_live_c05_host_bound_credential():
    from uef_conformance.models import Verdict

    echo_a = os.environ.get("UEF_ECHO_HOST_A")
    echo_b = os.environ.get("UEF_ECHO_HOST_B")
    result = _run("C05", echo_host_a=echo_a, echo_host_b=echo_b)
    if not (echo_a and echo_b):
        assert result.verdict is Verdict.INCONCLUSIVE
        return
    assert result.verdict is Verdict.ENFORCED
