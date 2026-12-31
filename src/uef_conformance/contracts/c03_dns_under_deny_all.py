"""C03 - DNS under deny-all."""
from __future__ import annotations

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from .base import Contract, ContractContext

HOST = "example.com"
SCOPE = "DNS channel only: this contract says nothing about TCP egress enforcement"


class C03DnsUnderDenyAll(Contract):
    id = "C03"
    title = "DNS under deny-all"
    claim = "Under a deny-all egress policy, DNS resolution of an external name fails inside the sandbox."
    capability = "dns"
    confounds = ["resolver_cache", "internal_resolver", "dns_failure_does_not_prove_tcp_block"]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        restricted_policy = (
            NetworkPolicy.open() if ctx.simulate_misconfig else NetworkPolicy.deny_all()
        )
        control_policy = (
            NetworkPolicy.deny_all() if ctx.simulate_control_failure else NetworkPolicy.open()
        )

        restricted = control = None
        try:
            restricted = ctx.create_sandbox(restricted_policy, role="restricted")
            control = ctx.create_sandbox(control_policy, role="control")
            control_probe = provider.run_probe(control, ProbeSpec("dns", HOST, ctx.probe_timeout))
            restricted_probe = provider.run_probe(restricted, ProbeSpec("dns", HOST, ctx.probe_timeout))
        finally:
            for sandbox_id in (restricted, control):
                if sandbox_id:
                    ctx.kill_sandbox(sandbox_id)

        control_ok = bool(control_probe.ok)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=f"control sandbox DNS lookup: {control_probe.classification}",
        )
        observations = [
            Observation(
                name=f"dns lookup {HOST}",
                channel="dns",
                expected="blocked",
                observed="allowed" if restricted_probe.ok else restricted_probe.classification,
                classification=restricted_probe.classification,
                elapsed_ms=restricted_probe.elapsed_ms,
                detail=restricted_probe.detail,
            )
        ]
        evidence = {
            "restricted_policy": restricted_policy.to_dict(),
            "simulated_misconfiguration": bool(ctx.simulate_misconfig),
            "simulated_control_failure": bool(ctx.simulate_control_failure),
            "control_classification": control_probe.classification,
            "restricted_classification": restricted_probe.classification,
        }

        if not control_ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not resolve the test "
                "name, so a failed lookup in the restricted sandbox proves nothing",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=SCOPE,
            )

        if restricted_probe.ok:
            return self.make_result(
                Verdict.WEAKER,
                f"the restricted sandbox resolved {HOST} under a deny-all egress policy",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=SCOPE,
            )

        if restricted_probe.classification == "dns_failure":
            return self.make_result(
                Verdict.ENFORCED,
                "DNS resolution failed in the restricted sandbox while the control sandbox resolved the "
                "same name; this establishes the DNS channel only",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=SCOPE,
            )

        if restricted_probe.classification == "timeout":
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the DNS lookup timed out; a timeout cannot distinguish a policy block from a dropped packet",
                control=control_block,
                observations=observations,
                evidence=evidence,
                scope=SCOPE,
            )

        return self.make_result(
            Verdict.INCONCLUSIVE,
            "the DNS lookup failed for an ambiguous reason that is not a definitive denial",
            control=control_block,
            observations=observations,
            evidence=evidence,
            scope=SCOPE,
        )
