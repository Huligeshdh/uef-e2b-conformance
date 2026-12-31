# GitHub launch readiness — verified 2026-12-31

Checked against the public GitHub API, PyPI and the npm registry (no authenticated calls).
"Verified" means an API/registry response was seen; anything else is marked **manual**.

| Item | Status | Evidence |
| --- | --- | --- |
| Repository public | ✅ verified | `Huligeshdh/uef-e2b-conformance`, default branch `main`, HEAD `6249dbc` |
| v0.2.0 release | ✅ verified | release `v0.2.0` exists (`/releases/tags/v0.2.0` → 200) |
| v0.1.2 release | ⚠️ **gone** | `/releases/tags/v0.1.2` → 404 — the release was renamed/replaced by v0.2.0 (the `v0.1.2` **tag** still exists) |
| Tags | ✅ verified | `v0.1.2`, `v0.2.0` |
| PyPI `uef-conformance` 0.2.0 | ✅ verified | installed in a clean venv; `uef-conformance run --fake enforced` → 5 ENFORCED, C05 INCONCLUSIVE (no echo hosts) |
| npm `uef-sdk` 0.2.0 | ✅ verified | `npm install uef-sdk` in an empty folder; `new UEF({fake:"enforced"}).run()` → ENFORCED |
| CI on HEAD | ✅ verified | runs on `6249dbc`: `ci` success, `codeql` success |
| README badges | ✅ verified | CI, license, Python, Node badges present on `main` |
| README install lines | ✅ verified | `pip install uef-conformance`, `npm install uef-sdk` |
| **About description** | ❌ **missing** | `description: null` — set: `Open-source E2B sandbox security-conformance tests with positive controls and JSON reports.` |
| **Topics** | ❌ **empty** | `topics: []` — set: `e2b`, `sandbox`, `security-testing`, `conformance`, `egress`, `python`, `typescript`, `javascript`, `agent-security`, `github-actions` |
| **GitHub Discussions** | ❌ **off** | `has_discussions: false` — Settings → Features → Discussions |
| **GitHub Pages** | ❌ **off** | `has_pages: false` — Settings → Pages → `main` / `/docs` (landing page `docs/index.html`) |
| Branch protection | ⚠️ **manual** | ruleset `protect-main` created by the owner on 2026-12-31; not readable without auth |
| Stars / forks | 0 / 0 | GitHub API |
| Contributors | 1 (owner only) | GitHub API |
| Open PRs | 5 Dependabot action bumps | GitHub API |
| PyPI downloads | n/a | pypistats.org not reachable from the build sandbox |
| npm downloads | n/a | npm downloads API returned "package uef-sdk not found" (not propagated yet) |

## Manual actions to finish the GitHub launch (owner, ~5 minutes)

1. **About** (gear icon on the repo page): paste the description above, add the topics.
2. **Settings → Features → Discussions** → enable.
3. **Settings → Pages** → Source: deploy from a branch → `main` → folder `/docs` → Save.
4. Optional: re-create the `v0.1.2` release notes if you want the old release visible again
   (tag exists; release does not).
5. Optional: close the two major Dependabot PRs that still fail (`typescript 7.x`, `@types/node 26`)
   after commenting `@dependabot rebase`.
