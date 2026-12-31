## What this changes

<!-- One or two sentences. Link the issue if there is one. -->

## Checklist

- [ ] `python -m pytest -q` passes
- [ ] For SDK changes: `cd sdks/typescript && npm run build && npm test` passes
- [ ] For contract changes: `python scripts/export_schemas.py` was run and `schemas/` is committed
- [ ] No secret, API key or real credential is in the diff
- [ ] No claim was added that the tests do not support (see `docs/methodology.md`)
