# C05 echo endpoints

C05 (host-bound credential injection) needs **two HTTPS endpoints on different hostnames** that
return the request headers they receive as JSON:

```json
{"headers": {"authorization": "Bearer ...", "host": "uef-echo-a.example.workers.dev"}}
```

These are minimal Cloudflare Workers. `worker.js` returns the headers of a `GET` request and
nothing else: it does not log, does not store, and does not read a request body.

## Deploy (one manual step: the Cloudflare login)

Requirements: Node.js and a free Cloudflare account.

```powershell
cd echo-endpoints
npx wrangler login            # opens a browser; sign in to Cloudflare
npx wrangler deploy --name uef-echo-a
npx wrangler deploy --name uef-echo-b
```

Each `deploy` prints the URL it created, of the form:

```
https://uef-echo-a.<your-subdomain>.workers.dev
https://uef-echo-b.<your-subdomain>.workers.dev
```

Those two URLs are the `--echo-host-a` and `--echo-host-b` values for C05.

## Run C05 against E2B

```powershell
$env:E2B_API_KEY = Read-Host "Paste E2B API key"
uef-conformance run --contracts C05 `
  --echo-host-a https://uef-echo-a.<your-subdomain>.workers.dev/ `
  --echo-host-b https://uef-echo-b.<your-subdomain>.workers.dev/ `
  --json c05-live-report.json
```

## What the endpoints see

The Worker echoes whatever headers the request carried. In the C05 run the sandbox sends a
placeholder header to endpoint A; E2B's egress proxy replaces it with the real secret before the
request leaves the sandbox, so endpoint A's response shows the real value. Endpoint B receives
the placeholder unchanged. The response goes back only to the caller inside the sandbox; nothing
is logged or stored.

## Note on the User-Agent

Cloudflare's Browser Integrity Check on `*.workers.dev` returns HTTP 403 (error 1010) to
requests whose User-Agent looks like a library default (for example `Python-urllib/3.12`).
The C05 probe sends `User-Agent: uef-conformance/0.1`, so this does not affect the run.

## Clean up

```powershell
npx wrangler delete --name uef-echo-a
npx wrangler delete --name uef-echo-b
```
