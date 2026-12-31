#!/usr/bin/env bash
# UEF two-minute terminal demo (fake mode: no E2B API key, no network, no cost).
# Run from the repository root after `pip install -e ".[dev]"`.
set -e

hr() { printf '\n────────────────────────────────────────────────────────────\n'; }

echo "# 1. The six contracts"
uef-conformance list

hr
echo "# 2. A correctly configured sandbox -> ENFORCED"
uef-conformance run --fake enforced --contracts C01,C03 --json /tmp/uef-demo-enforced.json

hr
echo "# 3. A sandbox whose policy is silently open -> WEAKER"
uef-conformance run --fake misconfigured --contracts C01 || true

hr
echo "# 4. A failed positive control -> INCONCLUSIVE (never ENFORCED)"
uef-conformance run --fake control_fail --contracts C01 || true

hr
echo "# 5. The report is JSON and validates against the shared schema"
uef-conformance validate /tmp/uef-demo-enforced.json
python3 - <<'PY'
import json
report = json.load(open("/tmp/uef-demo-enforced.json"))
print("schema_version:", report["schema_version"])
print("summary:", report["summary"])
print("verdicts:", {r["contract_id"]: r["verdict"] for r in report["results"]})
PY

hr
echo "# 6. Same engine from Python"
python3 - <<'PY'
from uef import UEF
report = UEF(fake="enforced").run_sync(["C01", "C03"])
print("python sdk overall:", report.verdict)
PY

hr
echo "# Done. Real E2B run: set E2B_API_KEY and drop --fake."
