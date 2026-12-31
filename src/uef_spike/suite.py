"""The pinned, content-addressed conformance suite and agreement policy.

Both runners load exactly this suite and this policy. Their SHA-256 hashes go into every
statement, so two statements can only be compared when they were produced from the same pinned
inputs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .canonical import sha256_hex

SUITE_VERSION = "0.1.0"
POLICY_VERSION = "0.1.0"

SUITE: dict[str, Any] = {
    "suite_id": "uef-e2b-conformance",
    "suite_version": SUITE_VERSION,
    "description": (
        "Six E2B conformance clauses executed by the existing uef_conformance contract engine. "
        "Each clause returns ENFORCED, WEAKER, UNSUPPORTED or INCONCLUSIVE."
    ),
    "clauses": [
        {"id": "C01", "title": "Deny-all egress"},
        {"id": "C02", "title": "Domain allow-list"},
        {"id": "C03", "title": "DNS under deny-all"},
        {"id": "C04", "title": "Secret exposure through environment, process and log channels"},
        {"id": "C05", "title": "Host-bound credential injection"},
        {"id": "C06", "title": "Runtime network-policy update"},
    ],
    "verdict_domain": ["ENFORCED", "WEAKER", "UNSUPPORTED", "INCONCLUSIVE"],
    "controls": {
        "positive": (
            "every clause runs an unrestricted control sandbox in the same run; a clause is only "
            "eligible for ENFORCED when control.status == PASS"
        ),
        "negative": (
            "a deliberately open sandbox (fake provider behaviour 'misconfigured') must produce "
            "WEAKER on the egress clauses; a clause that reports ENFORCED there is a measurement bug"
        ),
        "control_failure_rule": "control.status == FAIL forces the clause verdict to INCONCLUSIVE",
    },
    "inputs": {
        "allowed_host": "example.com",
        "denied_host": "example.net",
        "dns_name": "example.com",
        "probe_timeout_seconds": 5.0,
        "sandbox_timeout_seconds": 180,
        "echo_hosts_required_for": ["C05"],
    },
}

POLICY: dict[str, Any] = {
    "policy_id": "uef-spike-agreement-policy",
    "policy_version": POLICY_VERSION,
    "repeats": 3,
    "require_unanimous_repeats": True,
    "require_control_pass": True,
    "statement_validity_hours": 24,
    "require_same_suite_hash": True,
    "require_same_policy_hash": True,
    "require_same_config_digest": True,
    "require_same_oracle_lineage": True,
    "require_distinct_operator": True,
    "require_distinct_key": True,
    "require_distinct_environment": True,
    "require_distinct_provider": True,
    "majority_voting": False,
    "outcomes": ["REPRODUCED", "NOT_DEMONSTRATED", "INCONCLUSIVE"],
}

# hashes computed from the pinned documents (canonical JSON)
SUITE_SHA256 = sha256_hex(SUITE)
POLICY_SHA256 = sha256_hex(POLICY)


def suite_hash(suite: dict[str, Any] | None = None) -> str:
    return sha256_hex(suite if suite is not None else SUITE)


def policy_hash(policy: dict[str, Any] | None = None) -> str:
    return sha256_hex(policy if policy is not None else POLICY)


def clause_ids(suite: dict[str, Any] | None = None) -> list[str]:
    return [c["id"] for c in (suite if suite is not None else SUITE)["clauses"]]


def write_pinned(directory: str | Path) -> tuple[Path, Path]:
    """Write the pinned suite and policy to ``directory`` (canonical JSON)."""
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    suite_path = target / "suite.json"
    policy_path = target / "policy.json"
    suite_path.write_text(json.dumps(SUITE, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    policy_path.write_text(json.dumps(POLICY, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return suite_path, policy_path


def load_suite(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if sha256_hex(data) != SUITE_SHA256:
        raise ValueError(
            "suite file does not match the pinned suite (sha256 mismatch); "
            "both runners must execute the same pinned suite"
        )
    return data
