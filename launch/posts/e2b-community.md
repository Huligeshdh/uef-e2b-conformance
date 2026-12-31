# E2B developer community (Discord / forum / GitHub Discussions)

**Post (short, feedback-oriented):**

> Hi — I wrote a small open-source conformance checker for E2B sandboxes and would value a sanity
> check from people who know the platform better than I do.
>
> It runs six contracts from inside a sandbox and compares each with an unrestricted control:
> deny-all egress, a domain allow-list, DNS under deny-all, secret exposure via env/proc/ps,
> host-bound credential injection (per-host network rule + `Secret.fill`), and `update_network`
> taking effect. Verdicts are ENFORCED / WEAKER / UNSUPPORTED / INCONCLUSIVE; a timeout is never
> counted as enforcement.
>
> All six returned ENFORCED against E2B on 2026-12-31 with e2b 2.68.1.
>
> Repo: https://github.com/Huligeshdh/uef-e2b-conformance
>
> Two questions:
> 1. Does anything in the six contracts misread what E2B documents (e.g. allow-beats-deny,
>    the automatic 8.8.8.8 allowance, SNI-only domain matching on 443)?
> 2. Is there a documented behaviour you would want a contract for?
>
> This is an independent project, not affiliated with E2B.

**Audience:** E2B users and the E2B team.

**Posting guidelines:** post in the community "show and tell" / "community projects" channel if one
exists; otherwise a single message in the general channel. State clearly it is independent and not
an E2B product. Do not DM maintainers.

**Links to include:**

- Repo: https://github.com/Huligeshdh/uef-e2b-conformance
- PyPI: https://pypi.org/project/uef-conformance/ (CLI + Python SDK)
- npm: https://www.npmjs.com/package/uef-sdk (TypeScript SDK)
- Release: https://github.com/Huligeshdh/uef-e2b-conformance/releases/tag/v0.2.0
- Docs: https://github.com/Huligeshdh/uef-e2b-conformance/tree/main/docs/tutorials
