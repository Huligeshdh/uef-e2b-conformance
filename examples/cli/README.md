# CLI examples

```bash
# 1. Check that the engine is ready (no API call)
uef-conformance doctor

# 2. List the six contracts
uef-conformance list

# 3. Fake mode — no API key, no cost
uef-conformance run --fake enforced --json report.json
uef-conformance run --fake misconfigured --contracts C01     # -> WEAKER, exit code 1
uef-conformance run --fake control_fail --contracts C01      # -> INCONCLUSIVE, exit code 2

# 4. Validate a report against the shared schema
uef-conformance validate report.json

# 5. Real E2B run (needs E2B_API_KEY; creates real sandboxes, small cost)
uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json

# 6. C05 needs two controlled HTTPS echo endpoints (see echo-endpoints/)
uef-conformance run --contracts C05 \
  --echo-host-a https://uef-echo-a.<your-subdomain>.workers.dev/ \
  --echo-host-b https://uef-echo-b.<your-subdomain>.workers.dev/ \
  --json c05-live-report.json
```

Exit codes: `0` all ENFORCED · `1` at least one WEAKER · `2` at least one INCONCLUSIVE or
UNSUPPORTED · `3` tool error · `4` usage error.
