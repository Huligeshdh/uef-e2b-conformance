"""Comparison engine: do two independent runners agree?

Outcomes
--------
REPRODUCED        every clause verdict matches, the evidence is valid and the two statements come
                  from distinct operators, keys, environments and providers
NOT_DEMONSTRATED  the evidence matches but independence is missing (same operator, key,
                  environment or provider)
INCONCLUSIVE      the evidence disagrees, is invalid, expired, unstable, or carries an
                  infrastructure error

There is no majority voting: repeats that disagree make a statement unstable, and an unstable
statement can never be REPRODUCED.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from .statements import REQUIRED_FIELDS, verify_statement
from .suite import POLICY

REPRODUCED = "REPRODUCED"
NOT_DEMONSTRATED = "NOT_DEMONSTRATED"
INCONCLUSIVE = "INCONCLUSIVE"


@dataclass
class Agreement:
    outcome: str
    reasons: list[str] = field(default_factory=list)
    checks: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"outcome": self.outcome, "reasons": list(self.reasons), "checks": dict(self.checks)}


def _parse_time(value: Any) -> Optional[datetime]:
    if not isinstance(value, str):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _structure_problems(statement: Any) -> list[str]:
    if not isinstance(statement, dict):
        return ["statement is not a JSON object"]
    problems = [f"missing field {name}" for name in REQUIRED_FIELDS if name not in statement]
    if "signature" not in statement:
        problems.append("missing field signature")
    clauses = statement.get("clauses")
    if not isinstance(clauses, list) or not clauses:
        problems.append("clauses is not a non-empty list")
    else:
        for clause in clauses:
            if not isinstance(clause, dict) or "id" not in clause or "verdict" not in clause:
                problems.append("a clause has no id/verdict")
                break
    for section in ("suite", "policy", "oracle", "runner", "key"):
        if section in statement and not isinstance(statement.get(section), dict):
            problems.append(f"{section} is not an object")
    return problems


def compare(
    statement_a: dict[str, Any],
    statement_b: dict[str, Any],
    *,
    policy: Optional[dict[str, Any]] = None,
    now: Optional[datetime] = None,
) -> Agreement:
    policy = policy or POLICY
    now = now or datetime.now(timezone.utc)
    checks: dict[str, str] = {}
    hard_failures: list[str] = []
    independence_gaps: list[str] = []

    def hard(name: str, message: str) -> None:
        checks[name] = "fail"
        hard_failures.append(message)

    # 1. structure ---------------------------------------------------------
    for label, statement in (("a", statement_a), ("b", statement_b)):
        problems = _structure_problems(statement)
        checks[f"structure_{label}"] = "fail" if problems else "ok"
        if problems:
            hard(f"structure_{label}", f"malformed evidence in statement {label}: {problems[0]}")
    if hard_failures:
        return Agreement(INCONCLUSIVE, hard_failures, checks)

    # 1b. repeats ----------------------------------------------------------
    for label, statement in (("a", statement_a), ("b", statement_b)):
        try:
            count = int(statement.get("repeats", 0))
        except (TypeError, ValueError):
            count = 0
        required = int(policy.get("repeats", 1))
        if count < required:
            hard(f"repeats_{label}", f"statement {label} has {count} repeats; the policy requires {required}")

    # 2. signatures --------------------------------------------------------
    for label, statement in (("a", statement_a), ("b", statement_b)):
        valid = verify_statement(statement)
        checks[f"signature_{label}"] = "ok" if valid else "fail"
        if not valid:
            hard(f"signature_{label}", f"signature of statement {label} is invalid or was tampered with")

    # 3. validity window ---------------------------------------------------
    for label, statement in (("a", statement_a), ("b", statement_b)):
        expires = _parse_time(statement.get("expires_at"))
        if expires is None or expires <= now:
            hard(f"expiry_{label}", f"statement {label} is expired or has an unreadable expires_at")

    # 4. pinned inputs -----------------------------------------------------
    def same(section: str, key: str, name: str) -> None:
        left = statement_a.get(section, {}).get(key)
        right = statement_b.get(section, {}).get(key)
        if left == right and left is not None:
            checks[name] = "ok"
        else:
            hard(name, f"{name.replace('_', ' ')} mismatch: {left!r} != {right!r}")

    same("suite", "sha256", "suite_hash")
    same("policy", "sha256", "policy_hash")
    same("oracle", "implementation_sha256", "oracle_lineage")

    if statement_a.get("config_digest") == statement_b.get("config_digest") and statement_a.get("config_digest"):
        checks["config_digest"] = "ok"
    else:
        hard("config_digest", "configuration digest mismatch")

    # 5. clauses -----------------------------------------------------------
    clauses_a = {c["id"]: c for c in statement_a.get("clauses", [])}
    clauses_b = {c["id"]: c for c in statement_b.get("clauses", [])}
    if set(clauses_a) == set(clauses_b):
        checks["clause_set"] = "ok"
    else:
        hard("clause_set", "the two statements do not cover the same clauses")

    for cid in sorted(set(clauses_a) & set(clauses_b)):
        ca, cb = clauses_a[cid], clauses_b[cid]
        if ca.get("verdict") != cb.get("verdict"):
            hard(f"verdict_{cid}", f"runner disagreement on {cid}: {ca.get('verdict')} != {cb.get('verdict')}")
            continue
        if ca.get("verdict") == "INCONCLUSIVE" or cb.get("verdict") == "INCONCLUSIVE":
            hard(f"verdict_{cid}", f"{cid} is INCONCLUSIVE in the evidence; no claim is made")
            continue
        if not ca.get("stable", False) or not cb.get("stable", False):
            hard(f"stability_{cid}", f"{cid} repeats are not unanimous (no majority voting)")
            continue
        if ca.get("infrastructure_errors") or cb.get("infrastructure_errors"):
            hard(f"infrastructure_{cid}", f"{cid} carries an infrastructure error")
            continue
        if policy.get("require_control_pass"):
            statuses = {ca.get("control_status"), cb.get("control_status")}
            if statuses - {"PASS"}:
                hard(f"control_{cid}", f"{cid} control status is not PASS on both sides: {sorted(statuses)}")
                continue
        checks[f"clause_{cid}"] = "ok"

    # 6. independence ------------------------------------------------------
    def distinct(section: str, key: str, name: str, message: str) -> None:
        left = statement_a.get(section, {}).get(key)
        right = statement_b.get(section, {}).get(key)
        if left is not None and right is not None and left != right:
            checks[name] = "ok"
        else:
            checks[name] = "fail"
            independence_gaps.append(message)

    if policy.get("require_distinct_operator", True):
        distinct("runner", "operator", "distinct_operator", "both statements name the same operator")
    if policy.get("require_distinct_key", True):
        distinct("key", "key_id", "distinct_key", "both statements were signed with the same key")
    if policy.get("require_distinct_environment", True):
        distinct("runner", "environment_digest", "distinct_environment", "both runners ran on the same machine")
    if policy.get("require_distinct_provider", True):
        distinct("runner", "provider", "distinct_provider", "both statements name the same provider")

    if hard_failures:
        return Agreement(INCONCLUSIVE, hard_failures, checks)
    if independence_gaps:
        return Agreement(NOT_DEMONSTRATED, independence_gaps, checks)
    return Agreement(REPRODUCED, ["all clauses match and the runners are independent"], checks)
