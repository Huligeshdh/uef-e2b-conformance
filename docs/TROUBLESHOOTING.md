# Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `E2B_API_KEY is not set` | no key in the environment | PowerShell: `$env:E2B_API_KEY = "..."` · bash: `export E2B_API_KEY=e2b_...` |
| `uef-conformance doctor` shows an old e2b version | old dependency | `pip install -U "e2b>=2.68.0"` |
| C05 `INCONCLUSIVE` — "no controlled HTTPS echo endpoints configured" | C05 needs two echo endpoints | deploy `echo-endpoints/` and pass `--echo-host-a` / `--echo-host-b` |
| C05 `INCONCLUSIVE` — HTTP 403 from `*.workers.dev` | Cloudflare Browser Integrity Check rejects library User-Agents | use `uef-conformance >= 0.1.2` (sends `User-Agent: uef-conformance/0.1`) |
| `INCONCLUSIVE` — "positive control failed" | the unrestricted control sandbox could not reach the target | nothing is claimed; re-run or check the target hostname |
| `INCONCLUSIVE` — timeout | a probe timed out | a timeout is never enforcement; re-run; if it repeats, open an issue |
| `INCONCLUSIVE` — 429 or 5xx | provider rate limit / server error | wait and re-run |
| `UNSUPPORTED` | the provider does not expose the capability (e.g. a secret store) | no claim is made; nothing to fix |
| C04 scope says "Logs channel NOT verified" | the logs API returned no entries | expected when no logs exist; the other four channels were checked |
| `uef-conformance: command not found` | the package is not on PATH | `pip install --user uef-conformance`, or use `python -m uef_conformance.cli` |
| Python SDK: `UEFConfigError: unknown contract 'C99'` | contract id typo | ids are `C01`–`C06` (`uef-conformance list`) |
| TypeScript SDK: `CLI_NOT_FOUND` | the Python engine is not installed or not on PATH | `pip install uef-conformance`, or pass `options.python` / set `UEF_PYTHON` |
| TypeScript SDK: `CONFIG` on an unknown contract | the CLI exited with code 4 | use `C01`–`C06` |
| `npm test` in `sdks/typescript`: cannot find the `test` directory | old script `node --test test/` (fails on Node 22) | use `"test": "node --test"` (fixed in 0.2.0) |
| `uef-conformance validate report.json` fails | the report does not match `docs/report-schema.json` | check `schema_version` (0.1.0) and that you passed a UEF report |
| Verdict `WEAKER` on a real run | the sandbox did something the policy should prohibit | open an issue with the report and the exact command |

Exit codes of `uef-conformance run`: `0` all ENFORCED · `1` at least one WEAKER ·
`2` at least one INCONCLUSIVE or UNSUPPORTED · `3` tool error · `4` usage error.
