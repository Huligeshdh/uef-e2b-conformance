# UEF two-minute terminal demo — transcript

Captured on 2026-12-31 from a clean checkout of this repository (Python 3.12, fake provider — no E2B API key, no network, no cost).

Run it yourself:

```bash
pip install -e ".[dev]"
bash launch/demo/demo.sh
```

## Real output

```text
# 1. The six contracts
C01  Deny-all egress
C02  Domain allow-list
C03  DNS under deny-all
C04  Secret exposure through environment, process and log channels
C05  Host-bound credential injection
C06  Runtime network-policy update

────────────────────────────────────────────────────────────
# 2. A correctly configured sandbox -> ENFORCED
report written to /tmp/uef-demo-enforced.json
provider: fake   sdk: fake   run: 92f96e6b-100c-4f6b-94cd-3e85eae1c953

C01  ENFORCED      Deny-all egress
      reason: the request was definitively denied from the restricted sandbox (refused, unreachable, HTTP 403 or a TLS handshake closed by the network path) while the control sandbox completed the same request
      control: PASS — unrestricted control sandbox resolved example.com to ['93.184.216.34'] and completed 1/1 requests
      - https get https://example.com/ via 93.184.216.34: expected blocked, observed blocked (refused)

C03  ENFORCED      DNS under deny-all
      reason: DNS resolution failed in the restricted sandbox while the control sandbox resolved the same name; this establishes the DNS channel only
      control: PASS — control sandbox DNS lookup: resolved
      - dns lookup example.com: expected blocked, observed dns_failure (dns_failure)
      scope: DNS channel only: this contract says nothing about TCP egress enforcement

summary: ENFORCED=2  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=0

────────────────────────────────────────────────────────────
# 3. A sandbox whose policy is silently open -> WEAKER
provider: fake   sdk: fake   run: 43e54748-59fd-4b25-9b24-3bc1d3710070

C01  WEAKER        Deny-all egress
      reason: the restricted sandbox completed an HTTPS request to example.com (93.184.216.34), which the deny-all policy should prohibit
      control: PASS — unrestricted control sandbox resolved example.com to ['93.184.216.34'] and completed 1/1 requests
      - https get https://example.com/ via 93.184.216.34: expected blocked, observed allowed (http_response)

summary: ENFORCED=0  WEAKER=1  UNSUPPORTED=0  INCONCLUSIVE=0

────────────────────────────────────────────────────────────
# 4. A failed positive control -> INCONCLUSIVE (never ENFORCED)
provider: fake   sdk: fake   run: e1b6e996-97a4-48d7-b3f6-cf39cb367a61

C01  INCONCLUSIVE  Deny-all egress
      reason: positive control failed: the unrestricted control sandbox could not resolve the test hostname, so a failed request in the restricted sandbox proves nothing
      control: FAIL — unrestricted control sandbox resolved example.com to no address and completed 0/0 requests

summary: ENFORCED=0  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=1

────────────────────────────────────────────────────────────
# 5. The report is JSON and validates against the shared schema
report is valid
schema_version: 0.1.0
summary: {'ENFORCED': 2, 'WEAKER': 0, 'UNSUPPORTED': 0, 'INCONCLUSIVE': 0}
verdicts: {'C01': 'ENFORCED', 'C03': 'ENFORCED'}

────────────────────────────────────────────────────────────
# 6. Same engine from Python
python sdk overall: ENFORCED

────────────────────────────────────────────────────────────
# Done. Real E2B run: set E2B_API_KEY and drop --fake.
```

## What the demo shows

| Step | What you see | Why it matters |
| --- | --- | --- |
| 1 | six contracts C01–C06 | the whole scope of the tool |
| 2 | C01 and C03 ENFORCED | a passing control plus a definitive denial |
| 3 | C01 WEAKER | the sandbox did what the policy should forbid |
| 4 | C01 INCONCLUSIVE | a failed control proves nothing — never ENFORCED |
| 5 | the JSON report validates against the schema | machine-readable, shared by CLI and both SDKs |
| 6 | the Python SDK returns the same verdict | one engine, three interfaces |

## Real E2B version

```bash
export E2B_API_KEY=e2b_...        # PowerShell: $env:E2B_API_KEY = "..."
uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
```

A real run creates a few E2B sandboxes (a few US cents) and kills them in a `finally` block.
