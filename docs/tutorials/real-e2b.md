# Tutorial — a real E2B run

This creates real E2B sandboxes and probes them. Cost is a few US cents per run; every sandbox is
killed in a `finally` block.

## 1. Get a key

Create an E2B API key at https://console.e2b.dev (the API keys tab). New accounts include free
credits.

```powershell
$env:E2B_API_KEY = Read-Host "Paste E2B API key"     # PowerShell
```
```bash
export E2B_API_KEY=e2b_...                            # bash
```

Check that the tool can see it (the key is never printed):

```bash
uef-conformance doctor
```

## 2. Run the five contracts that need no extra setup

```bash
uef-conformance run --contracts C01,C02,C03,C04,C06 --json live-report.json
uef-conformance validate live-report.json
```

Expected summary on a healthy account: `ENFORCED=5  WEAKER=0  UNSUPPORTED=0  INCONCLUSIVE=0`.

## 3. C05 needs two controlled HTTPS echo endpoints

C05 checks that a secret is injected only for its bound host. That needs two endpoints you
control that echo the request headers back as JSON. Minimal Cloudflare Workers are in
`echo-endpoints/`:

```bash
cd echo-endpoints
npx wrangler login
npx wrangler deploy --name uef-echo-a
npx wrangler deploy --name uef-echo-b
```

Then:

```bash
uef-conformance run --contracts C05 \
  --echo-host-a https://uef-echo-a.<your-subdomain>.workers.dev/ \
  --echo-host-b https://uef-echo-b.<your-subdomain>.workers.dev/ \
  --json c05-live-report.json
```

## 4. Read the verdicts

| Verdict | Meaning for this run |
| --- | --- |
| `ENFORCED` | the control passed and the evidence supports the claim |
| `WEAKER` | the sandbox did something the policy should forbid — open an issue with the report |
| `INCONCLUSIVE` | no reliable conclusion (failed control, timeout, 429/5xx, ambiguous error) |
| `UNSUPPORTED` | the provider does not expose the capability being tested |

## Notes

- A `timeout` is never counted as enforcement.
- C04's logs channel is reported `not_exercised` when the logs API returns no entries.
- Delete the Workers when you no longer need C05: `npx wrangler delete --name uef-echo-a`.
