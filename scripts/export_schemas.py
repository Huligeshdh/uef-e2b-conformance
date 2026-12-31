"""Export the language-neutral contract catalogue and verdict definitions.

Writes ``schemas/contracts.json`` and ``schemas/verdicts.json`` from the Python
engine, which is the single source of truth.  ``tests/unit/test_shared_schemas.py``
fails if the committed files drift from the code.
"""
from __future__ import annotations

import json
from pathlib import Path

from uef_conformance.contracts import ALL_CONTRACTS
from uef_conformance.models import CONTRACT_SET_VERSION, SCHEMA_VERSION, Verdict

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"

VERDICT_DEFINITIONS = {
    "ENFORCED": "The claim was tested; the positive control passed and the evidence supports the exact claim.",
    "WEAKER": "The restricted sandbox did something the configured policy should prohibit.",
    "UNSUPPORTED": "The provider does not expose the capability being tested; no claim is made.",
    "INCONCLUSIVE": "No reliable conclusion: failed control, timeout, 429/5xx, ambiguous error, or insufficient evidence.",
}


def contracts_document() -> dict:
    return {
        "contract_set_version": CONTRACT_SET_VERSION,
        "report_schema_version": SCHEMA_VERSION,
        "contracts": [
            {
                "id": c.id,
                "title": c.title,
                "claim": c.claim,
                "capability": c.capability,
                "confounds": list(c.confounds),
                "version": c.version,
            }
            for c in ALL_CONTRACTS
        ],
    }


def verdicts_document() -> dict:
    return {
        "verdicts": [v.value for v in Verdict],
        "definitions": VERDICT_DEFINITIONS,
        "overall_verdict_rule": [
            "WEAKER if any result is WEAKER",
            "else INCONCLUSIVE if any result is INCONCLUSIVE",
            "else UNSUPPORTED if any result is UNSUPPORTED",
            "else ENFORCED (every result is ENFORCED)",
        ],
    }


def main() -> None:
    SCHEMAS.mkdir(exist_ok=True)
    (SCHEMAS / "contracts.json").write_text(
        json.dumps(contracts_document(), indent=2) + "\n", encoding="utf-8"
    )
    (SCHEMAS / "verdicts.json").write_text(
        json.dumps(verdicts_document(), indent=2) + "\n", encoding="utf-8"
    )
    print("wrote schemas/contracts.json and schemas/verdicts.json")


if __name__ == "__main__":
    main()
