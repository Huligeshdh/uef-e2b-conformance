# Five good-first-issues

Create each one with the **good first issue** label. They are small, real, and none touches the
security semantics of the six contracts.

---

### 1. Documentation — fill the troubleshooting table from real error strings

**Body:** run `uef-conformance doctor`, `uef-conformance run` with no `E2B_API_KEY`,
`uef-conformance run --contracts C99`, and `uef-conformance validate` on a bad file. Compare every
error message you see with `docs/TROUBLESHOOTING.md` and add the missing rows (symptom → cause →
fix). Only documentation.

---

### 2. SDK example — a TypeScript example that writes the report to a file

**Body:** add `examples/typescript/quickstart/json_report.mjs`: run C01 and C03 in fake mode, write
`report.json`, print the path and the overall verdict. Mirror
`examples/python/quickstart/json_report.py`. Add it to `examples/typescript/quickstart/README.md`.

---

### 3. Cross-platform testing — record a Windows/macOS/Linux run

**Body:** run the test suite (`python -m pytest -q`, `npm test` in `sdks/typescript`) on your OS
and Python/Node versions and add a row to a new `docs/PLATFORMS.md` table (OS, Python, Node, result,
notes). If something fails, open an issue with the output. The CI covers Linux only today.

---

### 4. Report validation — a test that rejects a report with a missing field

**Body:** in `tests/unit/test_report.py` add a test that removes a required field (e.g.
`results[0].verdict` or `run.run_id`) from a valid report and asserts `validate_report` reports the
problem. Use the existing fixtures in `tests/fixtures/` as a starting point.

---

### 5. Reproducibility — a `scripts/check.sh` that runs everything

**Body:** add a small script that runs `python -m pytest -q`, `python scripts/export_schemas.py`
(and fails if `schemas/` changes), `uef-conformance validate examples/report.example.json`, and the
TypeScript build + tests. Document it in `CONTRIBUTING.md`. It must exit non-zero on the first
failure.

---

## Labels to create

`good first issue`, `help wanted`, `question`, `needs-repro`, `bug`, `documentation`.
