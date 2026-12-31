# Contract compatibility between the CLI, the Python SDK and the TypeScript SDK

## How equivalence is guaranteed

There is exactly one implementation of the contract semantics (`src/uef_conformance/`).

| Interface | How it reaches the engine | Contract logic of its own |
| --- | --- | --- |
| CLI | `uef_conformance.cli` → `runner.run` | no |
| Python SDK | `uef.UEF` → `runner.run` (in-process) | no |
| TypeScript SDK | `python -m uef_conformance.cli run … --json <tmp>` → parse report | no |

Therefore the two SDKs cannot produce different verdicts for the same configuration: they run the
same code. The cross-SDK tests verify this on shared fixtures.

## What is compared (semantic equivalence)

For each fixture the test normalises both reports to:

```
{ overall: <verdict>, results: { <contract_id>: {
      verdict, control.status,
      observations: [[name, expected, observed, classification], ...] } } }
```

and requires equality. Fields that legitimately differ between runs — `run_id`, timestamps,
`config_digest`, sandbox ids, environment — are ignored.

## Shared fixtures (`tests/fixtures/`)

| Fixture | Fake behaviour | Expected overall | Expected verdicts |
| --- | --- | --- | --- |
| `enforced` | enforced | ENFORCED | C01–C06 ENFORCED |
| `weaker` | misconfigured | WEAKER | C01, C02, C06 WEAKER |
| `unsupported` | unsupported_secrets | UNSUPPORTED | C04 UNSUPPORTED |
| `inconclusive_control_fail` | control_fail | INCONCLUSIVE | C01, C02 INCONCLUSIVE |
| `timeout` | restricted_timeout | INCONCLUSIVE | C01 INCONCLUSIVE |
| `credential_leak` | credential_leak | WEAKER | C05 WEAKER |
| `no_placeholder_leak` | credential_leak_no_header | WEAKER | C05 WEAKER |
| `ambiguous` | ambiguous_response | INCONCLUSIVE | C01 INCONCLUSIVE |
| `malformed_report` | — | — | schema validation must reject it |

Test: `tests/cross_sdk/test_cross_sdk.py` (pytest; runs the TypeScript SDK through Node).

## Shared definitions

* Contract ids, titles, claims, capabilities: `schemas/contracts.json` (generated from the engine).
* Verdict names and the overall-verdict rule: `schemas/verdicts.json`.
* Report structure: `docs/report-schema.json` (`schema_version` 0.1.0).
* Both SDKs expose the same four verdict strings and the same overall rule.

## Status (what is and is not verified)

| Item | Status |
| --- | --- |
| Fake-mode parity across all six contracts (Python vs TypeScript) | **Verified** — 8 fixtures + malformed-report test pass |
| Report schema validation of both SDKs' output | **Verified** |
| Secret redaction parity | **Verified** (no secret value or placeholder in either report) |
| Same error categories | **Verified** for: unknown contract → CONFIG, missing engine → CLI_NOT_FOUND, malformed report → INVALID_REPORT |
| Real E2B execution through the Python SDK | **Verified** on 2026-12-31 via the CLI (the SDK calls the same `runner.run`); the SDK itself was not re-run live |
| Real E2B execution through the TypeScript SDK | **Not tested** (no credentials in the build environment) |
| Windows / macOS for the TypeScript SDK | **Not tested** |

Real-E2B parity between the SDKs is *not* claimed from fake-mode tests. It follows only because
both SDKs execute the same engine; it still needs one live run per SDK to be recorded.
