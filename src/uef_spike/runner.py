"""Runner A / Runner B: execute the pinned suite N times and sign the resulting statement.

The runner does not implement any contract logic: it calls the existing
``uef_conformance.runner.run`` engine unchanged, so a spike statement and a CLI report always
agree about a verdict.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Optional

from uef_conformance.provider.base import Provider
from uef_conformance.runner import run as engine_run

from .identity import RunnerIdentity, environment_digest, environment_fingerprint, oracle_fingerprint
from .statements import STATEMENT_TYPE, STATEMENT_VERSION, sign_statement
from .suite import POLICY, SUITE, clause_ids, policy_hash, suite_hash


def _iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _infrastructure_error(reason: str) -> Optional[str]:
    """Return the infrastructure-error kind when a verdict came from infrastructure, not a claim."""
    if reason.startswith("provider error ("):
        return reason[len("provider error (") :].split(")", 1)[0]
    if reason.startswith("tool error:"):
        return "tool_error"
    if "timeout" in reason.lower():
        return "timeout"
    return None


@dataclass
class Runner:
    """One independently operated runner.

    ``provider_name`` is recorded in the statement; the comparison engine requires the two
    statements to name different providers and to come from different operators, keys and
    environments before it will say REPRODUCED.
    """

    identity: RunnerIdentity
    provider_name: str
    provider_factory: Callable[[], Provider]
    environment: dict[str, str] = field(default_factory=environment_fingerprint)
    repeats: Optional[int] = None
    echo_host_a: Optional[str] = None
    echo_host_b: Optional[str] = None

    def run(
        self,
        *,
        suite: Optional[dict[str, Any]] = None,
        policy: Optional[dict[str, Any]] = None,
        now: Optional[datetime] = None,
    ) -> dict[str, Any]:
        suite = suite or SUITE
        policy = policy or POLICY
        repeats = self.repeats or int(policy["repeats"])
        ids = clause_ids(suite)
        inputs = suite.get("inputs", {})

        per_clause: dict[str, dict[str, Any]] = {
            cid: {"verdicts": [], "control_statuses": [], "reasons": [], "errors": []} for cid in ids
        }
        config_digests: list[str] = []

        for _ in range(repeats):
            provider = self.provider_factory()
            report = engine_run(
                provider,
                ids,
                echo_host_a=self.echo_host_a,
                echo_host_b=self.echo_host_b,
                probe_timeout=float(inputs.get("probe_timeout_seconds", 5.0)),
                sandbox_timeout=int(inputs.get("sandbox_timeout_seconds", 180)),
            )
            config_digests.append(report.config_digest)
            by_id = {r.contract_id: r for r in report.results}
            for cid in ids:
                result = by_id.get(cid)
                if result is None:  # a missing clause is an infrastructure error, never a pass
                    per_clause[cid]["verdicts"].append("INCONCLUSIVE")
                    per_clause[cid]["control_statuses"].append("NOT_APPLICABLE")
                    per_clause[cid]["reasons"].append("clause missing from engine report")
                    per_clause[cid]["errors"].append("missing_clause")
                    continue
                verdict = result.verdict.value
                reason = result.reason
                error = _infrastructure_error(reason)
                if error is not None:
                    # infrastructure errors never become ENFORCED / WEAKER
                    verdict = "INCONCLUSIVE"
                per_clause[cid]["verdicts"].append(verdict)
                per_clause[cid]["control_statuses"].append(result.control.status)
                per_clause[cid]["reasons"].append(reason)
                if error is not None:
                    per_clause[cid]["errors"].append(error)

        clauses: list[dict[str, Any]] = []
        for cid in ids:
            data = per_clause[cid]
            verdicts: list[str] = data["verdicts"]
            stable = len(set(verdicts)) == 1 and len(verdicts) == repeats
            verdict = verdicts[0] if stable else "INCONCLUSIVE"
            control_statuses = data["control_statuses"]
            control_status = control_statuses[0] if len(set(control_statuses)) == 1 else "MIXED"
            if policy.get("require_control_pass") and control_status == "FAIL":
                verdict = "INCONCLUSIVE"
            if data["errors"]:
                verdict = "INCONCLUSIVE"
            clauses.append(
                {
                    "id": cid,
                    "verdicts": verdicts,
                    "verdict": verdict,
                    "stable": stable,
                    "control_status": control_status,
                    "control_statuses": control_statuses,
                    "infrastructure_errors": sorted(set(data["errors"])),
                    "verdict_reason": data["reasons"][-1] if data["reasons"] else "",
                }
            )

        summary: dict[str, int] = {}
        for clause in clauses:
            summary[clause["verdict"]] = summary.get(clause["verdict"], 0) + 1

        issued = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).replace(microsecond=0)
        validity_hours = float(policy.get("statement_validity_hours", 24))
        environment = dict(self.environment)
        body: dict[str, Any] = {
            "statement_version": STATEMENT_VERSION,
            "statement_type": STATEMENT_TYPE,
            "issued_at": _iso(issued),
            "expires_at": _iso(issued + timedelta(hours=validity_hours)),
            "nonce": secrets.token_hex(16),
            "suite": {
                "id": suite["suite_id"],
                "version": suite["suite_version"],
                "sha256": suite_hash(suite),
            },
            "policy": {
                "id": policy["policy_id"],
                "version": policy["policy_version"],
                "sha256": policy_hash(policy),
            },
            "config_digest": config_digests[0] if config_digests else "",
            "config_digest_stable": len(set(config_digests)) <= 1,
            "oracle": oracle_fingerprint(),
            "runner": {
                "id": self.identity.runner_id,
                "operator": self.identity.operator,
                "provider": self.provider_name,
                "environment": environment,
                "environment_digest": environment_digest(environment),
            },
            "key": {
                "algorithm": "ed25519",
                "public_key": self.identity.public_key,
                "key_id": self.identity.key_id(),
            },
            "repeats": repeats,
            "clauses": clauses,
            "summary": summary,
        }
        return sign_statement(body, self.identity.private_key_obj())
