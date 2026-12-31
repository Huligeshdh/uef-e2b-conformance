# UEF Validation Spike v0.1 — Phase 1: independent runners

Status: **implemented and tested in fake mode; independent reproduction NOT DEMONSTRATED** (see
"Gate 2" below). Nothing in `uef_conformance` or `uef` was changed.

> Note on the specification: the Threat Model v0.2 and Validation Spike v0.1 documents were not
> present in this repository or in the build environment when this phase was written. The
> implementation follows the Phase 1 brief; if the specification defines a different statement
> schema or a different Gate 2 rule, the statement format and the comparison policy are the two
> places to align.

## Implementation map

| Piece | File | Notes |
| --- | --- | --- |
| Canonical JSON + SHA-256 | `src/uef_spike/canonical.py` | content addressing for suite, policy, statements |
| Pinned suite + policy | `src/uef_spike/suite.py`, `spike/suite.json`, `spike/policy.json` | both runners load the same hashes |
| Runner identity (Ed25519 key) | `src/uef_spike/identity.py` | key id = sha256 of the public key |
| Environment fingerprint + oracle lineage | `src/uef_spike/identity.py` | hostname, machine-id, OS, Python; hash of the `uef_conformance` sources |
| Signed statement | `src/uef_spike/statements.py` | SCITT-shaped JSON + Ed25519 signature (not COSE/CBOR) |
| Runner (A or B) | `src/uef_spike/runner.py` | calls `uef_conformance.runner.run` N times, never re-implements a verdict |
| Comparison engine | `src/uef_spike/compare.py` | REPRODUCED / NOT_DEMONSTRATED / INCONCLUSIVE |
| CLI | `src/uef_spike/cli.py`, `__main__.py` | `python -m uef_spike …` and `uef-spike` |
| Tests | `tests/spike/test_spike.py` | 22 tests |

Reused unchanged: `uef_conformance.runner.run`, the six contracts, the verdict rules, the fake and
E2B providers, `uef_conformance.report` validation.

## The pinned suite and policy

`spike/suite.json` and `spike/policy.json` are written from `suite.py`; the hashes are:

```
suite_sha256  b7a25ce60e3018c7728d793726a7b687d886926b1093d3ac8f6bc8b87f553eef
policy_sha256 8f5de5e311cc8bdb235ffc91262cb4cb65f1208e153d00940f861e35dad5c86c
```

The suite pins: the six clauses (C01–C06), the verdict domain, the positive control rule (control
`PASS` required for `ENFORCED`), the negative control (a `misconfigured` sandbox must give
`WEAKER`), and the inputs (hosts, timeouts, echo-host requirement for C05).
The policy pins: `repeats = 3`, unanimous repeats (no majority voting), control pass required,
statement validity 24 hours, and the four independence requirements (operator, key, environment,
provider).

`load_suite()` refuses a suite file whose hash differs from the pinned suite.

## Statement

```json
{
  "statement_version": "0.1.0",
  "statement_type": "uef.conformance.statement",
  "issued_at": "2026-12-31T15:37:46Z",
  "expires_at": "2027-01-01T15:37:46Z",
  "nonce": "…",
  "suite":   {"id": "uef-e2b-conformance", "version": "0.1.0", "sha256": "…"},
  "policy":  {"id": "uef-spike-agreement-policy", "version": "0.1.0", "sha256": "…"},
  "config_digest": "sha256:…",
  "oracle":  {"name": "uef-conformance", "version": "0.2.0", "implementation_sha256": "sha256:…"},
  "runner":  {"id": "runner-a", "operator": "operator-a", "provider": "fake",
              "environment": {"hostname": "…", "machine_id": "…", "os": "…", "python": "3.12"},
              "environment_digest": "sha256:…"},
  "key":     {"algorithm": "ed25519", "public_key": "…", "key_id": "sha256:…"},
  "repeats": 3,
  "clauses": [{"id": "C01", "verdicts": ["ENFORCED","ENFORCED","ENFORCED"], "verdict": "ENFORCED",
               "stable": true, "control_status": "PASS", "control_statuses": ["PASS","PASS","PASS"],
               "infrastructure_errors": [], "verdict_reason": "…"}],
  "summary": {"ENFORCED": 6},
  "signature": "base64(Ed25519 over canonical JSON without 'signature')"
}
```

Rules the runner enforces:

- a repeat that disagrees with the others makes the clause **unstable → INCONCLUSIVE** (no majority);
- a provider error / tool error / timeout sets `infrastructure_errors` and forces **INCONCLUSIVE** —
  an infrastructure error is never a pass;
- a `control_status == FAIL` forces **INCONCLUSIVE**.

**Signature limitation (important).** `verify_statement` proves only that the holder of the private
key signed these bytes. It does **not** prove who owns the key: anyone can generate a fresh key,
claim a new operator and environment, and sign fabricated verdicts that verify. Detecting that
needs a trusted-key registry (Phase 2/3). `test_fabricated_statement_with_a_fresh_key_passes_signature_check`
documents this rather than hiding it.

## Comparison rules (`compare`)

| Check | Failure outcome |
| --- | --- |
| structure of both statements | INCONCLUSIVE |
| signature of both statements | INCONCLUSIVE |
| `expires_at` in the future | INCONCLUSIVE |
| `repeats` ≥ policy repeats | INCONCLUSIVE |
| suite hash equal | INCONCLUSIVE |
| policy hash equal | INCONCLUSIVE |
| oracle implementation hash equal (same lineage) | INCONCLUSIVE |
| config digest equal | INCONCLUSIVE |
| same clause set | INCONCLUSIVE |
| per-clause verdicts equal | INCONCLUSIVE |
| repeats unanimous on both sides | INCONCLUSIVE |
| no infrastructure error | INCONCLUSIVE |
| control PASS on both sides | INCONCLUSIVE |
| distinct operator, key, environment, provider | **NOT_DEMONSTRATED** |

If nothing fails and the four independence checks pass → **REPRODUCED**.
No majority voting anywhere.

## Commands

```bash
pip install -e ".[dev]"

# 1. pinned suite + policy (prints the hashes)
python -m uef_spike suite --write spike

# 2. one identity per runner (different operator, different key)
python -m uef_spike identity new --file id-a.json --runner-id runner-a --operator operator-a
python -m uef_spike identity new --file id-b.json --runner-id runner-b --operator operator-b

# 3. Runner A — fake mode (no key, no cost)
python -m uef_spike run --identity id-a.json --provider fake --behaviour enforced --out a.json \
  --echo-host-a https://echo-a.uef.test/anything --echo-host-b https://echo-b.uef.test/anything

# 4. Runner B — on a SECOND machine / operator / provider
python -m uef_spike run --identity id-b.json --provider fake --behaviour enforced --out b.json \
  --echo-host-a https://echo-a.uef.test/anything --echo-host-b https://echo-b.uef.test/anything

# 5. compare
python -m uef_spike compare a.json b.json        # exit 0 REPRODUCED, 1 NOT_DEMONSTRATED, 2 INCONCLUSIVE
python -m uef_spike show a.json
```

Real E2B: use `--provider e2b` with `E2B_API_KEY` set (a few US cents per run).

## Gate 2 — is independent reproduction demonstrated?

**No. NOT_DEMONSTRATED.** Running both runners on this one machine gives:

```
outcome: NOT_DEMONSTRATED
  - both runners ran on the same machine
  - both statements name the same provider
```

What would be needed: Runner B on a different machine (different `environment_digest`), a different
operator and key, and a different provider. Only two providers exist today (`fake`, `e2b`), so with
the default policy a second *real* provider adapter is required; a policy variant with
`require_distinct_provider: false` can be pinned by both runners if the owner decides that a second
operator + machine on E2B is enough (that is a policy decision, not a code change).

## Limitations

- The statement is SCITT-shaped JSON, not COSE/CBOR; there is no transparency log.
- No trusted-key registry: a fresh key passes signature verification (see above).
- The validity window is 24 hours from the policy; expiry is checked by `compare`.
- Only the fake provider was exercised here; the E2B path uses the same engine call as the CLI.
- Not implemented (later phases): the standalone statement generator, the verifier service, the
  admission API, the adversarial scenario suite.
