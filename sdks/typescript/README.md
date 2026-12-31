# @uef/sdk — UEF TypeScript/JavaScript SDK

Typed client for **UEF — E2B sandbox security conformance**.

The SDK runs the same contract engine as the `uef-conformance` CLI (the Python package
`uef-conformance`) and returns the JSON report. It contains no contract logic of its own, so
Python and TypeScript cannot disagree about a verdict.

## Requirements

* Node.js >= 20 (ESM only)
* The UEF engine on PATH: `pip install uef-conformance` (or `pipx install uef-conformance`)

## Install

```bash
npm install @uef/sdk
```

## Quickstart (fake mode, no API key)

```ts
import { UEF } from "@uef/sdk";

const uef = new UEF({ fake: "enforced" });
const report = await uef.run({ contracts: ["C01", "C02"] });
console.log(report.verdict);          // "ENFORCED"
console.log(report.results.length);   // 2
```

## Real E2B run

```ts
import { UEF } from "@uef/sdk";

const uef = new UEF({ apiKey: process.env.E2B_API_KEY });
const report = await uef.run({
  contracts: ["C01", "C02", "C03", "C04", "C05", "C06"],
});
console.log(report.verdict);          // "ENFORCED" | "WEAKER" | "UNSUPPORTED" | "INCONCLUSIVE"
```

C05 needs two controlled HTTPS echo endpoints (see `echo-endpoints/` in the repository):

```ts
const report = await uef.run({
  contracts: ["C05"],
  echoHostA: "https://uef-echo-a.example.workers.dev/",
  echoHostB: "https://uef-echo-b.example.workers.dev/",
});
```

## Options

| Option | Meaning |
| --- | --- |
| `apiKey` | E2B API key (default: `E2B_API_KEY` environment variable) |
| `fake` | Offline mode behaviour: `enforced`, `misconfigured`, `control_fail`, `restricted_timeout`, `rate_limited`, `server_error`, `secret_leak`, `credential_leak`, `credential_leak_no_header`, `ambiguous_response`, `unsupported_secrets` |
| `echoHostA`, `echoHostB` | Echo endpoints for C05 |
| `probeTimeout`, `sandboxTimeout` | Seconds |
| `python` | Python executable that has the UEF engine installed (default `python`, or `UEF_PYTHON`) |

## Errors

`UEFError` with `code`:

| Code | Meaning |
| --- | --- |
| `CONFIG` | invalid option (for example an unknown fake behaviour) |
| `CLI_NOT_FOUND` | the Python engine could not be started |
| `CLI_FAILED` | the engine exited without writing a report |
| `INVALID_REPORT` | the report JSON was malformed |

## Verdicts

`ENFORCED`, `WEAKER`, `UNSUPPORTED`, `INCONCLUSIVE` — the same definitions as the CLI and the
Python SDK (`schemas/verdicts.json`). The report's `verdict` field is the overall verdict:
WEAKER if any result is WEAKER, else INCONCLUSIVE, else UNSUPPORTED, else ENFORCED.

## License

Apache-2.0.
