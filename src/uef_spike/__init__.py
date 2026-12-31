"""UEF Validation Spike v0.1 — Phase 1: independent runners and the comparison engine.

The spike re-uses the existing contract engine (``uef_conformance``) unchanged and adds:

* a content-addressed suite and policy (``suite``),
* a runner identity with an Ed25519 signing key (``identity``),
* signed conformance statements (``statements``),
* a runner that executes the pinned suite N times and signs the result (``runner``),
* a comparison engine that returns REPRODUCED / NOT_DEMONSTRATED / INCONCLUSIVE (``compare``).

The existing ``uef_conformance`` package and the ``uef`` SDK are untouched.
"""
from .canonical import canonical_bytes, sha256_hex, sha256_prefixed
from .compare import Agreement, compare
from .identity import RunnerIdentity, environment_fingerprint, oracle_fingerprint
from .runner import Runner
from .statements import sign_statement, verify_statement
from .suite import POLICY, SUITE, policy_hash, suite_hash

__version__ = "0.1.0"

__all__ = [
    "Agreement",
    "Runner",
    "RunnerIdentity",
    "POLICY",
    "SUITE",
    "canonical_bytes",
    "compare",
    "environment_fingerprint",
    "oracle_fingerprint",
    "policy_hash",
    "sha256_hex",
    "sha256_prefixed",
    "sign_statement",
    "suite_hash",
    "verify_statement",
]
