# Five good-first-issues

Create each one with the **good first issue** label. They are small, real and do not touch the
security semantics of the six contracts.

---

### 1. Add a `--quiet` flag to the CLI

**Body:** `uef-conformance run --quiet` should print only the summary line (`summary: ENFORCED=…`).
Today the CLI always prints the per-contract details. Touches `src/uef_conformance/cli.py` only.
Add a test in `tests/unit/` that runs the CLI with `--quiet` and checks the output has no `reason:` line.

---

### 2. Add fixtures for `rate_limited` and `server_error`

**Body:** the fake provider has behaviours `rate_limited` and `server_error` that return INCONCLUSIVE.
Add `tests/fixtures/rate_limited.json` and `tests/fixtures/server_error.json` (copy the shape of
`tests/fixtures/timeout.json`), then run `python -m pytest tests/cross_sdk -q` and make both SDKs agree.
See `CONTRIBUTING.md` → "Adding a shared compatibility fixture".

---

### 3. Document every CLI error message in a troubleshooting table

**Body:** run `uef-conformance doctor`, `run` without `E2B_API_KEY`, `run --contracts C99`,
`validate` on a bad file. Collect every error string the CLI prints and add a row for each to the
README troubleshooting table with the fix.

---

### 4. Add a TypeScript example that writes the report to a file

**Body:** `examples/typescript/quickstart/json_report.mjs` — run C01 and C03 in fake mode, write
`report.json`, print the path and the overall verdict. Mirror `examples/python/quickstart/json_report.py`.

---

### 5. Make the CLI accept `--json -` (report to stdout)

**Body:** today `--json` takes a file path. With `--json -`, write the report JSON to stdout and
nothing else (no human summary). Add a test. Touches `src/uef_conformance/cli.py` and
`src/uef_conformance/report.py`.

---

## Labels to create

`good first issue`, `help wanted`, `question`, `needs-repro`, `bug`, `documentation`.
