# External adoption program

Anyone can run UEF against their own E2B account and share the result. The goal is independent
evidence, not endorsements.

## Steps

1. **Install** — `pip install uef-conformance` (CLI + Python SDK) or `npm install uef-sdk`.
2. **Fake mode** — `uef-conformance run --fake enforced` (no key, no cost). Confirm the tool works
   on your machine.
3. **Real E2B run** — set `E2B_API_KEY` and run the five contracts that need no extra setup:

   ```bash
   uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
   ```

4. **C05 (optional)** — deploy `echo-endpoints/` and pass `--echo-host-a` / `--echo-host-b`.
5. **Validate the report** — `uef-conformance validate live-report.json`.
6. **Submit it** — open an issue with the **External test report** template
   (`.github/ISSUE_TEMPLATE/external-report.md`), or post it in GitHub Discussions → Show and tell.
7. **Report an unexpected verdict** — include the report, the exact command, UEF version, e2b SDK
   version, Python version and OS.

## What the report contains

The JSON report contains: run id, timestamps, provider name, SDK versions, contract results
(verdict, reason, control status), observations (hostnames, IP addresses, HTTP status codes,
error classifications), and counts. It contains **no secret values and no placeholders** — every
secret is registered with the redactor before it is used.

## Privacy: review the report before you share it

Even though secrets are redacted, a report still shows which hostnames and IP addresses were
probed, the sandbox ids, and the region. If you need to hide any of that:

| Field | Where | What to do |
| --- | --- | --- |
| `sandboxes[].id` | top level | replace with `"<redacted>"` |
| `run.run_id` | `run` | replace with any string |
| `run.region` | `run` | set to `null` |
| `environment` | top level | delete keys you do not want to share |
| hostnames / IPs in `results[].observations[].detail` and `evidence` | per result | remove the hostnames you consider private |
| `results[].verdict`, `verdict_reason`, `control` | per result | **keep** — this is the evidence |

```bash
# quick check before posting: nothing that looks like a credential
uef-conformance validate live-report.json
```

Never paste an API key, a token or a password into an issue, a discussion or a chat.

## What we do with a report

- A `WEAKER` verdict is triaged as a possible measurement bug first, then as a provider finding.
- A `INCONCLUSIVE` verdict is reviewed for a control or probe problem.
- Reports are never edited; a maintainer may quote the verdict and the version.
- Nothing is published as a statistic without the reporter's agreement.

## What this program is not

- It is not a certification. UEF does not certify a sandbox as secure.
- It does not test the hypervisor, kernel or microVM boundary.
- Submitting a report does not imply any partnership with E2B or the reporter.
