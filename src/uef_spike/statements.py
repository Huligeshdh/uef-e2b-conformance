"""Signed conformance statements (SCITT-shaped JSON envelope with an Ed25519 signature).

A statement is a JSON document. Its signature is computed over the canonical JSON of every field
except ``signature``. This is SCITT-shaped (signed, transparent, content-addressed statement), not
COSE/CBOR: it is a documented simplification for the spike.
"""
from __future__ import annotations

import base64
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .canonical import canonical_bytes

STATEMENT_VERSION = "0.1.0"
STATEMENT_TYPE = "uef.conformance.statement"

REQUIRED_FIELDS = (
    "statement_version",
    "statement_type",
    "issued_at",
    "expires_at",
    "nonce",
    "suite",
    "policy",
    "config_digest",
    "oracle",
    "runner",
    "key",
    "repeats",
    "clauses",
)


def unsigned_body(statement: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in statement.items() if k != "signature"}


def sign_statement(body: dict[str, Any], private_key: Ed25519PrivateKey) -> dict[str, Any]:
    """Return a copy of ``body`` with a ``signature`` field (base64 Ed25519)."""
    signature = private_key.sign(canonical_bytes(unsigned_body(body)))
    signed = dict(body)
    signed["signature"] = base64.b64encode(signature).decode("ascii")
    return signed


def verify_statement(statement: dict[str, Any]) -> bool:
    """Verify the statement's signature against the public key it carries.

    IMPORTANT: this proves only that the holder of the matching private key signed the bytes.
    It does NOT prove who that key belongs to: a fabricated statement signed by a freshly
    generated key passes this check. Binding a key to an operator needs a trusted-key registry
    (out of scope for Phase 1) — see docs/validation-spike/phase1.md.
    """
    try:
        signature = base64.b64decode(statement["signature"].encode("ascii"))
        public_key = Ed25519PublicKey.from_public_bytes(
            base64.b64decode(statement["key"]["public_key"].encode("ascii"))
        )
        public_key.verify(signature, canonical_bytes(unsigned_body(statement)))
        return True
    except (KeyError, ValueError, InvalidSignature, TypeError):
        return False
