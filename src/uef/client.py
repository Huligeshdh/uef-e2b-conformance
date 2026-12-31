"""The UEF Python SDK client.

    from uef import UEF

    uef = UEF(api_key="...")          # or UEF(fake="enforced") for offline mode
    report = await uef.run(["C01", "C02"])
    print(report.verdict)

The client is a thin wrapper around the same contract engine the CLI uses
(``uef_conformance``), so the SDK and the CLI cannot disagree.
"""
from __future__ import annotations

import asyncio
from typing import Optional, Sequence

from uef_conformance.contracts import ALL_CONTRACTS
from uef_conformance.provider.base import ProviderError
from uef_conformance.provider.fake import BEHAVIOURS, FakeProvider
from uef_conformance.redaction import Redactor
from uef_conformance.runner import resolve_contracts
from uef_conformance.runner import run as _run_engine

from .errors import UEFConfigError, UEFProviderError
from .report import Report

DEFAULT_FAKE_ECHO_A = "https://echo-a.uef.test/anything"
DEFAULT_FAKE_ECHO_B = "https://echo-b.uef.test/anything"


def list_contracts() -> list[dict]:
    """The contract catalogue: id, title, claim, capability, confounds, version."""
    return [
        {
            "id": c.id,
            "title": c.title,
            "claim": c.claim,
            "capability": c.capability,
            "confounds": list(c.confounds),
            "version": c.version,
        }
        for c in ALL_CONTRACTS
    ]


class UEF:
    """Run UEF conformance contracts against E2B (or the in-memory fake provider)."""

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        fake: Optional[str] = None,
        echo_host_a: Optional[str] = None,
        echo_host_b: Optional[str] = None,
        probe_timeout: float = 5.0,
        sandbox_timeout: int = 180,
        keep_sandboxes: bool = False,
        api_url: Optional[str] = None,
    ) -> None:
        if fake is not None and fake not in BEHAVIOURS:
            raise UEFConfigError(
                f"unknown fake behaviour {fake!r}; choose one of: {', '.join(BEHAVIOURS)}"
            )
        self._api_key = api_key
        self._fake = fake
        self._api_url = api_url
        self._echo_host_a = echo_host_a
        self._echo_host_b = echo_host_b
        self._probe_timeout = probe_timeout
        self._sandbox_timeout = sandbox_timeout
        self._keep_sandboxes = keep_sandboxes

    # -- public API --------------------------------------------------------

    async def run(
        self,
        contracts: Optional[Sequence[str]] = None,
        *,
        echo_host_a: Optional[str] = None,
        echo_host_b: Optional[str] = None,
    ) -> Report:
        """Run the selected contracts (all six when ``contracts`` is None)."""
        return await asyncio.to_thread(
            self.run_sync,
            contracts,
            echo_host_a=echo_host_a,
            echo_host_b=echo_host_b,
        )

    def run_sync(
        self,
        contracts: Optional[Sequence[str]] = None,
        *,
        echo_host_a: Optional[str] = None,
        echo_host_b: Optional[str] = None,
    ) -> Report:
        """Blocking variant of :meth:`run`."""
        provider = self._build_provider()
        selection = None if contracts is None else ",".join(contracts)
        try:
            contract_ids = resolve_contracts(selection)
        except ValueError as exc:
            raise UEFConfigError(str(exc)) from exc

        redactor = Redactor([self._api_key] if self._api_key else None)
        try:
            report = _run_engine(
                provider,
                contract_ids,
                redactor=redactor,
                echo_host_a=echo_host_a or self._echo_host_a,
                echo_host_b=echo_host_b or self._echo_host_b,
                probe_timeout=self._probe_timeout,
                sandbox_timeout=self._sandbox_timeout,
                keep_sandboxes=self._keep_sandboxes,
            )
        except ProviderError as exc:  # pragma: no cover - the engine maps these already
            raise UEFProviderError(exc.kind, exc.message) from exc
        return Report.from_dict(report.to_dict())

    # -- helpers -----------------------------------------------------------

    def _build_provider(self):
        if self._fake is not None:
            return FakeProvider(self._fake)
        from uef_conformance.provider.e2b import E2BProvider

        try:
            return E2BProvider(api_key=self._api_key, **({"api_url": self._api_url} if self._api_url else {}))
        except ProviderError as exc:
            raise UEFConfigError(exc.message) from exc
