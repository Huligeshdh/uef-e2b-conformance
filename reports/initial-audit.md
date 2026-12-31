# UEF — Phase 1 repository audit (baseline)

Date: 2026-12-31 · Repository: `uef-e2b-conformance` · Working tree commit: `19efbcf` (release `v0.1.2`).

## 1. Snapshot

| Item | Value |
| --- | --- |
| Tracked files | 43 |
| Python lines (src + tests) | 3223 |
| Package | `uef-conformance` 0.1.2, `requires-python >= 3.11` |
| Console script | `uef-conformance = uef_conformance.cli:main` |
| Runtime dependencies | `e2b>=2.68.0`, `httpx>=0.27` |
| Dev dependencies | `pytest>=8`, `jsonschema>=4` |
| CI | `.github/workflows/ci.yml` (Python 3.12, `pip install -e ".[dev]"`, `python -m pytest -q`) |

## 2. Baseline test results (executed)

```
$ python3 -m pytest -q
47 passed, 9 skipped
```

* 47 passing = 40 unit + 11 acceptance (fake provider) + ... (by file: unit `test_contract_verdicts.py` 23, `test_probes.py` 5, `test_redaction.py` 4, `test_report.py` 4; acceptance `test_acceptance_fake.py` 11).
* 9 skipped = live tests that require `UEF_LIVE=1` and `E2B_API_KEY`
  (`tests/acceptance/test_acceptance_live.py` 4, `tests/integration/test_live_e2b.py` 5).
* `uef-conformance validate examples/report.example.json` → `report is valid`.

Live results (2026-12-31, e2b SDK 2.68.1, recorded in README): C01–C06 all ENFORCED.

## 3. What already works

* Six contracts C01–C06 with contract-specific verdict rules and positive controls
  (`src/uef_conformance/contracts/`).
* Four-state verdict model: ENFORCED / WEAKER / UNSUPPORTED / INCONCLUSIVE (`verdicts.py`, `models.py`).
* Two providers behind one interface: `provider/e2b.py` (real) and `provider/fake.py` (in-memory,
  deterministic behaviours: enforced, misconfigured, control_fail, restricted_timeout,
  rate_limited, server_error, secret_leak, credential_leak, credential_leak_no_header,
  ambiguous_response, unsupported_secrets).
* Probe scripts (tcp, http, https_pinned, dns, env_scan) with classification and no third-party deps.
* Redaction (`redaction.py`) and report serialisation/validation (`report.py`, `docs/report-schema.json`).
* CLI: `doctor`, `list`, `run`, `validate` (`cli.py`).
* Sandbox cleanup guard and signal handling (`cleanup.py`), plus `finally` blocks in every contract.
* Docs: README, `docs/methodology.md`, `docs/verdicts.md`, `docs/contracts.md`, `docs/report-schema.json`.
* `echo-endpoints/` Cloudflare Worker for C05.
* 47 offline tests; live tests are opt-in.

## 4. What is incomplete or missing for an external user

| Gap | Impact |
| --- | --- |
| No importable Python SDK (`from uef import UEF`) | Python users must shell out to the CLI |
| No JavaScript/TypeScript SDK | Node users cannot use UEF without cloning |
| No machine-readable contract catalogue (ids, titles, claims, capabilities) outside Python | Other languages cannot enumerate contracts |
| README has no SDK sections, no troubleshooting, no example terminal output, no Node support statement | Onboarding stops at the CLI |
| No issue/PR templates, CODE_OF_CONDUCT, dependabot, security scanning workflow | Contribution friction |
| CI runs only the Python suite; no build/install check, no TS tests, no schema validation step | Release risk |
| No `examples/` beyond the report example (no CLI/Python/TS/GitHub Actions examples) | Users guess usage |
| No cross-SDK compatibility tests or fixtures | Parity is unverified |
| No architecture / compatibility docs | Unclear what is shared and what is a wrapper |
| No external-user testing record, roadmap, launch notes | Adoption work is missing |

## 5. Duplication found

* The CLI is the only consumer of `runner.run`; the proposed Python SDK must wrap it, not reimplement.
* `docs/report-schema.json` duplicates field knowledge already in `models.py` — acceptable: the
  schema is the language-neutral contract and the Python models must keep matching it (a test
  validates example reports against the schema).
* No duplicated contract logic between modules today.

## 6. Security / reliability observations

* Secrets: the API key is read from `E2B_API_KEY` only; the redactor registers every generated
  canary secret and placeholder; the report contains booleans and classifications only. Verified
  by `test_6_secrets_never_appear_in_report_or_logs` and `test_c05_secret_and_placeholder_never_reach_the_report`.
* `run_probe` output is parsed from the last `UEF_PROBE_RESULT ` line; malformed output yields
  classification `other` → INCONCLUSIVE (never ENFORCED).
* Timeouts are mapped to INCONCLUSIVE in every contract.
* `_map_exception` maps SDK errors to stable kinds (rate_limited, server_error, timeout, auth,
  not_found, unknown) → INCONCLUSIVE.
* Residual: the Python SDK will hold the API key in memory as an option; it is passed to the
  engine via the environment only in the CLI path — documented, never logged.

## 7. Can the architecture support two SDKs without duplicating contract implementations?

Yes. The contract engine (`uef_conformance`) is a self-contained Python package with a stable
CLI surface (`uef-conformance run … --json <path>`) and a versioned JSON report
(`docs/report-schema.json`, `schema_version` 0.1.0).

Decision (recorded in `docs/ARCHITECTURE.md`):

* **Python SDK** (`uef` package, same distribution) imports the engine directly — no subprocess.
* **TypeScript SDK** (`@uef/sdk`) is a typed client that invokes the Python CLI and reads the JSON
  report. It contains **no** contract logic, so semantics cannot drift between SDKs.

## 8. Plan for the remaining phases

Phase 2 README/onboarding · Phase 3 schemas + architecture docs · Phase 4 Python SDK ·
Phase 5 TypeScript SDK · Phase 6 shared fixtures + cross-SDK tests · Phase 7 CI/examples ·
Phase 8 examples · Phase 9 security/community files · Phase 10 external testing record ·
Phase 11 community/roadmap/launch drafts · Phase 12 release readiness.

Progress is tracked in `reports/public-adoption-progress.md`.
