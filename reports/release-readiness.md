# Release readiness — v0.2.0 (prepared, not published)

Date: 2026-12-31 · Base commit: `71c5671` (v0.1.2). Nothing was pushed, tagged or published.

## 1. Changes made

| Area | Files |
| --- | --- |
| Shared definitions | `schemas/contracts.json`, `schemas/verdicts.json`, `scripts/export_schemas.py` |
| Python SDK | `src/uef/` (`client.py`, `report.py`, `errors.py`, `__init__.py`) |
| Python SDK tests | `tests/unit/test_python_sdk.py`, `tests/unit/test_shared_schemas.py` |
| TypeScript SDK | `sdks/typescript/` (package.json, tsconfig, `src/*.ts`, `test/sdk.test.mjs`, `scripts/run-fixture.mjs`, README) |
| Cross-SDK conformance | `tests/fixtures/*.json`, `tests/cross_sdk/test_cross_sdk.py` |
| CI / security automation | `.github/workflows/ci.yml` (rewritten), `live-e2b.yml`, `codeql.yml`, `.github/dependabot.yml` |
| Community files | `.github/ISSUE_TEMPLATE/*`, `.github/pull_request_template.md`, `CODE_OF_CONDUCT.md` |
| Docs | `README.md` (rewritten), `docs/ARCHITECTURE.md`, `docs/CONTRACT_COMPATIBILITY.md`, `docs/EXTERNAL_TESTING.md`, `docs/COMMUNITY.md`, `CONTRIBUTING.md`, `SECURITY.md` |
| Examples | `examples/cli/`, `examples/python/quickstart/`, `examples/typescript/quickstart/`, `examples/github-actions/` |
| Reports | `reports/initial-audit.md`, `reports/sdk-compatibility-report.md`, `reports/public-adoption-progress.md`, this file |
| Version | `0.1.2` → `0.2.0` in `pyproject.toml`, `uef_conformance.__version__`, `TOOL_VERSION`, `uef.__version__`, `sdks/typescript/package.json` |

No existing contract logic, verdict rule, probe or report field was changed.

## 2. Test results

| Suite | Command | Result |
| --- | --- | --- |
| Python (unit + acceptance + cross-SDK, fake provider) | `python -m pytest` | **71 passed, 9 skipped** (1.2 s) |
| TypeScript SDK | `cd sdks/typescript && npm test` | **12 passed, 0 failed** |
| Cross-SDK fixtures | `python -m pytest tests/cross_sdk -q` | **9 passed** |
| Shared schema sync | `python scripts/export_schemas.py && git diff --exit-code schemas/` | in sync |
| Example report validation | `uef-conformance validate examples/report.example.json` | valid |

The 9 skipped tests are the live E2B tests (`UEF_LIVE=1` + `E2B_API_KEY`).

## 3. Build results

| Artifact | Result |
| --- | --- |
| `python -m build --no-isolation` | `uef_conformance-0.2.0-py3-none-any.whl` (49 KB), `uef_conformance-0.2.0.tar.gz` |
| Wheel contents | `uef_conformance/*` **and** `uef/*` |
| `npm pack` (sdks/typescript) | `uef-sdk-0.2.0.tgz` with `dist/*.js`, `dist/*.d.ts`, README |
| Clean venv install of the wheel | `uef-conformance list`, `uef-conformance run --fake enforced --contracts C01` → ENFORCED, `from uef import UEF` → ENFORCED |
| Clean npm install of the tarball | `new UEF({fake:"enforced"}).run(...)` → ENFORCED, 2 results |

## 4. Platform coverage

| Platform | Verified |
| --- | --- |
| Linux, Python 3.12.16 | yes (all tests, builds) |
| Windows 11, Python 3.12.10 | CLI and live E2B runs (v0.1.2–0.1.2 era) |
| Linux, Node 20.20.2 | yes (TS tests, build) |
| Windows, Node | **not tested** |
| macOS | **not tested** |
| Python 3.11 | not executed here (declared in `requires-python`, CI matrix includes it) |
| Node 22 | not executed here (CI matrix includes it) |

## 5. SDK compatibility

See `reports/sdk-compatibility-report.md`: 8 shared fixtures + malformed report, Python and
TypeScript agree on every verdict, control status and observation. Real-E2B parity through the
SDKs is **not** claimed (no credentials in the build environment).

## 6. Remaining limitations

- Real E2B runs through the Python SDK and the TypeScript SDK were not re-executed after the SDK
  was added (the CLI live run of 2026-12-31 stands).
- The TypeScript SDK requires the Python engine (`pip install uef-conformance`) and Node ≥ 20.
- GitHub Actions workflows were written but not executed on GitHub.
- C04's logs channel is still reported `not_exercised` when the logs API returns no entries.
- No external developer has completed the onboarding scenarios (`docs/EXTERNAL_TESTING.md`).

## 7. Recommended versions and package names

| Package | Registry | Name | Status | Version |
| --- | --- | --- | --- | --- |
| Python distribution (CLI + SDK) | PyPI | `uef-conformance` | available (404 on 2026-12-31) | 0.2.0 |
| TypeScript SDK | npm | `@uef/sdk` | available (404 on 2026-12-31) | 0.2.0 |

GitHub About description:
`Open-source E2B sandbox security-conformance tests with positive controls and JSON reports.`

Topics: `e2b`, `sandbox`, `security-testing`, `conformance`, `egress`, `python`, `typescript`,
`javascript`, `agent-security`, `github-actions`.

## 8. Commands that need the owner's approval

```powershell
# 1. commit and push the branch (nothing has been pushed)
git add -A
git commit -m "UEF 0.2.0: Python SDK, TypeScript SDK, cross-SDK conformance, docs, CI"
git push -u origin main

# 2. tag and release (do not move v0.1.2)
git tag -a v0.2.0 -m "UEF v0.2.0"
git push origin v0.2.0

# 3. publish (after the release)
python -m build && twine upload dist/*
cd sdks/typescript && npm publish --access public

# 4. delete the echo Workers (only when C05 no longer needs to be re-run)
npx wrangler delete --name uef-echo-a
npx wrangler delete --name uef-echo-b
```

PyPI Trusted Publishing (optional): configure a trusted publisher for this repository in the
PyPI project settings and publish with `pypa/gh-action-pypi-publish`; npm Trusted Publishing works
the same way with `npm publish --provenance`.
