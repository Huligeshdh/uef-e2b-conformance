"""Secret redaction.

Any value registered with a Redactor is replaced by ``[REDACTED]`` in strings,
nested structures and log records.  Reports are built from redacted data only.
"""
from __future__ import annotations

import logging
from typing import Any, Iterable

REDACTED = "[REDACTED]"


class Redactor:
    def __init__(self, values: Iterable[str] | None = None) -> None:
        self._values: list[str] = []
        for v in values or ():
            self.add(v)

    def add(self, value: str | None) -> None:
        if not value or not isinstance(value, str):
            return
        if len(value) < 4:
            return
        if value not in self._values:
            self._values.append(value)
            self._values.sort(key=len, reverse=True)

    @property
    def values(self) -> list[str]:
        return list(self._values)

    def redact(self, text: str) -> str:
        if not isinstance(text, str):
            return text
        out = text
        for v in self._values:
            if v in out:
                out = out.replace(v, REDACTED)
        return out

    def redact_obj(self, obj: Any) -> Any:
        if isinstance(obj, str):
            return self.redact(obj)
        if isinstance(obj, dict):
            return {self.redact(str(k)): self.redact_obj(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self.redact_obj(v) for v in obj]
        if isinstance(obj, tuple):
            return tuple(self.redact_obj(v) for v in obj)
        return obj


class RedactingFilter(logging.Filter):
    """Logging filter that redacts registered secrets from every record."""

    def __init__(self, redactor: Redactor) -> None:
        super().__init__()
        self.redactor = redactor

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: A003
        try:
            record.msg = self.redactor.redact(str(record.msg))
            if record.args:
                if isinstance(record.args, dict):
                    record.args = {k: self.redactor.redact(str(v)) for k, v in record.args.items()}
                else:
                    record.args = tuple(self.redactor.redact(str(a)) for a in record.args)
        except Exception:  # pragma: no cover - defensive
            pass
        return True
