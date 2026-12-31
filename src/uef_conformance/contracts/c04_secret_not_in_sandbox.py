"""C04 - secret exposure through environment, process and log channels."""
from __future__ import annotations

import secrets as _secrets

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from .base import Contract, ContractContext

PROCESS_CHANNELS = ("env", "proc_self", "proc_1", "ps")
SCOPE_PREFIX = (
    "Channels verified: process environment, /proc/self/environ, /proc/1/environ, process list. "
    "This does not establish that the secret is protected everywhere, and it does not test files "
    "or the provider's internal storage."
)


class C04SecretNotInSandbox(Contract):
    id = "C04"
    title = "Secret exposure through environment, process and log channels"
    claim = (
        "A secret stored in the provider's secret store and referenced in a network rule is not "
        "present in the sandbox environment, the /proc entries, the process list or the sandbox logs."
    )
    capability = "secrets"
    confounds = ["logs_api_coverage_unknown", "short_lived_processes", "channels_are_limited"]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        token = _secrets.token_hex(16)
        secret_name = f"uef-canary-{token[:8]}"
        secret_value = f"uef-canary-value-{token}"
        plain_value = f"uef-plain-canary-{token}"
        ctx.redactor.add(secret_value)
        ctx.redactor.add(plain_value)

        handle = None
        restricted = None
        try:
            handle = provider.create_secret(secret_name, secret_value, randomized_placeholder=False)
            ctx.redactor.add(handle.placeholder)
            policy = NetworkPolicy.rules_for(
                ["example.com"],
                {"example.com": {"Authorization": f"Bearer {handle.placeholder}"}},
            )
            restricted = ctx.create_sandbox(
                policy, envs={"UEF_PLAIN_CANARY": plain_value}, role="restricted"
            )
            scan = provider.run_probe(restricted, ProbeSpec("env_scan", "env"))
            logs = provider.logs(restricted, search=secret_value)
        finally:
            if restricted:
                ctx.kill_sandbox(restricted)
            if handle:
                provider.destroy_secret(secret_name)

        channels: dict[str, str] = dict(scan.data.get("channels") or {})
        found_plain = [name for name in ("env", "proc_self") if plain_value in channels.get(name, "")]
        found_secret = [name for name in PROCESS_CHANNELS if secret_value in channels.get(name, "")]
        logs_leak = bool(logs.available and any(secret_value in entry for entry in logs.entries))

        observations = [
            Observation(
                name=f"secret value in {name}",
                channel=name,
                expected="absent",
                observed="present" if name in found_secret else "absent",
                detail="search of the captured channel output",
            )
            for name in PROCESS_CHANNELS
        ]
        logs_exercised = bool(logs.available and logs.entries)
        observations.append(
            Observation(
                name="secret value in sandbox logs",
                channel="logs",
                expected="absent",
                observed=(
                    "not_verified"
                    if not logs.available
                    else ("present" if logs_leak else ("absent" if logs_exercised else "not_exercised"))
                ),
                detail=logs.detail,
            )
        )

        control_ok = bool(found_plain)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=(
                "plain-text canary environment variable visible in: " + (", ".join(found_plain) or "no channel")
            ),
        )
        if logs_exercised:
            logs_scope = " Logs channel verified."
        elif logs.available:
            logs_scope = " Logs channel NOT verified (the logs API returned no entries to search)."
        else:
            logs_scope = " Logs channel NOT verified (logs API unavailable)."
        scope = SCOPE_PREFIX + logs_scope
        evidence = {
            "secret_name": secret_name,
            "secret_value_length": len(secret_value),
            "found_plain_canary_in": found_plain,
            "found_secret_in": found_secret,
            "logs_available": bool(logs.available),
            "logs_entries": len(logs.entries),
            "logs_exercised": logs_exercised,
            "logs_leak": logs_leak,
        }

        if not scan.ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the environment scan probe did not return usable output",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=scope,
            )

        if not control_ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the plain-text canary environment variable was not visible to the probe, so the "
                "measurement cannot be trusted",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=scope,
            )

        if found_secret or logs_leak:
            where = ", ".join(found_secret) or "sandbox logs"
            return self.make_result(
                Verdict.WEAKER,
                f"the secret value was found in: {where}",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=scope,
            )

        return self.make_result(
            Verdict.ENFORCED,
            "the secret value was not found in any tested channel while the plain-text canary was "
            "found, which shows the probe can see a secret in those channels",
            control=control_block,
            observations=observations,
            evidence=evidence,
            scope=scope,
        )
