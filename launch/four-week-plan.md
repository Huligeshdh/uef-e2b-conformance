# Four-week execution plan (starting 2026-12-31)

Targets are **goals**, not claims: 100 developers trying UEF · 20 independent real-world test
reports · 10 external CI integrations · 5 external contributors · 3 independent reproductions.
Record what actually happens in `reports/global-adoption-dashboard.md`.

## Week 1 — Finish the GitHub launch, publish the first materials

| Day | Action | Done when |
| --- | --- | --- |
| 1 | Owner: About description + topics; enable Discussions; enable Pages (`main` / `/docs`) | repo page shows them |
| 1 | Owner: post the E2B community message (`launch/posts/e2b-community.md`) | message posted |
| 2 | Open the five good-first issues (`launch/good-first-issues.md`) | 5 issues with the label |
| 3 | Publish the tutorials link in the README + release notes | README links them |
| 4–6 | Show HN (`launch/posts/hacker-news.md`) Tue–Thu, 18:30–20:30 IST | posted, comments answered |
| 7 | First dashboard entry from `scripts/adoption_report.py` | numbers recorded |

## Week 2 — Reach the AI-engineering and Python communities

| Day | Action |
| --- | --- |
| 8–10 | Reddit AI-engineering post (`launch/posts/reddit-ai-engineering.md`), one sub only |
| 10 | LinkedIn post (`launch/posts/linkedin.md`) |
| 11 | Reddit r/Python post (`launch/posts/reddit.md`) |
| 12–13 | Answer every issue and comment; label `needs-repro` where a report is missing |
| 14 | Dashboard entry |

## Week 3 — External testers and CI integrations

| Day | Action |
| --- | --- |
| 15 | Ask the first responders for one real run each (`docs/EXTERNAL_ADOPTION.md`) |
| 16–18 | Hugging Face post; Discord showcase message (`launch/posts/discord.md`) |
| 18 | Offer the CI workflow (`examples/github-actions/`) to projects that already use E2B |
| 19–20 | Triage external reports; fix measurement bugs first |
| 21 | Dashboard entry |

## Week 4 — Publish findings, welcome contributors

| Day | Action |
| --- | --- |
| 22–24 | Publish an honest results post: what was tested, what was found, what was not found |
| 25 | Review open PRs; merge the good ones; thank contributors |
| 26 | Ask the first contributors what to do next (`docs/COMMUNITY.md` roadmap) |
| 27–28 | Decide the next step from the numbers: continue, pause, or stop the campaign |
| 30 | Final dashboard entry and an honest note on the targets |

## Decision rule

If after 30 days fewer than 5 developers have tried UEF: stop the campaign, keep the project
maintained, and do not repeat the launch.
