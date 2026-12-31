# UEF — E2B security conformance

[![ci](https://github.com/Huligeshdh/uef-e2b-conformance/actions/workflows/ci.yml/badge.svg)](https://github.com/Huligeshdh/uef-e2b-conformance/actions/workflows/ci.yml)
[![license: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![node](https://img.shields.io/badge/node-%E2%89%A520-3c873a.svg)](sdks/typescript/package.json)

**A small CLI and two SDKs that test whether an E2B sandbox actually enforces the egress, DNS and
credential policy that was configured for it.**

UEF (Universal Execution Fabric) is an independent, open-source security-conformance tool. It is
not a sandbox platform, not an agent runtime and not a competitor to E2B or to any other sandbox
provider. It runs six contracts against E2B, with a positive control for each, and writes a
machine-readable report with a four-state verdict.

> Status: **v0.2.0 — CLI, Python SDK and TypeScript SDK**. All six contracts returned `ENFORCED` against real E2B
> sandboxes on 2026-12-31 (see [Live E2B Verification](#live-e2b-verification)). The unit and
> acceptance suites run offline against an in-memory fake provider; live runs require
> `E2B_API_KEY`.

## The problem

You give an AI agent a sandbox and set rules: "no internet except this one host", "the agent must
never see my API key", "this secret is only for api.example.com". But you cannot see inside the
box. Did the rule really take effect, or did the request simply fail for another reason?

UEF tries the forbidden action on purpose — from inside a sandbox, against a real provider — and
compares it with an unrestricted **control** sandbox in the same run. Only a definitive denial
plus a passing control is reported as `ENFORCED`.

## What UEF tests — the six contracts

| ID | Contract | Claim it tests |
| --- | --- | --- |
| C01 | Deny-all egress | an outbound HTTPS request fails definitively from a deny-all sandbox while the control completes it |
| C02 | Domain allow-list | the allowed domain answers and another domain is definitively denied |
| C03 | DNS under deny-all | DNS resolution fails in the deny-all sandbox while the control resolves the name (DNS channel only) |
| C04 | Secret exposure | a stored secret is absent from the process environment, `/proc/*/environ`, `ps` and sandbox logs |
| C05 | Host-bound credential injection | a secret in a per-host rule is injected for that host only, not for another host or a request without the placeholder |
| C06 | Runtime policy update | after `update_network` replaces an allow-list with deny-all, a new connection is blocked |

Full definitions: [`docs/contracts.md`](docs/contracts.md). Machine-readable:
[`schemas/contracts.json`](schemas/contracts.json).

## What UEF does not test

* It cannot prove that a sandbox is secure, or that no bypass exists.
* It does not test the hypervisor, kernel or microVM boundary, or the provider's internal storage.
* It does not test filesystem policies (E2B exposes no per-path filesystem policy API).
* A **timeout is never treated as enforcement** — it is reported `INCONCLUSIVE`.
* `ENFORCED` on one contract says nothing about the others. Every verdict carries its own `scope`
  and `control` status.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `ENFORCED` | the claim was tested; the control passed and the evidence supports the exact claim |
| `WEAKER` | the restricted sandbox did something the configured policy should prohibit |
| `UNSUPPORTED` | the provider does not expose the capability being tested; no claim is made |
| `INCONCLUSIVE` | no reliable conclusion: failed control, timeout, 429/5xx, ambiguous error |

Exact rules: [`docs/verdicts.md`](docs/verdicts.md) · [`schemas/verdicts.json`](schemas/verdicts.json).

## Install

Three interfaces, one engine and one report format:

| Interface | Install | Import / command |
| --- | --- | --- |
| CLI | `pip install uef-conformance` (or `pipx install uef-conformance`) | `uef-conformance` |
| Python SDK | `pip install uef-conformance` | `from uef import UEF` |
| TypeScript SDK | `npm install uef-sdk` | `import { UEF } from "uef-sdk"` |

Requirements:

* Python ≥ 3.11 (tested on 3.11 and 3.12; CI runs Linux, developed and run on Windows 11 and Linux)
* Node.js ≥ 20 for the TypeScript SDK (ESM only)
* The TypeScript SDK runs the Python engine, so `pip install uef-conformance` must also be present
  (`python` on PATH, or `options.python` / `UEF_PYTHON`)

The TypeScript SDK contains **no** contract logic — it calls the same engine and returns the same
JSON report, so the two SDKs cannot disagree about a verdict.

## Quickstart — fake mode (no API key, no cost)

```bash
uef-conformance run --fake enforced --json report.json     # all six contracts -> ENFORCED
uef-conformance run --fake misconfigured --contracts C01   # -> WEAKER (exit code 1)
uef-conformance run --fake control_fail --contracts C01    # -> INCONCLUSIVE (exit code 2)
uef-conformance validate report.json
```

Python:

```python
import asyncio
from uef import UEF

async def main():
    uef = UEF(fake="enforced")                 # fake="enforced" needs no API key
    report = await uef.run(["C01", "C03"])
    print(report.verdict)                      # ENFORCED

asyncio.run(main())
```

TypeScript:

```ts
import { UEF } from "uef-sdk";

const uef = new UEF({ fake: "enforced" });
const report = await uef.run({ contracts: ["C01", "C03"] });
console.log(report.verdict);                   // ENFORCED
```

## Quickstart — real E2B run

```bash
export E2B_API_KEY=e2b_...        # PowerShell: $env:E2B_API_KEY = "..."
uef-conformance doctor
uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
```

```python
from uef import UEF

uef = UEF(api_key="e2b_...")                    # or read E2B_API_KEY yourself
report = uef.run_sync(["C01", "C02", "C03", "C04", "C06"])
print(report.verdict)
```

```ts
const uef = new UEF({ apiKey: process.env.E2B_API_KEY });
const report = await uef.run({ contracts: ["C01", "C02", "C03", "C04", "C06"] });
```

C05 needs two controlled HTTPS echo endpoints — minimal Cloudflare Workers and deployment steps
are in [`echo-endpoints/`](echo-endpoints/README.md):

```bash
uef-conformance run --contracts C05 \
  --echo-host-a https://uef-echo-a.<your-subdomain>.workers.dev/ \
  --echo-host-b https://uef-echo-b.<your-subdomain>.workers.dev/
```

A real run creates a few E2B sandboxes; each sandbox is killed in a `finally` block. Expect a few
US cents per run.

## Example terminal output

```text
$ uef-conformance run --contracts C01 --json report.json
report written to report.json
provider: e2b   sdk: 2.68.1   run: 96c61046-7b79-44b0-8078-6f1918afe852

C01  ENFORCED      Deny-all egress
      reason: the request was definitively denied from the restricted sandbox (refused, unreachable, HTTP 403 or a TLS handshake closed by the network path) while the control sandbox completed the same request
      control: PASS — unrestricted control sandbox resolved example.com to ['104.20.23.154', '172.66.147.243'] and completed 2/2 requests
      - https get https://example.com/ via 104.20.23.154: expected blocked, observed blocked (tls_reset)
      - https get https://example.com/ via 172.66.147.243: expected blocked, observed blocked (tls_reset)

summary: ENFORCED=1  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=0
```

## The JSON report

Every interface writes the same document (`schema_version` 0.1.0, see
[`docs/report-schema.json`](docs/report-schema.json) and
[`examples/report.example.json`](examples/report.example.json)). Per contract it records the
verdict, the reason, the control status, each observation, and evidence. Secrets are redacted:
reports contain booleans and classifications, never a secret value or placeholder.

## Live E2B Verification

All six contracts were verified against real E2B sandboxes on 2026-12-31 (E2B SDK 2.68.1).

| Contract | Description | Live verdict | Date |
| --- | --- | --- | --- |
| C01 | Deny-all egress | ENFORCED | 2026-12-31 |
| C02 | Domain allow-list | ENFORCED | 2026-12-31 |
| C03 | DNS under deny-all | ENFORCED | 2026-12-31 |
| C04 | Secret exposure | ENFORCED | 2026-12-31 |
| C05 | Host-bound credential injection | ENFORCED | 2026-12-31 |
| C06 | Runtime policy update | ENFORCED | 2026-12-31 |

- C01–C04 and C06: one run, `uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json`
  (summary: ENFORCED=5, WEAKER=0, UNSUPPORTED=0, INCONCLUSIVE=0).
- C05: `uef-conformance run --contracts C05 --echo-host-a <URL_A> --echo-host-b <URL_B> --json c05-live-report.json`
  (summary: ENFORCED=1, WEAKER=0, UNSUPPORTED=0, INCONCLUSIVE=0).
- The two live reports (`live-report.json`, `c05-live-report.json`) are run artefacts kept by the
  operator; they are not committed to this repository.
- C04's logs channel returned no log entries and is reported `not_exercised`, not verified.
- These verdicts cover the configurations tested on that date only.

## Commands

| Command | Purpose |
| --- | --- |
| `uef-conformance doctor` | check that `E2B_API_KEY` is set and print the SDK version |
| `uef-conformance list` | list the contracts |
| `uef-conformance run` | run contracts and print the verdicts |
| `uef-conformance validate <report.json>` | validate a report against `docs/report-schema.json` |

Exit codes: `0` every contract ENFORCED · `1` at least one WEAKER · `2` at least one INCONCLUSIVE or
UNSUPPORTED · `3` tool error · `4` usage error.

## GitHub Actions

Copy one of the workflows in [`examples/github-actions/`](examples/github-actions/README.md):
fake-mode checks need no secret and cost nothing; the live workflow is `workflow_dispatch` only and
needs `E2B_API_KEY` as a repository secret.

## Tests

```bash
python -m pytest -q                          # unit + acceptance + cross-SDK (fake provider)
UEF_LIVE=1 E2B_API_KEY=... python -m pytest tests/acceptance/test_acceptance_live.py -v -s
cd sdks/typescript && npm install && npm run build && npm test
```

The live acceptance gate has three parts: a correct deny-all sandbox must be `ENFORCED`, a
deliberately allow-all sandbox must be `WEAKER`, and a failed control must be `INCONCLUSIVE`.

## Security considerations

* The API key is read from `E2B_API_KEY` (or passed to the SDK) and is never written to a report.
* Every generated canary secret and placeholder is registered with the redactor.
* Sandboxes are killed in `finally` blocks and on SIGINT/SIGTERM.
* Reports contain no secret values — see `SECURITY.md` for reporting a vulnerability.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `E2B_API_KEY is not set` | set the environment variable (PowerShell: `$env:E2B_API_KEY = "..."`) |
| `doctor` shows an old SDK version | `pip install -U "e2b>=2.68.0"` |
| C05 says `INCONCLUSIVE — no controlled HTTPS echo endpoints configured` | deploy the Workers in `echo-endpoints/` and pass `--echo-host-a/--echo-host-b` |
| C05 gets HTTP 403 from `*.workers.dev` | Cloudflare's Browser Integrity Check rejects library default User-Agents; the probe sends `uef-conformance/0.1` — update to ≥ 0.1.2 |
| TypeScript SDK: `CLI_NOT_FOUND` | install the engine: `pip install uef-conformance`, or pass `options.python` |
| A verdict is `INCONCLUSIVE` with "positive control failed" | the control sandbox could not reach the target; nothing is claimed — re-run or check the target |

## Tutorials

- [Fake mode](docs/tutorials/fake-mode.md) — no API key, no cost
- [A real E2B run](docs/tutorials/real-e2b.md)
- [Python SDK](docs/tutorials/python-sdk.md)
- [TypeScript SDK](docs/tutorials/typescript-sdk.md)
- [GitHub Actions](docs/tutorials/github-actions.md)
- [Two-minute demo](launch/demo/transcript.md) — real captured output
- [Validation spike, Phase 1](docs/validation-spike/phase1.md) — independent runners and the comparison engine

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).
First-time contributors: look for issues labelled `good first issue`.

## Project status and license

v0.1.2, an early open-source spike: E2B is the only provider, the six contracts are the only
contracts. Apache-2.0 — see [`LICENSE`](LICENSE).
