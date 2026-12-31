# Distribution readiness — verified 2026-12-31

| Check | Result | Detail |
| --- | --- | --- |
| GitHub release | ⚠️ only `v0.1.2` | published 2026-12-31 04:48 UTC; no `v0.2.0` tag or release |
| PyPI `uef-conformance` | ❌ not published | `https://pypi.org/pypi/uef-conformance/json` → 404 |
| npm `@uef/sdk` | ❌ not published | `https://registry.npmjs.org/@uef%2Fsdk` → 404 |
| Install from source | ✅ works | `pip install -e ".[dev]"`, wheel + sdist build (0.2.0), clean venv install verified |
| Repo description | ❌ empty | set: "Open-source E2B sandbox security-conformance tests with positive controls and JSON reports." |
| Topics | ❌ empty | set: e2b, sandbox, security-testing, conformance, egress, python, typescript, javascript, agent-security, github-actions |
| GitHub Discussions | ❌ off | enable in Settings → Features → Discussions |
| README badges | ✅ added | CI, license, Python, Node |
| Landing page | ✅ prepared | `docs/index.html` (enable GitHub Pages from `/docs`) |
| Tutorials | ✅ added | `docs/tutorials/` (fake mode, real E2B, Python SDK, TypeScript SDK, GitHub Actions) |
| Demo | ✅ added | `launch/demo/demo.sh` + `launch/demo/transcript.md` (real captured output) |
| CI on `main` | ✅ green | 6 jobs: Python 3.11/3.12, TypeScript Node 20/22, cross-SDK, build |

## Order of operations before any public post

1. Owner: `git tag -a v0.2.0 -m "UEF v0.2.0" && git push origin v0.2.0`; create the GitHub release.
2. Owner: publish the Python package (`twine upload dist/*` — built 0.2.0 wheel + sdist) and the
   npm package (`cd sdks/typescript && npm publish --access public`).
3. Owner: set the description, topics, enable Discussions, enable Pages.
4. Then re-run `pip install uef-conformance` and `npm install @uef/sdk` from a clean machine and
   record the result here.
5. Only then post (see `launch/calendar-30-days.md`).

Until step 2 is done, every post must say "install from source" instead of the pip/npm line.
