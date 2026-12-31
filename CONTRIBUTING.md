# Contributing

Thanks for considering a contribution.

## Ground rules

- **Never fabricate a test result.** If a live test did not run, say so.
- **Unit tests must not need a network or an API key.** Live tests are opt-in via `UEF_LIVE=1`.
- **Never commit API keys, secrets or credentials.**
- **Never put a secret value in a report.** Register every secret with the redactor as soon as it
  is created.
- **A timeout is not evidence of enforcement.** Do not add a verdict path that treats a timeout as
  `ENFORCED`.
- **Do not add a new provider, a dashboard, a policy language or scheduled drift detection**
  without prior discussion in an issue.

## Development

```bash
pip install -e ".[dev]"
python -m pytest -q
```

## Adding a contract

1. Create `src/uef_conformance/contracts/cNN_name.py` subclassing `Contract`.
2. Implement `run(ctx)` returning a `ContractResult` with contract-specific verdict rules.
3. Add a unit test in `tests/unit/test_contract_verdicts.py` covering every verdict.
4. Add the contract to `ALL_CONTRACTS` in `src/uef_conformance/contracts/__init__.py`.
5. Document it in `docs/contracts.md`.

## Reporting a finding

Open an issue with the JSON report (secrets are redacted by the tool) and the exact command that
produced it.
