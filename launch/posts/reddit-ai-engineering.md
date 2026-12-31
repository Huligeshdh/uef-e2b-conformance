# Reddit — AI engineering communities (r/AI_Agents, r/LocalLLaMA, r/LLMDevs)

**Title:** I built a tiny checker for "does my agent's sandbox actually block the network?" (E2B)

**Body:**

```markdown
When you run an agent in a sandbox you set rules like "no internet except api.example.com" or
"this secret is only for api.example.com". There is no easy way to check that the rule does
what you think.

I wrote UEF: it runs six contracts from inside an E2B sandbox and compares each with an
unrestricted control sandbox in the same run.

- C01 deny-all egress · C02 domain allow-list · C03 DNS under deny-all
- C04 secret exposure (env, /proc/*/environ, ps, logs)
- C05 host-bound credential injection · C06 runtime policy update

Verdicts: ENFORCED / WEAKER / UNSUPPORTED / INCONCLUSIVE. A timeout is never counted as
enforcement, and a failed control is INCONCLUSIVE, not a pass.

Try it with no API key:

    pip install uef-conformance
    uef-conformance run --fake enforced

Python: `from uef import UEF`. JavaScript: `npm install uef-sdk`.
All six returned ENFORCED on real E2B sandboxes on 2026-12-31 (e2b 2.68.1).

It does not prove a sandbox is secure, and it does not test the hypervisor or kernel boundary.
E2B only, six contracts.

Repo: https://github.com/Huligeshdh/uef-e2b-conformance
If a verdict looks wrong for your setup, open an issue with the report — that is exactly the
feedback I want.
```

**Audience:** people building agents, agent frameworks and sandbox infrastructure.

**Posting guidelines:**
- Pick **one** AI-engineering subreddit per week; read its self-promotion rules first (many require
  a "project" flair or a minimum account age/karma).
- No link-only posts; the text above is a self-post with the repo link inside.
- Do not post the same text in several subs on the same day.
- Answer every reply for the first 24 hours.
