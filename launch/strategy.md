# Global launch strategy

## Where the project stands (verified 2026-12-31)

| Check | Result |
| --- | --- |
| GitHub release | only `v0.1.2` (published 2026-12-31); no `v0.2.0` tag or release yet |
| PyPI `uef-conformance` | **not published** (404) |
| npm `@uef/sdk` | **not published** (404) |
| Repo description / homepage / topics | empty |
| GitHub Discussions | off |
| Stars / forks | 0 / 0 |
| Open pull requests | 5 (Dependabot action bumps) |
| CI on `main` | green (Python 3.11/3.12, Node 20/22, cross-SDK, build) |

**Rule for everything below:** the public launch starts only after `v0.2.0` is tagged and both
packages are published, because every post says `pip install uef-conformance` / `npm install @uef/sdk`.

## Positioning (one sentence)

> UEF checks whether an E2B sandbox really enforces the egress, DNS and credential policy you
> configured — with a positive control, four honest verdicts and a JSON report.

## Who it is for

1. Developers running AI agents in E2B sandboxes (primary).
2. Security engineers reviewing agent infrastructure (secondary).
3. People building their own sandbox tooling who want the methodology
   (`docs/methodology.md`) (tertiary).

## Channels, in order

| Order | Channel | What to post | When |
| --- | --- | --- | --- |
| 1 | GitHub Release v0.2.0 + repo metadata | release notes, description, topics | day 1 |
| 2 | E2B community | feedback request (`posts/e2b-community.md`) | day 2 |
| 3 | Show HN | `posts/hacker-news.md` | day 4–6, Tue–Thu morning US time |
| 4 | Reddit r/Python | `posts/reddit.md` | day 8–10 |
| 5 | LinkedIn | `posts/linkedin.md` | day 10 |
| 6 | Hugging Face community post | `posts/huggingface.md` | day 14 |
| 7 | AI-security communities | `posts/ai-security-communities.md` | day 17, ask mods first |

Never post the same text to two communities on the same day. Never ask for upvotes or stars.

## Message discipline

Say: what it tests, the four verdicts, the fake-mode one-liner, the live result (six ENFORCED on
2026-12-31, e2b 2.68.1), and what it does **not** prove.

Never say: "secure", "proves", "unbreakable", "official", "endorsed", "partner", "users",
"stars", "downloads" unless the number is in `launch/adoption-metrics.md` from a real query.

## What success looks like in 30 days

Goals, not claims: 5 external users, 10 independent test reports, 3 external contributors,
5 external CI integrations. Record what actually happens in `launch/adoption-metrics.md`.
