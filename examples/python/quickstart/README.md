# Python SDK examples

| File | Needs a key? | What it does |
| --- | --- | --- |
| `fake_mode.py` | no | runs C01 and C03 against the in-memory fake provider |
| `json_report.py` | no | writes `report.json` and validates it against the schema |
| `real_e2b.py` | yes (`E2B_API_KEY`) | runs C01–C04 and C06 against real E2B sandboxes |

```bash
python examples/python/quickstart/fake_mode.py
python examples/python/quickstart/json_report.py
# PowerShell: $env:E2B_API_KEY = "..."
python examples/python/quickstart/real_e2b.py
```
