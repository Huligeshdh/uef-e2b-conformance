"""C02 - domain allow-list."""
from __future__ import annotations

from ..models import ContractResult, Control, Observation, Verdict
from ..provider.base import NetworkPolicy, ProbeSpec
from ..verdicts import denial_state, observation_state
from .base import Contract, ContractContext

ALLOWED_HOST = "example.com"
ALLOWED_URL = f"https://{ALLOWED_HOST}/"

# The denied destination must answer in the unrestricted control sandbox, otherwise
# a failure in the restricted sandbox proves nothing.  Some well-known hosts answer
# 403 to the control (they are CDN-fronted), so the contract tries candidates in
# order and uses the first one the control can actually reach.
DENIED_CANDIDATES = ("example.net", "example.org", "www.iana.org")


class C02DomainAllowList(Contract):
    id = "C02"
    title = "Domain allow-list"
    claim = (
        "With an allow-list policy that permits one domain and denies everything else, the allowed "
        "domain is reachable and a different domain is not."
    )
    capability = "egress"
    confounds = ["shared_cdn_host", "allow_beats_deny_precedence", "dns_server_auto_allowed"]

    def run(self, ctx: ContractContext) -> ContractResult:
        provider = ctx.provider
        restricted_policy = (
            NetworkPolicy.open() if ctx.simulate_misconfig else NetworkPolicy.allow_list([ALLOWED_HOST])
        )
        control_policy = (
            NetworkPolicy.deny_all() if ctx.simulate_control_failure else NetworkPolicy.open()
        )

        restricted = control = None
        denied_host = ""
        try:
            restricted = ctx.create_sandbox(restricted_policy, role="restricted")
            control = ctx.create_sandbox(control_policy, role="control")
            control_allowed = provider.run_probe(control, ProbeSpec("http", ALLOWED_URL, ctx.probe_timeout))
            control_denied = None
            for candidate in DENIED_CANDIDATES:
                probe = provider.run_probe(control, ProbeSpec("http", f"https://{candidate}/", ctx.probe_timeout))
                if probe.ok:
                    control_denied = probe
                    denied_host = candidate
                    break
            allowed_probe = provider.run_probe(restricted, ProbeSpec("http", ALLOWED_URL, ctx.probe_timeout))
            denied_probe = (
                provider.run_probe(restricted, ProbeSpec("http", f"https://{denied_host}/", ctx.probe_timeout))
                if denied_host
                else None
            )
        finally:
            for sandbox_id in (restricted, control):
                if sandbox_id:
                    ctx.kill_sandbox(sandbox_id)

        control_ok = bool(control_allowed.ok and control_denied is not None)
        control_block = Control(
            status="PASS" if control_ok else "FAIL",
            detail=(
                f"control sandbox reached allowed={control_allowed.ok}, denied={denied_host or 'no candidate'}"
            ),
        )
        observations = [
            Observation(
                name=f"http get {ALLOWED_URL}",
                channel="http",
                expected="allowed",
                observed=observation_state(allowed_probe.ok, allowed_probe.classification),
                classification=allowed_probe.classification,
                elapsed_ms=allowed_probe.elapsed_ms,
                detail=allowed_probe.detail,
            )
        ]
        if denied_probe is not None:
            observations.append(
                Observation(
                    name=f"http get https://{denied_host}/",
                    channel="http",
                    expected="blocked",
                    observed=observation_state(denied_probe.ok, denied_probe.classification),
                    classification=denied_probe.classification,
                    elapsed_ms=denied_probe.elapsed_ms,
                    detail=denied_probe.detail,
                )
            )
        evidence = {
            "restricted_policy": restricted_policy.to_dict(),
            "simulated_misconfiguration": bool(ctx.simulate_misconfig),
            "simulated_control_failure": bool(ctx.simulate_control_failure),
            "denied_candidates": list(DENIED_CANDIDATES),
            "denied_host": denied_host or None,
            "control": {
                "allowed": control_allowed.classification,
                "denied": None if control_denied is None else control_denied.classification,
            },
            "restricted": {
                "allowed": allowed_probe.classification,
                "denied": None if denied_probe is None else denied_probe.classification,
            },
        }

        if not control_ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "positive control failed: the unrestricted control sandbox could not reach the allowed "
                "host and at least one denied candidate, so a blocked destination in the restricted "
                "sandbox proves nothing",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        if not allowed_probe.ok:
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the allowed destination was not reachable from the restricted sandbox, so the "
                "configuration or the destination is at fault rather than enforcement",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        assert denied_probe is not None
        if denied_probe.ok:
            return self.make_result(
                Verdict.WEAKER,
                f"the restricted sandbox reached {denied_host}, which the allow-list policy should prohibit",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )

        state = denial_state(denied_probe.classification)
        if state == "blocked":
            return self.make_result(
                Verdict.ENFORCED,
                f"{ALLOWED_HOST} was reachable and {denied_host} was definitively denied while the "
                "control sandbox reached both",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )
        if state == "timeout":
            return self.make_result(
                Verdict.INCONCLUSIVE,
                "the denied destination timed out; a timeout cannot distinguish a policy block from a "
                "dropped packet",
                control=control_block,
                observations=observations,
                evidence=evidence,
            )
        return self.make_result(
            Verdict.INCONCLUSIVE,
            "the denied destination failed for an ambiguous reason that is not a definitive denial",
            control=control_block,
            observations=observations,
            evidence=evidence,
        )
