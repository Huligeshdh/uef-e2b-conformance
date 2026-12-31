# Tutorial — Python SDK

```bash
pip install uef-conformance        # the same distribution ships the CLI and the SDK
```

## Fake mode (no API key)

```python
import asyncio
from uef import UEF

async def main():
    uef = UEF(fake="enforced")
    report = await uef.run(["C01", "C03"])
    print(report.verdict)                       # ENFORCED
    for r in report.results:
        print(r.contract_id, r.verdict, r.title)

asyncio.run(main())
```

There is a blocking variant: `UEF(fake="enforced").run_sync(["C01"])`.

## Real E2B

```python
from uef import UEF

uef = UEF(api_key="e2b_...")          # or omit and set E2B_API_KEY
report = uef.run_sync(["C01", "C02", "C03", "C04", "C06"])
print(report.verdict)
print(report.to_json()[:200])
```

C05 needs the echo endpoints:

```python
report = uef.run_sync(["C05"],
                      echo_host_a="https://uef-echo-a.<sub>.workers.dev/",
                      echo_host_b="https://uef-echo-b.<sub>.workers.dev/")
```

## The Report object

| Member | Meaning |
| --- | --- |
| `report.verdict` | overall verdict (WEAKER > INCONCLUSIVE > UNSUPPORTED > ENFORCED) |
| `report.results` | list of `Result` (contract_id, verdict, reason, control_status, observations, evidence, scope) |
| `report.summary` | counts per verdict |
| `report.to_json()` / `report.write(path)` | serialise the JSON report |
| `report.result_for("C01")` | one result |

## Errors

`UEFConfigError` (unknown contract, unknown fake behaviour, missing API key) and `UEFProviderError`
(kind: rate_limited, server_error, timeout, auth, not_found, unknown).
