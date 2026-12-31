# LinkedIn

**Post:**

> I published a small open-source tool called UEF (Universal Execution Fabric).
>
> The problem: when you give an AI agent a sandbox you set rules — "no internet except this host",
> "this key is only for that API". You cannot see inside the box, so how do you know the rule
> works?
>
> UEF runs six contracts from inside an E2B sandbox, compares each with an unrestricted control
> sandbox, and returns one of four verdicts: ENFORCED, WEAKER, UNSUPPORTED or INCONCLUSIVE. A
> timeout is never counted as enforcement.
>
> It comes as a CLI, a Python SDK (`from uef import UEF`) and a TypeScript SDK (`uef-sdk`) over
> one contract engine, with JSON reports and GitHub Actions examples.
>
> All six contracts returned ENFORCED against real E2B sandboxes on 2026-12-31.
>
> What it is not: it does not prove a sandbox is secure, it does not test the hypervisor or kernel
> boundary, and it supports E2B only today.
>
> Code: https://github.com/Huligeshdh/uef-e2b-conformance
>
> If you run agents in sandboxes, I would value a test report.

**Audience:** engineers, AI/ML practitioners, security folks.

**Posting guidelines:** one post, no tagging people you don't know, no engagement-bait. Add the
repo link in the first comment if you prefer to keep the post text clean.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
