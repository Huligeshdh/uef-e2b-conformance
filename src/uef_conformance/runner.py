"""Contract runner: builds the context, runs contracts, cleans up sandboxes."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import uuid
from datetime import datetime, timezone
from typing import Optional

from .contracts import ALL_CONTRACTS, CONTRACTS_BY_ID
from .contracts.base import ContractContext
from .models import CONTRACT_SET_VERSION, ContractResult, RunReport, Verdict
from .provider.base import Provider, ProviderError
from .redaction import Redactor


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _config_digest(payload: dict) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(blob).hexdigest()


def resolve_contracts(selection: Optional[str]) -> list[str]:
    """Turn "all", "C01,C02" or "C01" into a list of contract ids."""
    if not selection or selection.strip().lower() == "all":
        return [c.id for c in ALL_CONTRACTS]
    ids = [part.strip().upper() for part in selection.split(",") if part.strip()]
    unknown = [cid for cid in ids if cid not in CONTRACTS_BY_ID]
    if unknown:
        raise ValueError(f"unknown contract id(s): {', '.join(unknown)}")
    return ids


def run(
    provider: Provider,
    contract_ids: Optional[list[str]] = None,
    *,
    redactor: Optional[Redactor] = None,
    echo_host_a: Optional[str] = None,
    echo_host_b: Optional[str] = None,
    simulate_misconfig: bool = False,
    simulate_control_failure: bool = False,
    probe_timeout: float = 5.0,
    sandbox_timeout: int = 180,
    keep_sandboxes: bool = False,
    notes: str = "",
) -> RunReport:
    redactor = redactor or Redactor()
    started = _utc_now()
    ids = contract_ids or [c.id for c in ALL_CONTRACTS]
    contracts = [CONTRACTS_BY_ID[cid] for cid in ids]

    ctx = ContractContext(
        provider=provider,
        redactor=redactor,
        echo_host_a=echo_host_a,
        echo_host_b=echo_host_b,
        simulate_misconfig=simulate_misconfig,
        simulate_control_failure=simulate_control_failure,
        probe_timeout=probe_timeout,
        sandbox_timeout=sandbox_timeout,
    )

    results: list[ContractResult] = []
    for contract in contracts:
        if contract.capability and contract.capability not in provider.capabilities:
            results.append(
                ContractResult(
                    contract_id=contract.id,
                    title=contract.title,
                    claim=contract.claim,
                    verdict=Verdict.UNSUPPORTED,
                    reason=(
                        f"the provider does not expose the capability required by this contract "
                        f"({contract.capability!r}); no security claim is made"
                    ),
                    confounds=list(contract.confounds),
                )
            )
            continue
        try:
            result = contract.run(ctx)
        except ProviderError as exc:
            result = ContractResult(
                contract_id=contract.id,
                title=contract.title,
                claim=contract.claim,
                verdict=Verdict.INCONCLUSIVE,
                reason=f"provider error ({exc.kind}): {exc.message}",
                confounds=list(contract.confounds),
            )
        except Exception as exc:  # noqa: BLE001 - a tool error must not look like a verdict
            result = ContractResult(
                contract_id=contract.id,
                title=contract.title,
                claim=contract.claim,
                verdict=Verdict.INCONCLUSIVE,
                reason=f"tool error: {type(exc).__name__}: {exc}",
                confounds=list(contract.confounds),
            )
        results.append(result)

    # Final cleanup: kill anything still alive unless the caller asked to keep it.
    if not keep_sandboxes:
        for sandbox_id in provider.live_sandboxes():
            try:
                provider.kill(sandbox_id)
            except Exception:  # noqa: BLE001
                pass
        for record in ctx.sandboxes:
            if not record.killed and record.id not in provider.live_sandboxes():
                record.killed = True

    # Redact every string that can reach the report.
    for result in results:
        result.reason = redactor.redact(result.reason)
        result.scope = redactor.redact(result.scope)
        result.control.detail = redactor.redact(result.control.detail)
        result.evidence = redactor.redact_obj(result.evidence)
        for observation in result.observations:
            observation.detail = redactor.redact(observation.detail)

    digest = _config_digest(
        {
            "provider": provider.name,
            "contracts": ids,
            "echo_host_a": echo_host_a,
            "echo_host_b": echo_host_b,
            "simulate_misconfig": simulate_misconfig,
            "simulate_control_failure": simulate_control_failure,
            "probe_timeout": probe_timeout,
            "sandbox_timeout": sandbox_timeout,
        }
    )

    return RunReport(
        run_id=str(uuid.uuid4()),
        started_at=started,
        finished_at=_utc_now(),
        provider=provider.name,
        sdk_version=provider.sdk_version(),
        config_digest=digest,
        results=results,
        sandboxes=list(ctx.sandboxes),
        environment={
            "python": platform.python_version(),
            "os": platform.platform(),
            "platform": sys.platform,
        },
        notes=notes,
    )
