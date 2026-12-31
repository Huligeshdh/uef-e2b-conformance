# AI-security and infrastructure communities

**Where (examples):** OWASP GenAI / MLSecOps / AI-security Slack and Discord groups, AI
infrastructure forums, DevSecOps communities, relevant GitHub "awesome" lists (via a normal PR,
not a post).

**Short post:**

> A conformance-checker pattern for agent sandboxes, as a small open-source tool: UEF runs six
> contracts from inside an E2B sandbox and compares each with an unrestricted control sandbox.
> Verdicts are ENFORCED / WEAKER / UNSUPPORTED / INCONCLUSIVE, with JSON evidence and a shared
> report schema.
>
> The interesting part for this audience is the methodology, not the vendor: a positive control
> in the same run, definitive-denial classes only (refused, unreachable, HTTP 403, TLS handshake
> reset — never a timeout), and a rule that an unsupported capability is reported as UNSUPPORTED
> rather than a failure.
>
> Docs: https://github.com/Huligeshdh/uef-e2b-conformance/blob/main/docs/methodology.md
> Repo: https://github.com/Huligeshdh/uef-e2b-conformance
>
> Scope: E2B only; not a security guarantee and not a kernel/hypervisor test.

**Posting guidelines:**
- Read and follow each community's rules; many ban promotion outright — ask a moderator first and
  offer the methodology doc, not the product.
- Do not post the same text in more than one community per week.
- Never claim endorsement, partnership or adoption numbers you cannot show.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
