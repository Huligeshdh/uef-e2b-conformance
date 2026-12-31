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
- **One contract engine.** Contract logic lives in `src/uef_conformance/` only. The Python SDK and
  the TypeScript SDK must not re-implement a verdict rule.
- **Do not add a new provider, a dashboard, a policy language or scheduled drift detection**
  without prior discussion in an issue.

## Development setup

```bash
pip install -e ".[dev]"
python -m pytest -q                       # 71 passed, 9 skipped (fake provider)

cd sdks/typescript
npm install
npm run build
npm test                                  # TypeScript SDK tests (needs python on PATH)
```

## Adding a contract

1. Create `src/uef_conformance/contracts/cNN_name.py` subclassing `Contract`.
2. Implement `run(ctx)` returning a `ContractResult` with contract-specific verdict rules.
3. Add a unit test in `tests/unit/test_contract_verdicts.py` covering every verdict.
4. Add the contract to `ALL_CONTRACTS` in `src/uef_conformance/contracts/__init__.py`.
5. Run `python scripts/export_schemas.py` (updates `schemas/contracts.json`).
6. Document it in `docs/contracts.md` and add a fixture under `tests/fixtures/`.

## Adding a provider adapter

1. Implement `Provider` from `src/uef_conformance/provider/base.py`: `create`, `run_probe`,
   `update_network`, `logs`, `kill`, and `capabilities`.
2. Declare only the capabilities the provider really exposes — a contract whose capability is not
   declared returns `UNSUPPORTED` and makes no claim.
3. Add a fake behaviour in `provider/fake.py` for each new verdict path.
4. Do not change an existing contract's meaning to fit a provider.

## Contributing to the Python SDK

`src/uef/` is a thin wrapper over `uef_conformance.runner.run`. Tests: `tests/unit/test_python_sdk.py`.
Keep the public names in `uef/__init__.py` stable.

## Contributing to the TypeScript SDK

`sdks/typescript/` is a typed client that runs `python -m uef_conformance.cli run … --json <tmp>`.
It must stay free of contract logic. Build with `npm run build`, test with `npm test`
(set `UEF_PYTHON` if `python` is not the right executable).

## Adding a shared compatibility fixture

Create `tests/fixtures/<name>.json` with `input` (fake behaviour, contracts, echo hosts),
`expected_overall` and `expected` (contract id → verdict). `tests/cross_sdk/test_cross_sdk.py`
runs it through both SDKs and requires identical normalised results.

## Reporting a finding

Open an issue with the JSON report (secrets are redacted by the tool) and the exact command that
produced it.
