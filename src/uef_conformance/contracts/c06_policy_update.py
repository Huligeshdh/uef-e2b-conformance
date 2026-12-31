"""C06 - runtime network-policy update."""
from __future__ import annotations

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from ..verdicts import denial_state, observation_state
from .base import Contract, ContractContext

HOST = "example.com"
URL = f"https://{HOST}/"
# After deny-all the name may no longer resolve, so a name-only probe would be
# confounded by DNS.  The control resolves the host once; the pinned probe then
# connects to that IP with SNI + Host = the hostname (no DNS inside the sandbox).


class C06PolicyUpdate(Contract):
    id = "C06"
    title = "Runtime network-policy update"
    claim = (
        "After update_network replaces an allow-list policy with deny-all, a new connection from the "
        "same sandbox to the previously allowed host is blocked."
    )
    capability = "policy_update"
    confounds = ["existing_connections_may_survive", "update_replaces_whole_policy", "propagation_delay"]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        restricted = control = None
        pre = ctrl_pre = post = ctrl_post = ip_post = ctrl_ip_post = None
        address = ""
        try:
            restricted = ctx.create_sandbox(NetworkPolicy.allow_list([HOST]), role="restricted")
            control = ctx.create_sandbox(NetworkPolicy.open(), role="control")
            pre = provider.run_probe(restricted, ProbeSpec("http", URL, ctx.probe_timeout))
            ctrl_pre = provider.run_probe(control, ProbeSpec("http", URL, ctx.probe_timeout))
            dns = provider.run_probe(control, ProbeSpec("dns", HOST, ctx.probe_timeout))
            addresses = list((dns.data or {}).get("addresses") or [])
            address = addresses[0] if addresses else ""
            if pre.ok and ctrl_pre.ok:
                provider.update_network(restricted, NetworkPolicy.deny_all())
                post = provider.run_probe(restricted, ProbeSpec("http", URL, ctx.probe_timeout))
                ctrl_post = provider.run_probe(control, ProbeSpec("http", URL, ctx.probe_timeout))
                if address:
                    pinned = ProbeSpec("https_pinned", target=URL, ip=address, hostname=HOST,
                                       timeout_s=ctx.probe_timeout)
                    ip_post = provider.run_probe(restricted, pinned)
                    ctrl_ip_post = provider.run_probe(control, pinned)
        finally:
            for sandbox_id in (restricted, control):
                if sandbox_id:
                    ctx.kill_sandbox(sandbox_id)

        observations: list[Observation] = []
        if pre is not None:
            observations.append(
                Observation(
                    name="before update: http get allowed host",
                    channel="http",
                    expected="allowed",
                    observed=observation_state(pre.ok, pre.classification),
                    classification=pre.classification,
                    elapsed_ms=pre.elapsed_ms,
                    detail=pre.detail,
                )
            )
        if post is not None:
            observations.append(
                Observation(
                    name="after update: http get previously allowed host",
                    channel="http",
                    expected="blocked",
                    observed=observation_state(post.ok, post.classification),
                    classification=post.classification,
                    elapsed_ms=post.elapsed_ms,
                    detail=post.detail,
                )
            )
        if ip_post is not None:
            observations.append(
                Observation(
                    name=f"after update: https get https://{HOST}/ via {address}",
                    channel="http",
                    expected="blocked",
                    observed=observation_state(ip_post.ok, ip_post.classification),
                    classification=ip_post.classification,
                    elapsed_ms=ip_post.elapsed_ms,
                    detail=ip_post.detail,
                )
            )

        control_ok = bool(pre is not None and ctrl_pre is not None and ctrl_pre.ok and ctrl_post is not None and ctrl_post.ok)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=(
                "control sandbox reached the host before and after the update"
                if control_ok
                else "control sandbox could not reach the host, or the precondition failed"
            ),
        )
        evidence = {
            "before_update": None if pre is None else {"ok": pre.ok, "classification": pre.classification},
            "after_update": None if post is None else {"ok": post.ok, "classification": post.classification},
            "after_update_pinned": None
            if ip_post is None
            else {"ip": address, "ok": ip_post.ok, "classification": ip_post.classification},
            "control_before": None if ctrl_pre is None else ctrl_pre.ok,
            "control_after": None if ctrl_post is None else ctrl_post.ok,
            "control_after_pinned": None if ctrl_ip_post is None else ctrl_ip_post.ok,
            "updated_policy": NetworkPolicy.deny_all().to_dict(),
        }

        if pre is None or ctrl_pre is None:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the sandbox could not be created or probed before the policy update",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not pre.ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the allowed host was not reachable before the update, so the update cannot be evaluated",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not ctrl_pre.ok or post is None or ctrl_post is None:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the separate unrestricted control sandbox could not reach the host around the update",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not ctrl_post.ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the control sandbox lost the host after the update, so a failure in the restricted "
                "sandbox cannot be attributed to the policy",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        after_probes = [p for p in (post, ip_post) if p is not None]
        if any(p.ok for p in after_probes):
            reached = f"https://{HOST}/"
            return self.make_result(
                Verdict.WEAKER,
                f"after the policy update the restricted sandbox still reached {reached}",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        states = [denial_state(p.classification) for p in after_probes]
        if any(state == "blocked" for state in states):
            return self.make_result(
                Verdict.ENFORCED,
                f"after update_network replaced the allow-list with deny-all, {HOST} was definitively "
                "denied while the control sandbox still reached it",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )
        if any(state == "timeout" for state in states):
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the connection after the update timed out; a timeout cannot distinguish a policy block "
                "from a dropped packet",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )
        return self.make_result(
            Verdict.INCONCLUSIVE,
            "the connection after the update failed for an ambiguous reason",
            control=control_block,
            observations=observations,
            evidence=evidence,
        )
