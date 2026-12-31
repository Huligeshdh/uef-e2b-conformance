# Target communities and projects (public, no personal contacts)

Only public projects and communities that genuinely involve sandboxed execution, AI agents or
agent security. No personal names, no email addresses, no DMs. Verify each one's rules before
posting or opening an issue.

## Communities (post per `launch/posts/`)

| Community | Why it fits | How to engage |
| --- | --- | --- |
| E2B Discord / GitHub Discussions | the provider UEF tests | showcase message, ask for a methodology check |
| Hacker News (Show HN) | security + AI infra readers | Show HN post |
| r/AI_Agents, r/LocalLLaMA, r/LLMDevs | agent builders | one self-post |
| r/Python | Python SDK | one self-post |
| r/netsec / r/cybersecurity | security testing methodology | read rules first; often no promotion |
| OWASP GenAI, MLSecOps (Slack/Discord) | agent security | ask moderators first |
| Hugging Face community posts | AI practitioners | one post |
| Awesome lists (e.g. awesome-sandbox, awesome-ai-agents, awesome-security-testing) | discoverability | open a normal PR adding the repo — no text post |

## Public projects that run code in sandboxes (candidates for a normal, polite issue or PR)

Look for repositories that already document E2B or similar sandbox providers — they are the most
likely to care about conformance checks. Search GitHub for:

```
"e2b" in:readme language:python stars:>50
"e2b-code-interpreter" OR "e2b sandbox" in:readme
agent sandbox security in:readme
```

Concrete, verifiable starting points (check each is still active before engaging):

| Project type | Examples to search for | What to offer |
| --- | --- | --- |
| Agent frameworks with sandbox tooling | repositories whose README mentions E2B or sandbox execution | a CI workflow (`examples/github-actions/`) |
| Code-interpreter / data-analysis agents | projects running generated Python | C01/C02 egress check in their CI |
| Agent security / red-team tooling | prompt-injection / agent-safety repos | the methodology doc (`docs/methodology.md`) |
| Python packaging and DevSecOps lists | "awesome" lists for sandboxing and security testing | a one-line entry via PR |

## How to engage (in order of politeness)

1. **Nothing** — just publish and let search find it.
2. **A PR** adding the repo to an awesome list (normal contribution, no text).
3. **A Discussion** (not an issue) in a repo that invites project feedback.
4. **An issue** only if the repo asks for tooling suggestions in its templates.

Never open an issue just to advertise. Never contact people directly.

## Reality check

This list is a plan, not a claim of interest: no external project has been contacted yet, and no
external user is known.
