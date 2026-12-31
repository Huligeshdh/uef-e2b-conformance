# Tutorial — fake mode (no API key, no cost)

Fake mode runs the same six contracts against an in-memory provider that simulates a sandbox.
It is how you learn the tool, how the tests run, and how CI checks UEF without spending money.

## Try it

```bash
uef-conformance run --fake enforced --contracts C01,C03 --json report.json
```

Output (abridged):

```text
C01  ENFORCED      Deny-all egress
      control: PASS — unrestricted control sandbox resolved example.com to ['93.184.216.34'] and completed 1/1 requests
      - https get https://example.com/ via 93.184.216.34: expected blocked, observed blocked (refused)
summary: ENFORCED=2  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=0
```

## The behaviours

`--fake <behaviour>` chooses what the simulated sandbox does:

| Behaviour | What it simulates | Typical verdict |
| --- | --- | --- |
| `enforced` | the policy is enforced correctly | ENFORCED |
| `misconfigured` | the policy is silently open | WEAKER |
| `control_fail` | the unrestricted control sandbox cannot reach anything | INCONCLUSIVE |
| `restricted_timeout` | probes time out | INCONCLUSIVE (a timeout is never enforcement) |
| `rate_limited` | the provider returns 429 | INCONCLUSIVE |
| `server_error` | the provider returns 5xx | INCONCLUSIVE |
| `secret_leak` | a stored secret appears in the sandbox | WEAKER (C04) |
| `credential_leak` | the credential appears at a host with no rule | WEAKER (C05) |
| `credential_leak_no_header` | the credential appears without the placeholder header | WEAKER (C05) |
| `ambiguous_response` | the probe fails with an ambiguous error | INCONCLUSIVE |
| `unsupported_secrets` | the provider exposes no secret store | UNSUPPORTED (C04, C05) |

```bash
uef-conformance run --fake misconfigured --contracts C01    # -> WEAKER, exit code 1
uef-conformance run --fake control_fail --contracts C01     # -> INCONCLUSIVE, exit code 2
```

## Same thing from Python and TypeScript

```python
from uef import UEF
print(UEF(fake="enforced").run_sync(["C01"]).verdict)     # ENFORCED
```

```ts
const report = await new UEF({ fake: "enforced" }).run({ contracts: ["C01"] });
console.log(report.verdict);                               // ENFORCED
```

C05 in fake mode needs two echo host names, e.g. `echo_host_a="https://echo-a.uef.test/anything"`.
