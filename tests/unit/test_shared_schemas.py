"""The language-neutral schemas must match the Python engine (single source of truth)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import export_schemas  # noqa: E402


def test_contracts_schema_is_current():
    on_disk = json.loads((ROOT / "schemas" / "contracts.json").read_text(encoding="utf-8"))
    assert on_disk == export_schemas.contracts_document()


def test_verdicts_schema_is_current():
    on_disk = json.loads((ROOT / "schemas" / "verdicts.json").read_text(encoding="utf-8"))
    assert on_disk == export_schemas.verdicts_document()


def test_report_schema_validates_the_example_report():
    from jsonschema import Draft202012Validator

    schema = json.loads((ROOT / "docs" / "report-schema.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / "examples" / "report.example.json").read_text(encoding="utf-8"))
    assert list(Draft202012Validator(schema).iter_errors(data)) == []
