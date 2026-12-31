# Hugging Face community post

**Title:** UEF — check whether an E2B sandbox really enforces its network and secret policy

**Body:**

```markdown
A small open-source tool for people running agents in E2B sandboxes.

UEF runs six conformance contracts from inside a sandbox, compares each with an unrestricted
control sandbox in the same run, and writes a JSON report with a four-state verdict:

- ENFORCED — the control passed and the evidence supports the claim
- WEAKER — the sandbox did what the policy should prohibit
- UNSUPPORTED — the provider does not expose the capability
- INCONCLUSIVE — failed control, timeout, 429/5xx, ambiguous error

Contracts: C01 deny-all egress, C02 domain allow-list, C03 DNS under deny-all, C04 secret
exposure, C05 host-bound credential injection, C06 runtime policy update.

Try it without a key:

    pip install uef-conformance
    uef-conformance run --fake enforced

Python SDK: `from uef import UEF`. TypeScript SDK: `uef-sdk`.

Repo: https://github.com/Huligeshdh/uef-e2b-conformance

Scope: E2B only; it does not prove a sandbox is secure and does not test the hypervisor or kernel
boundary. All six contracts returned ENFORCED on 2026-12-31 (e2b SDK 2.68.1).
```

**Audience:** people building or evaluating agents and agent infrastructure.

**Posting guidelines:** use the "Community" / "Posts" section of your HF profile or a relevant
community discussion; one post. No claims of endorsement. Link the repo.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
