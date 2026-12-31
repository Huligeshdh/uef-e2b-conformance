# Global platform outreach plan

All packages are published (PyPI `uef-conformance` 0.2.0, npm `uef-sdk` 0.2.0) and both installs
were verified on 2026-12-31. Nothing below is posted yet — every post needs the owner's approval.

| # | Platform | Draft | Audience | Rules to respect | When |
| --- | --- | --- | --- | --- | --- |
| 1 | E2B developer community (Discord / forum) | `posts/e2b-community.md` | E2B users, the E2B team | one message in a showcase/community channel; say it is independent | day 1–2 |
| 2 | Hacker News — Show HN | `posts/hacker-news.md` | security + AI-infra engineers | link to something tryable; reply to every comment; no vote asks | Tue–Thu, 18:30–20:30 IST |
| 3 | Reddit — AI engineering (r/AI_Agents, r/LocalLLaMA, r/LLMDevs) | `posts/reddit-ai-engineering.md` | agent builders | one sub per week; self-post, not a link post; read each sub's rules | week 2 |
| 4 | Reddit — programming (r/Python) | `posts/reddit.md` | Python developers | self-post with the text, answer questions | week 2 |
| 5 | LinkedIn | `posts/linkedin.md` | engineers, recruiters of attention (keep it factual) | one post; no tagging strangers | week 2 |
| 6 | Hugging Face community | `posts/huggingface.md` | agent/AI practitioners | one post; no endorsement claims | week 3 |
| 7 | Open-source security communities (OWASP GenAI, MLSecOps) | `posts/ai-security-communities.md` | security engineers | ask a moderator first; many ban promotion — lead with the methodology | week 3 |
| 8 | Discord servers (E2B, agent frameworks) | `posts/discord.md` | agent developers | only #showcase/#projects channels; max two servers per week | week 3 |

## Rules that apply to every platform

- No identical text across platforms: each draft has its own title, length and framing.
- Never ask for stars, upvotes or votes. Never buy engagement.
- Always include: install commands, what UEF tests, what it cannot prove, repo + package links,
  and an invitation to reproduce the result.
- Always say it is an independent project, not affiliated with E2B.
- Never claim users, downloads, stars, endorsements or partnerships that are not in
  `reports/global-adoption-dashboard.md` from a real query.
- If a community's rules are unclear, ask a moderator before posting. If promotion is banned, do
  not post.

## Message skeleton (every post keeps these five parts)

1. The problem: "I set a sandbox policy and could not check whether it works."
2. What UEF does: six contracts, a control sandbox in the same run, four verdicts.
3. The one-liner: `pip install uef-conformance && uef-conformance run --fake enforced`.
4. What it does not prove: not a security guarantee, no hypervisor/kernel test, E2B only.
5. Links + "send me the report if a verdict looks wrong".
