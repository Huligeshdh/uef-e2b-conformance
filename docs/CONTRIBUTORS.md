# First-time contributor guide

Five minutes from clone to a green test run.

```bash
git clone https://github.com/Huligeshdh/uef-e2b-conformance.git
cd uef-e2b-conformance
pip install -e ".[dev]"
python -m pytest -q            # 71 passed, 9 skipped
```

TypeScript SDK (optional, needs Node ≥ 20 and the Python engine installed):

```bash
cd sdks/typescript
npm install
npm run build
npm test                       # 12 passed; set UEF_PYTHON if python is not the right interpreter
```

## Where to start

Look for issues labelled **good first issue** (list in `launch/good-first-issues.md`).
The safest first PRs touch docs, examples or tests — not the six contracts.

## The rules that matter

- A timeout is never evidence of enforcement (no verdict path may treat a timeout as ENFORCED).
- One contract engine: contract logic lives in `src/uef_conformance/` only.
- Never put a secret value in a report.
- Run `python scripts/export_schemas.py` if you add a contract.

Full rules: `CONTRIBUTING.md`. Architecture: `docs/ARCHITECTURE.md`.

## Your first PR checklist

- [ ] `python -m pytest -q` passes
- [ ] TypeScript tests pass if you touched `sdks/typescript`
- [ ] No secret, key or credential in the diff
- [ ] The PR template is filled in
