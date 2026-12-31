# Reddit — r/Python (main post)

**Title:** UEF: a small CLI + SDK that checks whether an E2B sandbox really enforces the network and secret policy you configured

**Body:**

```markdown
I built a small open-source tool that answers one question: I told E2B "no egress except
api.example.com" and "this secret is only for api.example.com" — did that actually take effect?

UEF runs six contracts from inside a sandbox and compares each with an unrestricted control
sandbox in the same run:

- C01 deny-all egress
- C02 domain allow-list
- C03 DNS under deny-all
- C04 secret exposure (env, /proc/*/environ, ps, sandbox logs)
- C05 host-bound credential injection
- C06 runtime policy update

Each returns ENFORCED, WEAKER, UNSUPPORTED or INCONCLUSIVE, with a JSON report. A timeout is never
treated as enforcement. Fake mode needs no API key:

    pip install uef-conformance
    uef-conformance run --fake enforced

Python SDK: `from uef import UEF` — TypeScript SDK: `uef-sdk`.

Limits, honestly: E2B only, six contracts, it does not test the hypervisor/kernel boundary and it
does not prove a sandbox is secure.

Repo: https://github.com/Huligeshdh/uef-e2b-conformance

I would value a check: run it against your own E2B setup and tell me if a verdict looks wrong.
```

**Audience:** Python developers building agent tooling.

**Posting guidelines:**
- Read the subreddit rules first: r/Python allows self-posts with a project but requires the
  author to answer questions; no link-only posts.
- Post **once**. Do not cross-post the same text to several subs on the same day.
- Possible secondary subreddits, each with its own rules: r/netsec (strict self-promotion rules —
  ask the mods first), r/devops, r/AI_Agents. Do not post to more than one per day.
- Include the limitations paragraph; omit it and it reads as marketing.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
