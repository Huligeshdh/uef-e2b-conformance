"""Signal-safe cleanup for sandboxes created during a run."""
from __future__ import annotations

import signal
from typing import Optional

from .provider.base import Provider


class CleanupGuard:
    """Kill all live sandboxes on SIGINT/SIGTERM as well as on normal exit."""

    def __init__(self, provider: Provider) -> None:
        self._provider = provider
        self._previous: Optional[dict] = None

    def install(self) -> None:
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                self._previous = self._previous or {}
                self._previous[sig] = signal.getsignal(sig)
                signal.signal(sig, self._handler)
            except (ValueError, OSError):  # pragma: no cover - non-main thread
                pass

    def uninstall(self) -> None:
        if not self._previous:
            return
        for sig, handler in self._previous.items():
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError):  # pragma: no cover
                pass
        self._previous = None

    def _handler(self, signum, frame) -> None:  # noqa: ANN001
        self.kill_all()
        raise SystemExit(130)

    def kill_all(self) -> None:
        for sandbox_id in list(self._provider.live_sandboxes()):
            try:
                self._provider.kill(sandbox_id)
            except Exception:  # noqa: BLE001
                pass
