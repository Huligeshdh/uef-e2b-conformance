# Tutorial — TypeScript / JavaScript SDK

The SDK is a typed client for the same engine: it runs `python -m uef_conformance.cli` and returns
the JSON report. **You need the Python engine installed** (`pip install uef-conformance`) and
Node.js ≥ 20.

```bash
npm install @uef/sdk
```

From this repository (before the package is published):

```bash
cd sdks/typescript && npm install && npm run build
```

## Fake mode (no API key)

```ts
import { UEF } from "@uef/sdk";

const uef = new UEF({ fake: "enforced" });
const report = await uef.run({ contracts: ["C01", "C03"] });
console.log(report.verdict);          // ENFORCED
```

## Real E2B

```ts
const uef = new UEF({ apiKey: process.env.E2B_API_KEY });
const report = await uef.run({ contracts: ["C01", "C02", "C03", "C04", "C06"] });
console.log(report.verdict);
```

## Choosing the Python executable

The SDK runs `python` by default. If your engine lives in another interpreter, pass it:

```ts
new UEF({ fake: "enforced", python: "python3" })
```

or set the environment variable `UEF_PYTHON`.

## Errors

`UEFError` with `code`: `CONFIG` (bad option / unknown contract), `CLI_NOT_FOUND` (engine not
installed), `CLI_FAILED`, `INVALID_REPORT`.

## Types

`UEFReport`, `ContractResult`, `Verdict`, `ContractId`, `FakeBehaviour` are exported with full
`.d.ts` declarations.
