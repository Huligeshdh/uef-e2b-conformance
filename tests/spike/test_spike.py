"""Tests for the UEF Validation Spike Phase 1 (runners + comparison engine)."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone

import pytest

from uef_conformance.provider.fake import FakeProvider
from uef_spike import Runner, RunnerIdentity, compare, sign_statement, verify_statement
from uef_spike.compare import INCONCLUSIVE, NOT_DEMONSTRATED, REPRODUCED
from uef_spike.suite import POLICY, SUITE, load_suite, policy_hash, suite_hash, write_pinned

ECHO_A = "https://echo-a.uef.test/anything"
ECHO_B = "https://echo-b.uef.test/anything"


def make_runner(runner_id, operator, provider_name, behaviour="enforced", repeats=3, environment=None):
    identity = RunnerIdentity.generate(runner_id, operator)
    return Runner(
        identity=identity,
        provider_name=provider_name,
        provider_factory=lambda: FakeProvider(behaviour),
        environment=environment
        or {
            "hostname": f"{runner_id}-host",
            "machine_id": f"{runner_id}-machine",
            "os": "test",
            "python": "3.12",
        },
        repeats=repeats,
        echo_host_a=ECHO_A,
        echo_host_b=ECHO_B,
    )


def resigned(statement: dict, private_key, **changes) -> dict:
    """Copy a statement, change fields, and sign it again with the given private key."""
    body = {k: v for k, v in statement.items() if k != "signature"}
    body.update(changes)
    return sign_statement(body, private_key)


@pytest.fixture(scope="module")
def runner_a():
    return make_runner("runner-a", "operator-a", "fake-a")


@pytest.fixture(scope="module")
def runner_b():
    return make_runner("runner-b", "operator-b", "fake-b")


@pytest.fixture(scope="module")
def statement_a(runner_a):
    return runner_a.run()


@pytest.fixture(scope="module")
def statement_b(runner_b):
    return runner_b.run()


# 1. matching runner results -------------------------------------------------
def test_matching_runner_results_are_reproduced(statement_a, statement_b):
    agreement = compare(statement_a, statement_b)
    assert agreement.outcome == REPRODUCED, agreement.reasons
    assert agreement.checks["suite_hash"] == "ok"
    assert agreement.checks["oracle_lineage"] == "ok"


def test_same_oracle_lineage(statement_a, statement_b):
    assert statement_a["oracle"]["implementation_sha256"] == statement_b["oracle"]["implementation_sha256"]
    assert compare(statement_a, statement_b).checks["oracle_lineage"] == "ok"


# 2-4. different pinned inputs ------------------------------------------------
def test_different_suite_hash_is_inconclusive(runner_a, statement_a, statement_b):
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(),
                       suite={**statement_a["suite"], "sha256": "0" * 64})
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["suite_hash"] == "fail"


def test_different_policy_hash_is_inconclusive(runner_a, statement_a, statement_b):
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(),
                       policy={**statement_a["policy"], "sha256": "1" * 64})
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["policy_hash"] == "fail"


def test_different_config_digest_is_inconclusive(runner_a, statement_a, statement_b):
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(), config_digest="sha256:" + "2" * 64)
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["config_digest"] == "fail"


# 6. different oracle lineage ------------------------------------------------
def test_different_oracle_lineage_is_inconclusive(runner_a, statement_a, statement_b):
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(),
                       oracle={**statement_a["oracle"], "implementation_sha256": "sha256:" + "3" * 64})
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["oracle_lineage"] == "fail"


# 7. fabricated evidence ------------------------------------------------------
def test_tampered_statement_is_rejected_by_signature_check(statement_a, statement_b):
    tampered = copy.deepcopy(statement_a)
    tampered["clauses"][0]["verdict"] = "WEAKER"
    assert verify_statement(tampered) is False
    agreement = compare(tampered, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["signature_a"] == "fail"


def test_fabricated_statement_with_a_fresh_key_passes_signature_check(statement_a, statement_b):
    """LIMITATION: signature verification proves possession of a key, not who owns it.

    An attacker who generates a fresh key, claims a new operator and a new environment, and signs
    fabricated verdicts produces a statement that verifies and compares as REPRODUCED. Detecting
    this needs a trusted-key registry (out of scope for Phase 1). This test documents the limit
    rather than pretending it is closed.
    """
    fake_identity = RunnerIdentity.generate("runner-x", "operator-x")
    fabricated = resigned(
        statement_a,
        fake_identity.private_key_obj(),
        key={"algorithm": "ed25519", "public_key": fake_identity.public_key, "key_id": fake_identity.key_id()},
        runner={**statement_a["runner"], "operator": "operator-x", "provider": "fake-x",
                "environment_digest": "sha256:" + "4" * 64},
    )
    assert verify_statement(fabricated) is True
    assert compare(fabricated, statement_b).outcome == REPRODUCED


# 8. infrastructure failures --------------------------------------------------
def test_infrastructure_timeout_is_inconclusive(statement_a):
    runner = make_runner("runner-t", "operator-t", "fake-t", behaviour="restricted_timeout", repeats=1)
    statement = runner.run()
    verdicts = {c["id"]: c["verdict"] for c in statement["clauses"]}
    # a timeout on an egress clause is INCONCLUSIVE, never ENFORCED (C04 checks secrets, not network)
    for cid in ("C01", "C02", "C03", "C06"):
        assert verdicts[cid] == "INCONCLUSIVE", cid
    assert all(c["stable"] for c in statement["clauses"])
    # comparing a timeout run with a clean run cannot reproduce
    assert compare(statement_a, statement).outcome == INCONCLUSIVE


def test_server_error_never_becomes_a_pass():
    runner = make_runner("runner-e", "operator-e", "fake-e", behaviour="server_error", repeats=1)
    statement = runner.run()
    for clause in statement["clauses"]:
        assert clause["verdict"] == "INCONCLUSIVE"
        if clause["id"] != "C05":  # C05 has no echo host here -> also INCONCLUSIVE
            assert "server_error" in clause["infrastructure_errors"]


# 9. malformed evidence --------------------------------------------------------
def test_malformed_evidence_is_inconclusive(statement_a):
    agreement = compare({"statement_type": "nope"}, statement_a)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["structure_a"] == "fail"
    agreement2 = compare(statement_a, "not a dict")  # type: ignore[arg-type]
    assert agreement2.outcome == INCONCLUSIVE


# 10. runner disagreement --------------------------------------------------------
def test_runner_disagreement_is_inconclusive(runner_a, statement_a):
    other = make_runner("runner-m", "operator-m", "fake-m", behaviour="misconfigured").run()
    agreement = compare(statement_a, other)
    assert agreement.outcome == INCONCLUSIVE
    assert any("runner disagreement" in reason for reason in agreement.reasons)


# independence ---------------------------------------------------------------
def test_same_operator_is_not_demonstrated(runner_a, statement_a):
    other = make_runner("runner-c", "operator-a", "fake-c").run()
    agreement = compare(statement_a, other)
    assert agreement.outcome == NOT_DEMONSTRATED
    assert agreement.checks["distinct_operator"] == "fail"


def test_same_key_is_not_demonstrated(runner_a, statement_a, runner_b, statement_b):
    reused = resigned(statement_b, runner_a.identity.private_key_obj(),
                      key={**statement_b["key"], "public_key": runner_a.identity.public_key,
                           "key_id": runner_a.identity.key_id()})
    agreement = compare(statement_a, reused)
    assert agreement.outcome == NOT_DEMONSTRATED
    assert agreement.checks["distinct_key"] == "fail"


def test_same_environment_is_not_demonstrated(runner_a, statement_a):
    same_env = dict(statement_a["runner"]["environment"])
    other = make_runner("runner-d", "operator-d", "fake-d", environment=same_env).run()
    agreement = compare(statement_a, other)
    assert agreement.outcome == NOT_DEMONSTRATED
    assert agreement.checks["distinct_environment"] == "fail"


def test_same_provider_is_not_demonstrated(runner_a, statement_a):
    other = make_runner("runner-p", "operator-p", "fake-a").run()
    agreement = compare(statement_a, other)
    assert agreement.outcome == NOT_DEMONSTRATED
    assert agreement.checks["distinct_provider"] == "fail"


# validity, repeats, stability ---------------------------------------------------
def test_expired_statement_is_inconclusive(statement_a, statement_b):
    future = datetime.now(timezone.utc) + timedelta(hours=48)
    agreement = compare(statement_a, statement_b, now=future)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["expiry_a"] == "fail"


def test_too_few_repeats_is_inconclusive(runner_a, statement_a, statement_b):
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(), repeats=1)
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["repeats_a"] == "fail"


def test_non_unanimous_repeats_are_not_averaged(runner_a, statement_a, statement_b):
    clauses = copy.deepcopy(statement_a["clauses"])
    clauses[0]["verdicts"] = ["ENFORCED", "ENFORCED", "WEAKER"]  # 2 of 3 agree: no majority voting
    clauses[0]["stable"] = False
    mutated = resigned(statement_a, runner_a.identity.private_key_obj(), clauses=clauses)
    agreement = compare(mutated, statement_b)
    assert agreement.outcome == INCONCLUSIVE
    assert agreement.checks["stability_C01"] == "fail"


def test_runner_marks_unstable_repeats_as_inconclusive():
    behaviours = ["enforced", "misconfigured", "enforced"]
    calls = {"i": 0}

    def factory():
        behaviour = behaviours[calls["i"] % len(behaviours)]
        calls["i"] += 1
        return FakeProvider(behaviour)

    identity = RunnerIdentity.generate("runner-u", "operator-u")
    runner = Runner(identity=identity, provider_name="fake-u", provider_factory=factory,
                    environment={"hostname": "h", "machine_id": "m", "os": "t", "python": "3"},
                    repeats=3, echo_host_a=ECHO_A, echo_host_b=ECHO_B)
    statement = runner.run()
    clause = next(c for c in statement["clauses"] if c["id"] == "C01")
    assert clause["stable"] is False
    assert clause["verdict"] == "INCONCLUSIVE"


# suite / statement integrity -----------------------------------------------------
def test_suite_is_content_addressed_and_round_trips(tmp_path):
    assert suite_hash() == suite_hash(SUITE)
    assert policy_hash() == policy_hash(POLICY)
    write_pinned(tmp_path)
    assert load_suite(tmp_path / "suite.json") == SUITE
    (tmp_path / "suite.json").write_text('{"tampered": true}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_suite(tmp_path / "suite.json")


def test_statement_carries_runner_identity_and_oracle(statement_a):
    assert statement_a["runner"]["id"] == "runner-a"
    assert statement_a["runner"]["operator"] == "operator-a"
    assert statement_a["oracle"]["implementation_sha256"].startswith("sha256:")
    assert statement_a["key"]["algorithm"] == "ed25519"
    assert verify_statement(statement_a) is True
    assert statement_a["suite"]["sha256"] == suite_hash()
    assert statement_a["policy"]["sha256"] == policy_hash()
