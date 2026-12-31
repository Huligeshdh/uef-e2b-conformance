# External developer usability testing

Status: **simulated**. These scenarios were executed by the maintainer in the build environment
(Windows 11 + Python 3.12.10 + Node 20, and a Linux sandbox with Python 3.12 + Node 20). No
independent external developer has completed them yet. Do not read this file as user research.

| # | Scenario | Expected result | Status | Evidence |
| --- | --- | --- | --- | --- |
| 1 | Clone the repository | README explains what it does in the first screen | Verified (local checkout) | README |
| 2 | Install the CLI | `pip install -e ".[dev]"` → `uef-conformance list` prints six contracts | Verified | `uef-conformance list` |
| 3 | Install the Python SDK | `from uef import UEF` works from the same install | Verified | `tests/unit/test_python_sdk.py` |
| 4 | Install the TypeScript SDK | `npm install && npm run build` → `dist/` with `.d.ts` | Verified | `sdks/typescript/dist` |
| 5 | Fake mode without credentials | `--fake enforced` → ENFORCED, no API key | Verified | pytest, `npm test`, examples |
| 6 | Real E2B run with own key | six contracts ENFORCED | Verified 2026-12-31 via the CLI (not re-run through the SDKs) | README "Live E2B Verification" |
| 7 | Read a JSON report | schema-valid, no secrets | Verified | `uef-conformance validate`, `tests/unit/test_shared_schemas.py` |
| 8 | Run through GitHub Actions | workflow files exist and are valid YAML | Not executed on GitHub | `.github/workflows/`, `examples/github-actions/` |
| 9 | Unsupported contract | `UNSUPPORTED`, no claim | Verified | fixture `unsupported` |
| 10 | Timeout | `INCONCLUSIVE` | Verified | fixture `timeout` |
| 11 | Submit a bug report | templates exist | Verified (files) | `.github/ISSUE_TEMPLATE/` |
| 12 | Contribute a new contract | steps in CONTRIBUTING | Verified (documented) | CONTRIBUTING.md |
| 13 | Python SDK inside an application | async `run`, typed results | Verified | examples, tests |
| 14 | TypeScript SDK inside a Node app | typed report, same verdicts | Verified (fake mode) | `sdks/typescript/test/` |

## Not verified

- A genuinely external user (someone who has never seen the repository) following the README.
- The GitHub Actions workflows running on GitHub.
- Real E2B execution through the TypeScript SDK (no credentials in the build environment).
- macOS.
