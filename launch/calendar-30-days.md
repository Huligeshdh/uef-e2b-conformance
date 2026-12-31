# 30-day execution calendar

Goals (not achievements): **5 external users · 10 independent test reports · 3 external
contributors · 5 external CI integrations.**

## Week 1 — Distribution and demonstration

| Day | Action | Output |
| --- | --- | --- |
| 1 | Owner: tag `v0.2.0`, create the release, publish `uef-conformance` to PyPI and `@uef/sdk` to npm | working `pip install` / `npm install` |
| 1 | Owner: set repo description, topics, enable Discussions, add the README badges | discoverable repo |
| 2 | Post the feedback request in the E2B community | first feedback |
| 3 | Verify the install line from a clean machine (venv + npm) and record it | screenshot / transcript |
| 4–6 | Show HN (Tue–Thu morning US time); answer every comment | traffic + issues |
| 7 | Write the week-1 entry in `launch/adoption-metrics.md` | numbers, no guesses |

## Week 2 — Technical community outreach

| Day | Action |
| --- | --- |
| 8–10 | Reddit r/Python post (after reading the rules) |
| 10 | LinkedIn post |
| 11 | Open the five good-first issues (`launch/good-first-issues.md`) |
| 12 | Reply to every issue; label `good first issue`, `question`, `needs-repro` |
| 13 | Publish a short "how the verdicts work" post linking `docs/methodology.md` |
| 14 | Week-2 metrics entry |

## Week 3 — External testing and integrations

| Day | Action |
| --- | --- |
| 15 | Invite 5 developers (people who already use sandboxes) to run one live contract and send the report |
| 16–18 | Hugging Face community post; collect external test reports via the issue template |
| 19 | Add 2–3 example CI workflows that real users sent, with their permission |
| 20 | Triage reproducibility issues; fix what is a measurement bug first |
| 21 | Week-3 metrics entry |

## Week 4 — Results and contributors

| Day | Action |
| --- | --- |
| 22–24 | Publish the honest results post: what was tested, what was found, what was NOT found |
| 25 | Thank contributors in the release notes of v0.2.1 (if there is one) |
| 26 | Review open PRs; merge the Dependabot ones that pass CI |
| 27 | Ask the first external contributors what to work on next (roadmap in `docs/COMMUNITY.md`) |
| 28–30 | Week-4 metrics entry; decide whether to keep going based on the numbers |

## Decision point at day 30

If the numbers are near zero: stop the campaign, keep the repo maintained, and do not repeat the
launch. If there are real users: ask them what contract or provider they need next.
