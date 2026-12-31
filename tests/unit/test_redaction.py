from uef_conformance.redaction import REDACTED, Redactor, RedactingFilter
import logging


def test_redacts_registered_value():
    r = Redactor(["supersecret-value"])
    assert r.redact("the value is supersecret-value here") == f"the value is {REDACTED} here"


def test_ignores_short_values():
    r = Redactor(["ab"])
    assert r.redact("abc") == "abc"


def test_redacts_nested_structures():
    r = Redactor(["tok-12345"])
    obj = {"a": ["x tok-12345 y", {"b": "tok-12345"}], "n": 3}
    out = r.redact_obj(obj)
    assert "tok-12345" not in str(out)
    assert out["n"] == 3


def test_logging_filter_redacts():
    r = Redactor(["tok-12345"])
    f = RedactingFilter(r)
    record = logging.LogRecord("x", logging.INFO, __file__, 1, "value=%s", ("tok-12345",), None)
    assert f.filter(record) is True
    assert "tok-12345" not in record.getMessage()
