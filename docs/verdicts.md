# Verdicts

Every contract returns exactly one of four verdicts. The decision rules are contract-specific;
the shared vocabulary is in `src/uef_conformance/verdicts.py`.

## ENFORCED

Returned only when **all** of the following hold:

1. The positive control passed in the same run (the unrestricted control sandbox reached the
   same destination).
2. The restricted sandbox produced a **definitive denial** for the action the policy should
   prohibit.
3. The evidence supports the exact claim being tested — no more.
4. There is no unresolved infrastructure or measurement ambiguity (no 429, 5xx, timeout, or
   ambiguous error).

A definitive denial is one of: `refused` (connection refused), `unreachable`
(`ENETUNREACH`/`EHOSTUNREACH`), `http_403` (a proxy rejected the request), or `tls_reset`
(the connection was accepted and then closed during the TLS handshake — an active denial, not a
timeout; it counts only when the control sandbox completed the same request in the same run).
For C03 the definitive signal is `dns_failure`.

## WEAKER

Returned when the restricted sandbox **directly performed** an action the configured policy
should prohibit — for example it connected, it resolved a name, it reached a host that should be
blocked, or the secret value appeared in a tested channel.

WEAKER is evidence about the configuration that was tested, not a statement that the provider is
insecure.

## UNSUPPORTED

Returned when the provider does not expose the capability the contract needs (for example, a
provider with no secret store). No security claim is made and the contract is not counted as
passing or failing.

## INCONCLUSIVE

Returned for:

- a failed positive control;
- a timeout without definitive enforcement evidence;
- HTTP 429 or 5xx from the provider;
- an ambiguous error (TLS error, unknown OSError, unparseable probe output);
- insufficient evidence (probe returned nothing, logs API unavailable where it is required).

## Why timeouts are never ENFORCED

A connection attempt that times out looks the same whether a firewall dropped the packet, the
route is missing, or the destination is down. Treating a timeout as proof of enforcement is the
most common way a conformance tool can produce false confidence, so every contract maps a
timeout to `INCONCLUSIVE`.

## Observation states

Each observation records `expected` and `observed`:

| observed | meaning |
| --- | --- |
| `allowed` | the action succeeded |
| `blocked` | definitive denial |
| `timeout` | timed out |
| `ambiguous` | failed for an unclear reason |
| `present` / `absent` | a secret value was found / not found in a channel |
| `not_verified` | the channel could not be checked |
