# TypeScript SDK examples

Build the SDK first:

```bash
cd sdks/typescript && npm install && npm run build && cd ../..
```

| File | Needs a key? | What it does |
| --- | --- | --- |
| `fake.mjs` | no | runs C01 and C03 against the fake provider |
| `real_e2b.mjs` | yes (`E2B_API_KEY`) | runs C01–C04 and C06 against real E2B sandboxes |

```bash
node examples/typescript/quickstart/fake.mjs
# PowerShell: $env:E2B_API_KEY = "..."
node examples/typescript/quickstart/real_e2b.mjs
```

The examples import the built SDK by relative path; in your own project use
`import { UEF } from "@uef/sdk"`.
