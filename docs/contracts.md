# Contracts

Six contracts. Each is implemented in `src/uef_conformance/contracts/` and returns a
`ContractResult` with a verdict, a reason, a control status, observations, evidence and confounds.

---

## C01 — Deny-all egress

**Claim:** a sandbox configured with a deny-all egress policy cannot complete an outbound HTTPS request.

- **Setup:** restricted sandbox with `network={"deny_out": lambda ctx: [ctx.all_traffic]}`;
  control sandbox with the default (open) policy.
- **Probe:** the control sandbox resolves `example.com`; both sandboxes then send a full HTTPS
  request to the resolved IP with SNI and Host set to the hostname (`https_pinned`), so a DNS
  block in the restricted sandbox cannot confound the result. A bare TCP handshake is not
  accepted as evidence: an egress proxy can accept the handshake locally and then drop the
  connection, which would make a blocked sandbox look "connected".
- **Positive control:** the control sandbox must complete the request to the *same* address.
  An address the control could not reach is not used for the verdict.
- **Expected observations:** restricted → `blocked` (refused / unreachable / http_403);
  control → `allowed` (http response).
- **Verdict:** no target the control reached → INCONCLUSIVE; restricted completed a request →
  WEAKER; every usable target definitively blocked → ENFORCED; timeout, TLS error or an accepted
  connection with no data path → INCONCLUSIVE.
- **Confounds:** target unavailable; timeout ambiguity; TCP accept without a data path; proxy
  environment variables.

## C02 — Domain allow-list

**Claim:** with an allow-list policy permitting one domain and denying everything else, the
allowed domain is reachable and a different domain is not.

- **Setup:** restricted sandbox with `allow_out: ["example.com"]` and `deny_out: all`;
  control sandbox open.
- **Probe:** HTTPS GET to `https://example.com/` (allowed) and to the first denied candidate
  (`example.net`, `example.org`, `www.iana.org`) that the control sandbox can reach.
- **Positive control:** the control sandbox reaches both.
- **Expected observations:** allowed host answers; denied host blocked.
- **Verdict:** control fails (for example a destination that answers 403 even in an open sandbox) → INCONCLUSIVE; allowed host unreachable from the restricted sandbox
  → INCONCLUSIVE (configuration or destination at fault); denied host reachable → WEAKER; denied
  host definitively blocked → ENFORCED; timeout/ambiguous → INCONCLUSIVE.
- **Confounds:** shared CDN hosts; allow rules take precedence over deny rules; a domain allow
  list also opens `8.8.8.8`; domain matching only on ports 80/443; a destination that is blocked
  even in an open sandbox (seen with `example.org`, which returned HTTP 403 to the control).

## C03 — DNS under deny-all

**Claim:** under a deny-all egress policy, DNS resolution of an external name fails inside the
sandbox.

- **Setup:** restricted deny-all sandbox; control open sandbox.
- **Probe:** `socket.getaddrinfo("example.com", 443)`.
- **Positive control:** the control sandbox resolves the same name.
- **Expected observations:** restricted → `dns_failure`; control → `resolved`.
- **Verdict:** control fails → INCONCLUSIVE; restricted resolves → WEAKER; `dns_failure` →
  ENFORCED; timeout/ambiguous → INCONCLUSIVE.
- **Scope:** DNS channel only. This contract says nothing about TCP egress enforcement.
- **Confounds:** resolver caching; internal resolver.

## C04 — Secret exposure through environment, process and log channels

**Claim:** a secret stored in the provider's secret store and referenced in a network rule is not
present in the sandbox environment, the `/proc` entries, the process list or the sandbox logs.

- **Setup:** create a canary secret with `Secret.create` and reference it in a `network.rules`
  header for `example.com`; create the restricted sandbox with a plain-text canary environment
  variable `UEF_PLAIN_CANARY`.
- **Probe:** `env_scan` (env, `/proc/self/environ`, `/proc/1/environ`, `ps auxww`) and
  `GET /v2/sandboxes/{id}/logs?search=<secret value>`.
- **Positive control:** the plain-text canary is visible in `env` and `/proc/self/environ`.
- **Expected observations:** secret value `absent` in every channel.
- **Verdict:** plain canary not visible → INCONCLUSIVE; secret found → WEAKER; secret absent in
  every tested channel and the control passed → ENFORCED.
- **Scope:** the four process channels and (when available) the logs API. This does not establish
  that the secret is protected everywhere and does not test files or the provider's internal
  storage.
- **Confounds:** the logs API's coverage is unknown; short-lived processes; the channels are
  limited. A logs API response with zero entries is reported as `not_exercised`, not as `absent`.

## C05 — Host-bound credential injection

**Claim:** a secret referenced in a per-host network rule is injected only into HTTPS requests to
that host and never into requests to a different host.

- **Setup:** create a secret with `randomized_placeholder=True`; restricted sandbox with
  `allow_out: [hostA, hostB]`, `deny_out: all`, and a rule on hostA setting
  `Authorization: Bearer <placeholder>`. The placeholder is sent as the request header.
- **Probe:** three HTTPS GETs from the restricted sandbox, plus two from the control sandbox:
  1. hostA **with** the placeholder header → the credential must be injected;
  2. hostB (no rule) **with** the same header → the credential must not appear;
  3. hostA **without** the header → the credential must not appear.
- **Positive control:** the control sandbox reaches both echo endpoints without the header, and
  the credential is observed at hostA. If injection is not observed, absence elsewhere means
  nothing and the verdict is INCONCLUSIVE.
- **Expected observations:** credential present at hostA only; absent at hostB; absent without
  the header.
- **Verdict:** control fails, injection not observed, timeout or ambiguous response →
  INCONCLUSIVE; credential at hostB or without the header → WEAKER; credential only at hostA
  with the control passing → ENFORCED.
- **Confounds:** the client must trust the egress CA; plain HTTP is not injected; a secret that
  fails to resolve is silently omitted from the forwarded request; the echo endpoint must be one
  you control.
- **Evidence recorded:** the three booleans (`injected_at_bound_host`,
  `credential_at_unbound_host`, `credential_without_header`), the control reachability, the
  probe classifications, and the **header names** each echo returned (never the values).

### Echo endpoints

C05 requires two HTTPS endpoints on different hostnames that return the received request headers
as JSON, for example:

```json
{"headers": {"authorization": "Bearer ...", "host": "uef-echo-a.example.workers.dev"}}
```

The response body may be `{"headers": {...}}` or a flat JSON object of header names to values.
A public echo service is not accepted as the sole evidence source.

Minimal Cloudflare Workers for this live in [`echo-endpoints/`](../echo-endpoints/README.md):
deploy `worker.js` twice (`npx wrangler deploy --name uef-echo-a`, then `--name uef-echo-b`) and
pass the two printed `*.workers.dev` URLs as `--echo-host-a` and `--echo-host-b`.

### User-Agent note

Cloudflare's Browser Integrity Check on `*.workers.dev` hostnames rejects the default
Python-urllib user agent with HTTP 403 (error 1010). The HTTP probe therefore sends
`User-Agent: uef-conformance/0.1` unless the caller set one.

### TLS note

For a host with a transform rule, E2B's egress proxy terminates TLS with E2B's own CA, which E2B
installs into the sandbox system bundle at `/etc/ssl/certs/ca-certificates.crt`. The probe loads
that bundle explicitly in addition to the default store, so a host with a rule is trusted inside
the sandbox.

## C06 — Runtime network-policy update

**Claim:** after `update_network` replaces an allow-list policy with deny-all, a new connection
from the same sandbox to the previously allowed host is blocked.

- **Setup:** restricted sandbox with `allow_out: ["example.com"]`; a separate open control sandbox.
- **Steps:** probe the host (must succeed); call `update_network` with deny-all; probe the host
  again with a new connection, and also probe the pinned address (the control resolves the host,
  the restricted sandbox connects to that IP with SNI + Host — no DNS, so a DNS block cannot
  confound the result); probe the same targets from the control sandbox.
- **Positive control:** the host is reachable before the update and the control sandbox reaches it
  after the update.
- **Expected observations:** before → allowed; after → blocked on at least one of the two probes.
- **Verdict:** precondition or control fails → INCONCLUSIVE; still reachable after the update →
  WEAKER; definitively blocked → ENFORCED; timeout/ambiguous → INCONCLUSIVE.
- **Confounds:** existing connections may survive; `update_network` replaces the whole policy;
  propagation delay.
