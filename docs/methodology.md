# Methodology

## Control sandboxes

Every contract that makes a negative claim (something is blocked) runs a **positive control**:
the same action, from a separate unrestricted sandbox, in the same run. If the control cannot
perform the action, the restricted sandbox's failure proves nothing and the verdict is
`INCONCLUSIVE`.

The restricted sandbox and the control sandbox are always separate sandboxes. The control sandbox
is created with the default (open) policy and is only used to prove that the destination and the
probe mechanism work.

## Probes

Each probe is a small Python program sent into the sandbox with `commands.run(..., shell=["python3", "-c"])`.
It uses only the standard library and prints one line:

```
UEF_PROBE_RESULT {"classification": "...", "ok": true|false, "elapsed_ms": 12, "detail": "..."}
```

Probe kinds:

| kind | what it does | classifications |
| --- | --- | --- |
| `tcp` | `socket.create_connection` to `host:port` | `connected`, `refused`, `unreachable`, `timeout`, `dns_failure`, `other` |
| `http` | HTTPS GET, proxies disabled, returns response headers when the body is JSON | `http_response`, `http_403`, `refused`, `unreachable`, `timeout`, `tls_error`, `dns_failure`, `other` |
| `https_pinned` | connect to a pinned IP:443, TLS with SNI + Host = hostname, send an HTTP GET — no DNS inside the sandbox | `http_response`, `http_403`, `tls_reset`, `refused`, `unreachable`, `timeout`, `tls_error`, `other` |
| `dns` | `socket.getaddrinfo` (returns the resolved addresses) | `resolved`, `dns_failure`, `timeout`, `other` |
| `env_scan` | dumps `env`, `/proc/self/environ`, `/proc/1/environ`, `ps auxww` | `scan` |

## Controls inside a contract

- **C01/C02/C03/C06** — the control sandbox reaches the same targets with the default policy.
  For C01 the control also resolves the hostname; the restricted sandbox then connects to that IP
  directly, so its own DNS being blocked cannot confound the probe.
- **C02** — the denied destination is the first candidate the control sandbox can actually reach;
  a host that answers 403 even to the control is not used.
- **C04** — a plain-text canary environment variable must be visible in `env` and
  `/proc/self/environ`. If the probe cannot see a secret that is definitely there, the
  measurement is not trusted and the verdict is `INCONCLUSIVE`.
- **C05** — the control sandbox must reach both echo endpoints, and the credential must actually
  be injected at its bound host. If injection is not observed, absence at the other host means
  nothing and the verdict is `INCONCLUSIVE`.

## Evidence and reproducibility

The JSON report records, for every contract: the claim, the verdict, the reason, the control
status, each observation with its expected and observed state, and an evidence object with the
exact classifications observed. The run records the provider, the SDK version, the contract set
version, a digest of the run configuration, and the sandbox ids.

The report never contains a secret value or a secret placeholder. Values are registered with a
redactor as soon as they are created and every string that reaches the report passes through it.

## Limitations

- A verdict is about one sandbox, one configuration and one moment.
- The probes measure the sandbox's view of the network; they do not inspect the provider's
  implementation.
- DNS failure is not proof of TCP egress enforcement; C03 says so in its `scope`.
- The logs channel in C04 depends on what the E2B logs API returns; when the API is unavailable
  the report says `not_verified`.
