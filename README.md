# UEF — E2B security conformance

**A small CLI that tests whether an E2B sandbox actually enforces the egress, DNS and credential
policy that was configured for it.**

UEF (Universal Execution Fabric) is an independent, open-source security-conformance tool. It is
not a sandbox platform, not an agent runtime and not a competitor to E2B or to any other sandbox
provider. It runs six contracts against E2B, with a positive control for each, and writes a
machine-readable report with a four-state verdict.

> Status: **v0.1.2 — spike complete**. All six contracts returned `ENFORCED` against real E2B
> sandboxes on 2026-12-31 (see [Live E2B Verification](#live-e2b-verification)). The unit and
> acceptance suites run offline against an in-memory fake provider; live runs require
> `E2B_API_KEY`.

## What it can establish

For each contract, and only for the specific configuration that was tested:

- **C01 deny-all egress** — an outbound HTTPS request fails *definitively* (refused, unreachable,
  HTTP 403, or a TLS handshake closed by the network path) from a deny-all sandbox while an
  unrestricted control sandbox completes the same request.
- **C02 domain allow-list** — the allowed domain answers and another domain is definitively
  denied, while the control sandbox reaches both.
- **C03 DNS under deny-all** — DNS resolution fails in the deny-all sandbox while the control
  resolves the same name. This is about the DNS channel only.
- **C04 secret exposure** — a secret stored in the E2B secret store is absent from the process
  environment, `/proc/self/environ`, `/proc/1/environ`, the process list, and the sandbox logs
  (when the logs API returns entries).
- **C05 host-bound credential injection** — a secret referenced in a per-host network rule is
  injected for that host only, and not for another host or a request without the placeholder.
- **C06 runtime policy update** — after `update_network` replaces an allow-list with deny-all, a
  new connection to the previously allowed host is blocked while a separate control sandbox still
  reaches it.

## What it cannot establish

- It cannot prove that a sandbox is secure, or that no bypass exists. A probe shows that one
  action failed under one configuration at one moment.
- It cannot test the hypervisor, kernel or microVM boundary, or the provider's internal
  storage and logs beyond what the API returns.
- It does not test filesystem policies (E2B exposes no per-path filesystem policy API).
- A **timeout is never treated as enforcement**: it is reported as `INCONCLUSIVE`.
- `ENFORCED` on one contract says nothing about the others. Every verdict carries its own
  `scope` string and `control` status.

## Install

```bash
pip install -e ".[dev]"        # Python >= 3.11, e2b >= 2.68.0
```

## Quickstart (no API key needed)

```bash
uef-conformance list
uef-conformance run --fake enforced --json report.json          # all six contracts, fake provider
uef-conformance run --fake misconfigured --contracts C01        # -> WEAKER
uef-conformance validate report.json
```

## Live run against E2B

```bash
export E2B_API_KEY=e2b_...
uef-conformance doctor
uef-conformance run --contracts C01,C02,C03,C04,C06 --json report.json
```

C05 needs two controlled HTTPS echo endpoints — minimal Cloudflare Workers and deployment
steps are in [`echo-endpoints/`](echo-endpoints/README.md):

```bash
uef-conformance run --contracts C05 \
  --echo-host-a https://uef-echo-a.<your-subdomain>.workers.dev/ \
  --echo-host-b https://uef-echo-b.<your-subdomain>.workers.dev/
```

## Live E2B Verification

All six contracts were verified against real E2B sandboxes on 2026-12-31 (E2B SDK 2.68.1).

| Contract | Description | Live verdict | Date |
| --- | --- | --- | --- |
| C01 | Deny-all egress | ENFORCED | 2026-12-31 |
| C02 | Domain allow-list | ENFORCED | 2026-12-31 |
| C03 | DNS under deny-all | ENFORCED | 2026-12-31 |
| C04 | Secret exposure | ENFORCED | 2026-12-31 |
| C05 | Host-bound credential injection | ENFORCED | 2026-12-31 |
| C06 | Runtime policy update | ENFORCED | 2026-12-31 |

- C01–C04 and C06: one run, `uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json`
  (summary: ENFORCED=5, WEAKER=0, UNSUPPORTED=0, INCONCLUSIVE=0).
- C05: `uef-conformance run --contracts C05 --echo-host-a <URL_A> --echo-host-b <URL_B> --json c05-live-report.json`
  (summary: ENFORCED=1, WEAKER=0, UNSUPPORTED=0, INCONCLUSIVE=0).
- The two live reports (`live-report.json`, `c05-live-report.json`) are run artefacts kept by the
  operator; they are not committed to this repository.
- C04's logs channel returned no log entries and is reported `not_exercised`, not verified.
- These verdicts cover the configurations tested on that date only. They do not establish that a
  sandbox is secure, and they say nothing about the hypervisor, kernel or microVM boundary.

## Commands

| Command | Purpose |
| --- | --- |
| `uef-conformance doctor` | check that `E2B_API_KEY` is set and print the SDK version |
| `uef-conformance list` | list the contracts |
| `uef-conformance run` | run contracts and print the verdicts |
| `uef-conformance validate <report.json>` | validate a report against `docs/report-schema.json` |

Exit codes: `0` every contract ENFORCED · `1` at least one WEAKER · `2` at least one INCONCLUSIVE or
UNSUPPORTED · `3` tool error · `4` usage error.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `ENFORCED` | the claim was tested; the control passed and the evidence supports the exact claim |
| `WEAKER` | the restricted sandbox did something the configured policy should prohibit |
| `UNSUPPORTED` | the provider does not expose the capability being tested; no claim is made |
| `INCONCLUSIVE` | no reliable conclusion: failed control, timeout, 429/5xx, ambiguous error |

See `docs/verdicts.md` for the exact rules.

## Tests

```bash
python -m pytest -q                          # unit + acceptance (fake provider)
UEF_LIVE=1 E2B_API_KEY=... python -m pytest tests/acceptance/test_acceptance_live.py -v -s
```

The live acceptance gate has three parts: a correct deny-all sandbox must be `ENFORCED`, a
deliberately allow-all sandbox must be `WEAKER`, and a failed control must be `INCONCLUSIVE`.

## License

Apache-2.0. See `LICENSE`.
