# Adoption metrics — weekly report

Run the script to fill this in from real sources; never type numbers from memory.

```bash
python scripts/adoption_report.py                 # prints a Markdown table
python scripts/adoption_report.py --json out.json # also writes the raw JSON
```

Sources: GitHub API (stars, forks, issues), PyPI (pypistats.org), npm (api.npmjs.org).

## Baseline — 2026-12-31 (before launch)

| Metric | Value | Source |
| --- | --- | --- |
| GitHub stars | 0 | GitHub API |
| GitHub forks | 0 | GitHub API |
| Open issues | 0 | GitHub API |
| Open pull requests | 5 (Dependabot) | GitHub API |
| Unique external contributors | 0 | GitHub API |
| PyPI `uef-conformance` downloads (last week) | not published | pypi.org 404 |
| npm `@uef/sdk` downloads (last week) | not published | registry 404 |
| External CI integrations | 0 | unknown |
| Independent test reports | 0 | unknown |
| Bug reports | 0 | unknown |

## Weekly template

| Week | Stars | Forks | External contributors | PyPI downloads (7d) | npm downloads (7d) | External CI integrations | Independent reports | Bug reports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |  |

Definitions:

- **Unique external contributors** — GitHub accounts other than the owner with a merged commit.
- **External CI integration** — a repository other than the owner's that runs a UEF workflow.
- **Independent test report** — an issue or discussion from someone else with a report attached.
- **Bug report** — an issue labelled `bug`.

Never publish a number you cannot point to a source for.
