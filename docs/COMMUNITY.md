# Community, roadmap and launch notes

## Where to talk

- **GitHub Discussions** — use it for "how do I…", results, and ideas. Enable Discussions in
  Settings if it is not on yet.
- **Issues** — bugs and feature requests (templates are in `.github/ISSUE_TEMPLATE/`).
- **Security** — private advisory, see `SECURITY.md`.

## Good first issues (real, small, open work)

1. Add a `--quiet` flag to the CLI that prints only the summary line.
2. Add a `uef-conformance run --json -` mode that writes the report to stdout.
3. Add a `docs/TROUBLESHOOTING.md` entry for every error string the CLI can print.
4. Add a fixture for `rate_limited` and `server_error` to `tests/fixtures/` and make both SDKs agree.
5. Add a Python example that prints a per-contract table from `report.results`.
6. Add a `make`-style `scripts/check.sh` that runs pytest + npm test + schema validation.
7. Translate the README "Quickstart" section into another language.
8. Add a TypeScript example that writes the report to a file.
9. Add a test that the TypeScript SDK's `types.d.ts` exports match `schemas/verdicts.json`.
10. Add a "what changed" note for `schema_version` when a field is added.

## Roadmap (honest)

| Now (v0.1.2) | Next | Later |
| --- | --- | --- |
| Six contracts, E2B only, fake provider, CLI + Python SDK + TypeScript SDK | live run through the TypeScript SDK recorded; `--json -`; more docs | a second provider adapter (only when someone asks), drift detection (only after real users) |

Not planned: a dashboard, a hosted service, a policy language, a universal sandbox platform.

## Launch announcement draft

> **UEF — E2B security conformance (v0.1.2)**
>
> I built a small open-source tool that checks whether an E2B sandbox really enforces the rules
> you set for it: no egress, an allow-list, DNS blocked, secrets kept out of the sandbox, a
> credential sent to one host only, and a runtime policy update.
>
> It runs six contracts (C01–C06) from inside a sandbox, compares the result with an unrestricted
> control sandbox, and writes a JSON report with one of four verdicts: ENFORCED, WEAKER,
> UNSUPPORTED or INCONCLUSIVE. A timeout is never counted as enforcement.
>
> All six contracts returned ENFORCED against real E2B sandboxes on 2026-12-31 (e2b SDK 2.68.1).
>
> Try it without an API key:
>
> ```
> pip install uef-conformance
> uef-conformance run --fake enforced
> ```
>
> Python: `from uef import UEF`. TypeScript: `npm install @uef/sdk`.
>
> What it does not prove: that a sandbox is secure, that no bypass exists, or anything about the
> hypervisor/kernel boundary. It tests E2B only.
>
> Repo: https://github.com/Huligeshdh/uef-e2b-conformance
>
> If you find a case where a contract disagrees with what E2B documents, open an issue with the
> report and the exact command.
