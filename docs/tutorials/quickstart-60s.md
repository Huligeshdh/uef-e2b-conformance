# 60-second quickstart

**1. Install (no API key needed)**

```bash
pip install uef-conformance
```

**2. Run the six contracts against a simulated sandbox**

```bash
uef-conformance run --fake enforced
```

You should see five `ENFORCED` and one `INCONCLUSIVE` (C05 needs two echo endpoints):

```text
summary: ENFORCED=5  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=1
```

**3. See what a broken sandbox looks like**

```bash
uef-conformance run --fake misconfigured --contracts C01
# C01  WEAKER  Deny-all egress
```

**4. Same thing from Python**

```python
from uef import UEF

report = UEF(fake="enforced").run_sync(["C01", "C03"])
print(report.verdict)          # ENFORCED
```

**5. Same thing from JavaScript**

```bash
npm install uef-sdk
```

```ts
import { UEF } from "uef-sdk";

const report = await new UEF({ fake: "enforced" }).run({ contracts: ["C01"] });
console.log(report.verdict);   // ENFORCED
```

**6. Now against real E2B** (needs `E2B_API_KEY`, costs a few US cents)

```bash
uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
```

Next: [fake mode](fake-mode.md) · [real E2B](real-e2b.md) · [Python SDK](python-sdk.md) ·
[TypeScript SDK](typescript-sdk.md) · [GitHub Actions](github-actions.md) ·
[Troubleshooting](../TROUBLESHOOTING.md)
