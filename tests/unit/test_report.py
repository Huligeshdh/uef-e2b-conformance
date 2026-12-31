from uef_conformance.models import Verdict
from uef_conformance.provider.fake import FakeProvider
from uef_conformance.report import to_json, validate_report
from uef_conformance.runner import run


def test_report_round_trip_is_valid():
    provider = FakeProvider("enforced")
    report = run(provider, ["C01"])
    data = report.to_dict()
    assert validate_report(data) == []
    assert data["results"][0]["verdict"] == "ENFORCED"
    assert data["summary"]["ENFORCED"] == 1


def test_validate_report_flags_bad_verdict():
    provider = FakeProvider("enforced")
    data = run(provider, ["C01"]).to_dict()
    data["results"][0]["verdict"] = "MAYBE"
    problems = validate_report(data)
    assert any("invalid verdict" in p for p in problems)


def test_validate_report_flags_missing_keys():
    problems = validate_report({"results": []})
    assert any("missing top-level key" in p for p in problems)


def test_to_json_is_stable_json():
    provider = FakeProvider("enforced")
    text = to_json(run(provider, ["C01"]))
    import json

    assert json.loads(text)["schema_version"] == "0.1.0"
