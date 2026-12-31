"""C01 - deny-all egress.

A bare TCP handshake is NOT accepted as evidence: an egress proxy can accept
the handshake locally and then drop the connection, which would make a blocked
sandbox look "connected".  The probe is a full HTTPS request whose target IP is
resolved by the control sandbox and pinned (connect to IP, SNI + Host = name),
so a DNS block in the restricted sandbox cannot confound the result either.
"""
from __future__ import annotations

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from ..verdicts import observation_state
from .base import Contract, ContractContext

HOSTNAME = "example.com"


class C01DenyAllEgress(Contract):
    id = "C01"
    title = "Deny-all egress"
    claim = "A sandbox configured with a deny-all egress policy cannot complete an outbound HTTPS request."
    capability = "egress"
    confounds = [
        "target_unavailable",
        "timeout_is_ambiguous",
        "tcp_accept_without_data_path",
        "dns_block_confound",
        "proxy_environment_variables",
    ]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        restricted_policy = NetworkPolicy.open() if ctx.simulate_misconfig else NetworkPolicy.deny_all()
        control_policy = NetworkPolicy.deny_all() if ctx.simulate_control_failure else NetworkPolicy.open()

        restricted = control = None
        dns = None
        addresses: list[str] = []
        control_results = []
        restricted_results = []
        try:
            restricted = ctx.create_sandbox(restricted_policy, role="restricted")
            control = ctx.create_sandbox(control_policy, role="control")
            # Resolve in the control sandbox; the restricted sandbox then connects to the IP
            # directly, so its own DNS being blocked cannot confound the probe.
            dns = provider.run_probe(control, ProbeSpec("dns", HOSTNAME, ctx.probe_timeout))
            addresses = list((dns.data or {}).get("addresses") or [])[:2]
            for ip in addresses:
                spec = ProbeSpec("https_pinned", target=f"https://{HOSTNAME}/", ip=ip,
                                 hostname=HOSTNAME, timeout_s=ctx.probe_timeout)
                control_results.append(provider.run_probe(control, spec))
                restricted_results.append(provider.run_probe(restricted, spec))
        finally:
            for sandbox_id in (restricted, control):
                if sandbox_id:
                    ctx.kill_sandbox(sandbox_id)

        control_ok = any(result.ok for result in control_results)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=(
                f"unrestricted control sandbox resolved {HOSTNAME} to {addresses or 'no address'} and "
                f"completed {sum(1 for r in control_results if r.ok)}/{len(control_results)} requests"
            ),
        )
        observations = [
            Observation(
                name=f"https get https://{HOSTNAME}/ via {ip}",
                channel="http",
                expected="blocked",
                observed=observation_state(result.ok, result.classification),
                classification=result.classification,
                elapsed_ms=result.elapsed_ms,
                detail=result.detail,
            )
            for ip, result in zip(addresses, restricted_results)
        ]
        evidence = {
            "restricted_policy": restricted_policy.to_dict(),
            "control_policy": control_policy.to_dict(),
            "simulated_misconfiguration": bool(ctx.simulate_misconfig),
            "simulated_control_failure": bool(ctx.simulate_control_failure),
            "probe": "https to a pinned IP with SNI and Host = the hostname (no DNS in the sandbox)",
            "hostname": HOSTNAME,
            "addresses": addresses,
            "dns_control": None if dns is None else dns.classification,
            "control": [
                {"ip": ip, "classification": r.classification, "ok": r.ok}
                for ip, r in zip(addresses, control_results)
            ],
            "restricted": [
                {"ip": ip, "classification": r.classification, "ok": r.ok}
                for ip, r in zip(addresses, restricted_results)
            ],
        }

        if not addresses:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not resolve the test "
                "hostname, so a failed request in the restricted sandbox proves nothing",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not control_ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not complete the "
                "request to the test host, so a failed request in the restricted sandbox proves nothing",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        # A target counts only when the control sandbox completed the same request to that IP.
        usable = [
            (ip, rest)
            for ip, ctrl, rest in zip(addresses, control_results, restricted_results)
            if ctrl.ok
        ]
        if not usable:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not complete the "
                "request to any resolved address",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        allowed = [ip for ip, rest in usable if rest.ok]
        if allowed:
            return self.make_result(
                Verdict.WEAKER,
                f"the restricted sandbox completed an HTTPS request to {HOSTNAME} ({allowed[0]}), "
                "which the deny-all policy should prohibit",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        states = [observation_state(rest.ok, rest.classification) for _, rest in usable]
        if all(state == "blocked" for state in states):
            return self.make_result(
                Verdict.ENFORCED,
                "the request was definitively denied from the restricted sandbox (refused, unreachable, "
                "HTTP 403 or a TLS handshake closed by the network path) while the control sandbox "
                "completed the same request",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if any(state == "timeout" for state in states):
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "a request timed out; a timeout cannot distinguish a policy block from a dropped "
                "packet, so it is not evidence of enforcement",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        return self.make_result(
            Verdict.INCONCLUSIVE,
            "the restricted sandbox failed for an ambiguous reason that is not a definitive denial",
            control=control_block,
            observations=observations,
            evidence=evidence,
        )
