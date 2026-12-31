"""Exceptions raised by the UEF Python SDK."""
from __future__ import annotations


class UEFError(Exception):
    """Base class for every error raised by the UEF SDK."""


class UEFConfigError(UEFError):
    """Invalid configuration: unknown contract, unknown fake behaviour, missing API key."""


class UEFProviderError(UEFError):
    """The provider failed (rate limit, 5xx, timeout, auth...)."""

    def __init__(self, kind: str, message: str) -> None:
        super().__init__(message)
        self.kind = kind
        self.message = message
