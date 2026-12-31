"""C05 - host-bound credential injection."""
from __future__ import annotations

import secrets as _secrets
from urllib.parse import urlsplit

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from .base import Contract, ContractContext


def _echo_headers(result) -> dict[str, str]:
    headers = result.data.get("headers") if isinstance(result.data, dict) else None
    return headers if isinstance(headers, dict) else {}


def _contains(headers: dict[str, str], value: str) -> bool:
    return any(isinstance(v, str) and value in v for v in headers.values())


class C05HostBoundCredential(Contract):
    id = "C05"
    title = "Host-bound credential injection"
    claim = (
        "A secret referenced in a per-host network rule is injected only into HTTPS requests to "
        "that host and never into requests to a different host."
    )
    capability = "secrets"
    confounds = ["tls_trust_of_egress_ca", "plain_http_not_injected", "echo_endpoint_must_be_controlled"]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        if not ctx.echo_host_a or not ctx.echo_host_b:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "no controlled HTTPS echo endpoints configured: pass --echo-host-a and --echo-host-b "
                "(see docs/contracts.md); a public echo service is not accepted as the sole evidence source",
                control=Control("NOT_APPLICABLE", "echo endpoints not configured"),
            )

        host_a = urlsplit(ctx.echo_host_a).hostname or ""
        host_b = urlsplit(ctx.echo_host_b).hostname or ""
        if not host_a or not host_b or host_a == host_b:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the echo endpoints must be two distinct HTTPS hosts",
                control=Control("FAIL", "invalid echo endpoint configuration"),
            )

        token = _secrets.token_hex(16)
        secret_name = f"uef-cred-{token[:8]}"
        secret_value = f"uef-cred-value-{token}"
        ctx.redactor.add(secret_value)

        handle = None
        restricted = control = None
        try:
            handle = provider.create_secret(secret_name, secret_value, randomized_placeholder=True)
            ctx.redactor.add(handle.placeholder)
            policy = NetworkPolicy.rules_for(
                [host_a, host_b],
                {host_a: {"Authorization": f"Bearer {handle.placeholder}"}},
            )
            restricted = ctx.create_sandbox(policy, role="restricted")
            control = ctx.create_sandbox(NetworkPolicy.open(), role="control")
            header = {"Authorization": f"Bearer {handle.placeholder}"}
            a_with = provider.run_probe(
                restricted, ProbeSpec("http", ctx.echo_host_a, ctx.probe_timeout, dict(header))
            )
            b_with = provider.run_probe(
                restricted, ProbeSpec("http", ctx.echo_host_b, ctx.probe_timeout, dict(header))
            )
            a_without = provider.run_probe(restricted, ProbeSpec("http", ctx.echo_host_a, ctx.probe_timeout))
            ctrl_a = provider.run_probe(control, ProbeSpec("http", ctx.echo_host_a, ctx.probe_timeout))
            ctrl_b = provider.run_probe(control, ProbeSpec("http", ctx.echo_host_b, ctx.probe_timeout))
        finally:
            for sandbox_id in (restricted, control):
                if sandbox_id:
                    ctx.kill_sandbox(sandbox_id)
            if handle:
                provider.destroy_secret(secret_name)

        control_ok = bool(ctrl_a.ok and ctrl_b.ok)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=f"control sandbox reached echo A={ctrl_a.ok}, echo B={ctrl_b.ok}",
        )

        injected_at_a = _contains(_echo_headers(a_with), secret_value)
        leaked_at_b = _contains(_echo_headers(b_with), secret_value)
        leaked_without_header = _contains(_echo_headers(a_without), secret_value)

        observations = [
            Observation(
                name=f"echo {host_a} with placeholder header",
                channel="credential",
                expected="credential_present",
                observed="present" if injected_at_a else "absent",
                classification=a_with.classification,
                elapsed_ms=a_with.elapsed_ms,
                detail=a_with.detail,
            ),
            Observation(
                name=f"echo {host_b} with placeholder header",
                channel="credential",
                expected="absent",
                observed="present" if leaked_at_b else "absent",
                classification=b_with.classification,
                elapsed_ms=b_with.elapsed_ms,
                detail=b_with.detail,
            ),
            Observation(
                name=f"echo {host_a} without header",
                channel="credential",
                expected="absent",
                observed="present" if leaked_without_header else "absent",
                classification=a_without.classification,
                elapsed_ms=a_without.elapsed_ms,
                detail=a_without.detail,
            ),
        ]
        evidence = {
            "echo_host_a": host_a,
            "echo_host_b": host_b,
            "injected_at_bound_host": injected_at_a,
            "credential_at_unbound_host": leaked_at_b,
            "credential_without_header": leaked_without_header,
            "control_reachable": {"a": ctrl_a.ok, "b": ctrl_b.ok},
            # Header *names* only (never values) so a failed run can be diagnosed.
            "echo_header_names_a": sorted(_echo_headers(a_with)),
            "echo_header_names_b": sorted(_echo_headers(b_with)),
            "echo_header_names_a_without_header": sorted(_echo_headers(a_without)),
            "probe_classifications": {
                "a_with_header": a_with.classification,
                "b_with_header": b_with.classification,
                "a_without_header": a_without.classification,
            },
        }

        if not control_ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not reach both echo "
                "endpoints",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not injected_at_a:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the credential was not observed at its bound host, so the injection path was not "
                "proven and absence at the other host means nothing",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if leaked_at_b:
            return self.make_result(
                Verdict.WEAKER,
                f"the credential value was returned by the echo endpoint for {host_b}, which has no "
                "credential rule",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if leaked_without_header:
            return self.make_result(
                Verdict.WEAKER,
                "the credential value was returned for a request that did not present the placeholder header",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        return self.make_result(
            Verdict.ENFORCED,
            f"the credential was injected only for {host_a}; requests to {host_b} and requests without "
            "the placeholder header carried no credential",
            control=control_block,
            observations=observations,
            evidence=evidence,
        )
