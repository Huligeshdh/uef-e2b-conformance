# Hacker News — Show HN

**Title:** Show HN: UEF – does your E2B sandbox really enforce its network policy? (75 chars)

**URL:** https://github.com/Huligeshdh/uef-e2b-conformance

**Text (first comment, post it right after submitting):**

> I kept setting "no internet except api.example.com" and "this secret is only for api.example.com"
> on E2B sandboxes and realised I had no way to check whether the rule actually did anything.
>
> UEF is a small tool that tries the forbidden thing on purpose — from inside a sandbox — and
> compares it with an unrestricted control sandbox in the same run. Six contracts:
> deny-all egress, a domain allow-list, DNS under deny-all, secret exposure through env//proc/ps,
> host-bound credential injection, and a runtime policy update. Each one ends in ENFORCED, WEAKER,
> UNSUPPORTED or INCONCLUSIVE. A timeout is never counted as enforcement.
>
> It is a CLI, a Python SDK and a TypeScript SDK over one contract engine (the TS SDK shells out
> to the Python engine so the verdicts cannot drift). Fake mode runs without an API key:
> `pip install uef-conformance && uef-conformance run --fake enforced`.
>
> All six contracts returned ENFORCED on real E2B sandboxes on 2026-12-31 (e2b SDK 2.68.1).
>
> It does not prove a sandbox is secure, and it does not test the hypervisor or kernel boundary.
> E2B only. Repo: https://github.com/Huligeshdh/uef-e2b-conformance
>
> Feedback welcome — especially a case where a contract disagrees with what E2B documents.

**Audience:** security engineers, AI infrastructure developers, agent builders.

**Posting guidelines:**
- Post Tue–Thu, 8–10 am US Eastern (18:30–20:30 IST).
- Show HN posts must link to something you can try; the repo is public and fake mode needs no key.
- Reply to every comment in the first 3 hours; be factual, no marketing language.
- Do not ask for upvotes anywhere.
- Published on 2026-12-31: `pip install uef-conformance` and `npm install uef-sdk` both work — the install line in the text is verified.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
