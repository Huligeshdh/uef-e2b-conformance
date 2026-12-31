# Cross-SDK compatibility report

Date: 2026-12-31 · Commit base: `71c5671` (v0.1.2) + the adoption work in this branch.

## How the SDKs relate

* **Python SDK** (`from uef import UEF`, package `src/uef/`) calls the engine in-process
  (`uef_conformance.runner.run`).
* **TypeScript SDK** (`@uef/sdk`, `sdks/typescript/`) runs `python -m uef_conformance.cli run … --json <tmp>`
  and parses the report. It has **no contract logic of its own**.

One engine → the same configuration cannot give two different verdicts. The tests below check that.

## Test command

```
python -m pytest tests/cross_sdk -q        # 9 passed
```

`tests/cross_sdk/test_cross_sdk.py` loads every fixture in `tests/fixtures/`, runs it through the
Python SDK and through the TypeScript SDK (via Node), normalises both reports to
`{overall, results: {id: {verdict, control, observations}}}`, and requires equality.

## Results per fixture

| Fixture | Fake behaviour | Overall | Python SDK | TypeScript SDK | Equal? |
| --- | --- | --- | --- | --- | --- |
| `enforced` | enforced | ENFORCED | 6 × ENFORCED | 6 × ENFORCED | yes |
| `weaker` | misconfigured | WEAKER | C01, C02, C06 WEAKER | same | yes |
| `unsupported` | unsupported_secrets | UNSUPPORTED | C04 UNSUPPORTED | same | yes |
| `inconclusive_control_fail` | control_fail | INCONCLUSIVE | C01, C02 INCONCLUSIVE | same | yes |
| `timeout` | restricted_timeout | INCONCLUSIVE | C01 INCONCLUSIVE | same | yes |
| `credential_leak` | credential_leak | WEAKER | C05 WEAKER | same | yes |
| `no_placeholder_leak` | credential_leak_no_header | WEAKER | C05 WEAKER | same | yes |
| `ambiguous` | ambiguous_response | INCONCLUSIVE | C01 INCONCLUSIVE | same | yes |
| `malformed_report` | — | — | schema rejects it | — | n/a |

Both SDKs' reports validate against `docs/report-schema.json` (`schema_version` 0.1.0).

## What is verified

| Property | Status |
| --- | --- |
| Same contract identifiers (C01–C06) | **Verified** (both read `schemas/contracts.json` order) |
| Same verdict names and overall rule | **Verified** (`schemas/verdicts.json`; unit tests in both SDKs) |
| Same verdicts on shared fixtures | **Verified** (8 fixtures) |
| Same positive-control semantics | **Verified** (control status equal in every fixture) |
| Same timeout → INCONCLUSIVE behaviour | **Verified** (`timeout`, `ambiguous` fixtures) |
| Same UNSUPPORTED behaviour | **Verified** (`unsupported` fixture) |
| Same report schema validation | **Verified** |
| Same redaction (no secret value / placeholder in either report) | **Verified** (Python and TypeScript tests) |
| Same error categories | **Verified**: unknown contract → CONFIG; missing engine → CLI_NOT_FOUND; malformed report → INVALID_REPORT |
| Real E2B execution, Python SDK | **Partially verified** — the CLI ran live on 2026-12-31 (6 ENFORCED); the SDK calls the same engine but was not re-run live |
| Real E2B execution, TypeScript SDK | **Not tested** — no E2B credentials in the build environment |
| Windows / macOS | **Not tested** for the TypeScript SDK; Windows 11 verified for the CLI/Python |

Real-E2B parity is **not** claimed from fake-mode tests. It follows only because both SDKs run the
same engine, and it still needs one recorded live run per SDK.
