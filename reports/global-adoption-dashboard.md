# Global adoption dashboard

Updated: 2026-12-31 (first entry, day 0 of the four-week plan).
Every number is from a public API on that date, or is marked **target** / **not available**.

## Verified today

| Metric | Value | Source |
| --- | --- | --- |
| GitHub stars | 0 | GitHub API |
| GitHub forks | 0 | GitHub API |
| Contributors (all) | 1 (owner) | GitHub API |
| External contributors | 0 | GitHub API |
| Open issues | 0 | GitHub API |
| Open pull requests | 5 (Dependabot action bumps) | GitHub API |
| PyPI `uef-conformance` 0.2.0 | published 2026-12-31, install verified in a clean venv | pypi.org |
| npm `uef-sdk` 0.2.0 | published 2026-12-31, install verified in an empty folder | registry.npmjs.org |
| PyPI downloads (last week) | not available — pypistats.org unreachable from the build sandbox | — |
| npm downloads (last week) | not available — downloads API returned "package not found" (propagation) | — |
| External CI integrations | 0 | none known |
| Independent E2B test reports | 0 | none known |
| Issues opened by external developers | 0 | GitHub API |
| Pull requests merged (external) | 0 | GitHub API |
| Community feedback | none yet | — |

## Targets (goals, not achievements)

| Target | Week 4 goal | Today |
| --- | --- | --- |
| Developers who tried UEF | 100 | unknown (no tracking) |
| Independent real-world test reports | 20 | 0 |
| External CI integrations | 10 | 0 |
| External contributors | 5 | 0 |
| Independent technical reproductions | 3 | 0 |

## How to refresh

```bash
python scripts/adoption_report.py               # stars, forks, contributors, downloads
python scripts/adoption_report.py --json out.json
```

Then add a row below. Never type a number you cannot point to a source for.

## Weekly log

| Date | Stars | Forks | Ext. contributors | PyPI 7d | npm 7d | Ext. CI | Reports | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-31 | 0 | 0 | 0 | n/a | n/a | 0 | 0 | packages published; launch not started |

## Honest status

- Published: PyPI `uef-conformance` 0.2.0, npm `uef-sdk` 0.2.0, GitHub release v0.2.0.
- Not done yet: repo description/topics, Discussions, Pages; no post has been made; no external
  user is known.
- Nothing in this file is a claim of adoption.
