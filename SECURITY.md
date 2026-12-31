# Security policy

## What this tool does

`uef-conformance` creates E2B sandboxes, runs network probes inside them, and writes a JSON
report. It is a testing tool. It is not a security boundary and it does not make a sandbox
secure.

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | yes (current) |

## Handling of secrets

- The E2B API key is read from the `E2B_API_KEY` environment variable (or passed to the SDK). It is
  never written to a report, never logged, and never passed into a sandbox.
- Canary secrets created by C04 and C05 are registered with a redactor as soon as they exist;
  every string that reaches the report or the logs passes through the redactor.
- Canary secrets are destroyed at the end of the contract that created them.
- Reports contain booleans and classifications, not secret values or placeholders.
- The TypeScript SDK passes the API key to the Python engine through the child-process environment
  only; it is never written to disk.

## Sandbox lifecycle

- Sandboxes are created with a short timeout (default 180 s) and are killed in `finally` blocks.
- Any sandbox still alive at the end of a run is killed unless `--keep-sandboxes` is passed.
- SIGINT/SIGTERM handlers kill all live sandboxes.

## Reporting a vulnerability

Please open a private security advisory on GitHub
(https://github.com/Huligeshdh/uef-e2b-conformance/security/advisories/new) rather than a public
issue, and include the version, the command and the report.

## Out of scope

- Vulnerabilities in E2B itself — report those to E2B.
- The strength of a sandbox's isolation boundary — this tool does not test kernel or hypervisor
  isolation.
