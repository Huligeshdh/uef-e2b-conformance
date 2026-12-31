from uef_conformance.probes import MARKER, build_probe_script, parse_probe_output
from uef_conformance.provider.base import ProbeSpec


def test_tcp_script_contains_target():
    script = build_probe_script(ProbeSpec("tcp", "1.1.1.1:443", 2.0))
    assert "1.1.1.1:443" in script
    assert MARKER in script


def test_parse_probe_output_reads_last_marker_line():
    stdout = "noise\n" + MARKER + '{"classification": "refused", "ok": false}\n'
    data = parse_probe_output(stdout)
    assert data == {"classification": "refused", "ok": False}


def test_parse_probe_output_returns_none_without_marker():
    assert parse_probe_output("nothing here") is None
    assert parse_probe_output("") is None


def test_http_script_embeds_headers():
    script = build_probe_script(
        ProbeSpec("http", "https://example.com/", 3.0, {"Authorization": "Bearer X"})
    )
    assert "https://example.com/" in script
    assert "Authorization" in script


def test_unknown_probe_kind_raises():
    import pytest

    with pytest.raises(ValueError):
        build_probe_script(ProbeSpec("bogus", "x"))
