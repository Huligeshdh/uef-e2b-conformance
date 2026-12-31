# Tutorial — GitHub Actions

Copy one of the workflows from `examples/github-actions/` into your repository's
`.github/workflows/`.

| Workflow | Trigger | Secret | Cost |
| --- | --- | --- | --- |
| `python-fake-mode.yml` | push / PR | none | none |
| `typescript-fake-mode.yml` | push / PR | none | none |
| `live-e2b.yml` | `workflow_dispatch` only | `E2B_API_KEY` | a few US cents per run |

## Fake-mode gate (safe for every pull request)

```yaml
- run: pip install uef-conformance
- run: |
    python - <<'PY'
    from uef import UEF
    report = UEF(fake="enforced").run_sync()
    assert report.verdict == "ENFORCED", report.verdict
    PY
```

## Live run (manual only)

Add `E2B_API_KEY` under Settings → Secrets and variables → Actions, then run the workflow by hand.
Never run it on `pull_request`: a fork could trigger paid sandboxes.

```yaml
- run: uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
  env:
    E2B_API_KEY: ${{ secrets.E2B_API_KEY }}
```

The report contains no secret values; upload it as an artifact if you want to keep the evidence.
