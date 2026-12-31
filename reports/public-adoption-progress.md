# Public adoption — progress tracker

Updated: 2026-12-31. Base: `71c5671` (v0.1.2).

| Phase | Status | Notes |
| --- | --- | --- |
| 1 — Repository audit and baseline | **VERIFIED** | `reports/initial-audit.md`; baseline `47 passed, 9 skipped` |
| 2 — Developer onboarding (README) | **VERIFIED** | README rewritten: problem, contracts, verdicts, 3 install paths, quickstarts, example output, troubleshooting |
| 3 — Shared architecture | **VERIFIED** | `docs/ARCHITECTURE.md`, `docs/CONTRACT_COMPATIBILITY.md`, `schemas/contracts.json`, `schemas/verdicts.json`, `scripts/export_schemas.py` |
| 4 — Python SDK | **VERIFIED** | `src/uef/` (`from uef import UEF`), async + sync, typed results, errors; 12 tests; wheel install verified |
| 5 — TypeScript SDK | **VERIFIED** | `sdks/typescript/` (`@uef/sdk`), 12 tests, `npm pack` + clean install verified |
| 6 — Cross-SDK conformance | **VERIFIED** (fake mode) | 8 fixtures + malformed report; `reports/sdk-compatibility-report.md`; real-E2B parity NOT claimed |
| 7 — CLI, CI/CD | **VERIFIED** (files) | `.github/workflows/ci.yml` (python 3.11/3.12, node 20/22, cross-sdk, build), `live-e2b.yml` (manual), `codeql.yml`; `examples/github-actions/` — not executed on GitHub |
| 8 — Examples | **VERIFIED** | `examples/cli`, `examples/python`, `examples/typescript`, `examples/github-actions`; fake-mode examples executed |
| 9 — Security & maintenance | **VERIFIED** | SECURITY.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, issue/PR templates, dependabot, codeql |
| 10 — External usability testing | **SIMULATED** | `docs/EXTERNAL_TESTING.md`; no independent external developer yet |
| 11 — Community & adoption | **VERIFIED** (docs) | `docs/COMMUNITY.md`: discussions guidance, good first issues, roadmap, launch draft |
| 12 — Release preparation | **VERIFIED** (not published) | `reports/release-readiness.md`; no push / PyPI / npm publish done |

## Status by interface

| Interface | Status | Evidence |
| --- | --- | --- |
| CLI | VERIFIED | 71 pytest tests; `uef-conformance validate examples/report.example.json` |
| Python SDK | VERIFIED | `tests/unit/test_python_sdk.py`; clean venv wheel install |
| TypeScript SDK | VERIFIED (fake mode) | `sdks/typescript/test` 12 passed; clean npm install |
| Cross-SDK compatibility | VERIFIED (fake mode) | `tests/cross_sdk` 9 passed |
| Documentation | VERIFIED | README, docs/*, schemas/* |
| Release readiness | PREPARED, NOT PUBLISHED | `reports/release-readiness.md` |

## Commands executed (selected)

```
python3 -m pytest -q                      -> 71 passed, 9 skipped
(cd sdks/typescript && npm run build)      -> dist/ (js + d.ts)
(cd sdks/typescript && npm test)           -> 12 passed
python3 -m build --no-isolation            -> uef_conformance-0.1.2-py3-none-any.whl, .tar.gz
npm pack                                   -> uef-sdk-0.1.2.tgz
venv install of the wheel                  -> CLI + `from uef import UEF` work
npm install <tarball> in a temp project    -> `new UEF({fake:"enforced"}).run()` -> ENFORCED
python3 scripts/export_schemas.py          -> schemas in sync
```

## Owner approval required

* Push the branch to GitHub (no push was made).
* Publish to PyPI (`uef-conformance`) and npm (`@uef/sdk`).
* Create the release notes / tag for the next version.
* Delete the two Cloudflare echo Workers (`uef-echo-a`, `uef-echo-b`).
* Run one live E2B check through each SDK to record real-E2B parity.
