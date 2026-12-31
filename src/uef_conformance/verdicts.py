"""Shared verdict primitives.

Contract-specific verdict rules live in each contract module.  This module only
fixes the vocabulary: which probe classifications count as a *definitive*
denial, and which must be treated as ambiguous.

A timeout is never a definitive denial.  It is the single most common way a
conformance tool can lie, so it is mapped to its own state and every contract
maps that state to INCONCLUSIVE.
"""
from __future__ import annotations

#: A connection that was explicitly refused, found unreachable, rejected by a
#: proxy with HTTP 403, or accepted and then closed during the TLS handshake
#: (tls_reset) is a definitive denial.  A tls_reset only counts when the control
#: sandbox completed the same request in the same run, which every contract
#: requires before it will return ENFORCED.
DEFINITIVE_DENIAL_CLASSES = frozenset({"refused", "unreachable", "http_403", "tls_reset"})

#: Classification used when the restricted sandbox successfully performed the
#: action the policy should have prohibited.
ALLOWED_CLASSES = frozenset({"connected", "http_response", "resolved"})

#: Classification used when a DNS lookup failed.
DNS_FAILURE_CLASSES = frozenset({"dns_failure"})


def denial_state(classification: str) -> str:
    """Map a *failed* probe classification to blocked | timeout | ambiguous."""
    if classification in DEFINITIVE_DENIAL_CLASSES:
        return "blocked"
    if classification == "timeout":
        return "timeout"
    return "ambiguous"


def observation_state(ok: bool, classification: str) -> str:
    """Map a probe result to the value recorded in an Observation."""
    if ok:
        return "allowed"
    return denial_state(classification)
