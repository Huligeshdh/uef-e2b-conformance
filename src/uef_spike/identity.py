"""Runner identity: Ed25519 signing key, environment fingerprint, oracle implementation hash."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import platform
import socket
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

import uef_conformance

from .canonical import canonical_bytes, sha256_hex

KEY_ALGORITHM = "ed25519"


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _unb64(text: str) -> bytes:
    return base64.b64decode(text.encode("ascii"))


def key_id(public_key: bytes) -> str:
    return "sha256:" + hashlib.sha256(public_key).hexdigest()


@dataclass
class RunnerIdentity:
    """A runner's operator identity and its Ed25519 signing key.

    The private key is a 32-byte Ed25519 seed kept as base64 in the identity file. It is a
    per-runner secret: never commit it, never share it between runners (the comparison engine
    requires distinct keys for an independent reproduction).
    """

    runner_id: str
    operator: str
    private_key: str
    public_key: str

    @classmethod
    def generate(cls, runner_id: str, operator: str) -> "RunnerIdentity":
        key = Ed25519PrivateKey.generate()
        seed = key.private_bytes_raw()
        pub = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        return cls(runner_id=runner_id, operator=operator, private_key=_b64(seed), public_key=_b64(pub))

    def private_key_obj(self) -> Ed25519PrivateKey:
        return Ed25519PrivateKey.from_private_bytes(_unb64(self.private_key))

    def public_key_bytes(self) -> bytes:
        return _unb64(self.public_key)

    def key_id(self) -> str:
        return key_id(self.public_key_bytes())

    def to_dict(self) -> dict[str, Any]:
        return {
            "runner_id": self.runner_id,
            "operator": self.operator,
            "algorithm": KEY_ALGORITHM,
            "private_key": self.private_key,
            "public_key": self.public_key,
            "key_id": self.key_id(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RunnerIdentity":
        return cls(
            runner_id=str(data["runner_id"]),
            operator=str(data["operator"]),
            private_key=str(data["private_key"]),
            public_key=str(data["public_key"]),
        )

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")
        try:
            os.chmod(target, 0o600)
        except OSError:  # pragma: no cover - Windows
            pass
        return target

    @classmethod
    def load(cls, path: str | Path) -> "RunnerIdentity":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def _machine_id() -> str:
    for candidate in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            value = Path(candidate).read_text(encoding="utf-8").strip()
            if value:
                return value
        except OSError:
            continue
    return "unknown"


def environment_fingerprint() -> dict[str, str]:
    """Facts about the machine that ran the suite (used for the independence check)."""
    return {
        "hostname": socket.gethostname(),
        "machine_id": _machine_id(),
        "os": platform.platform(),
        "python": platform.python_version(),
    }


def environment_digest(environment: dict[str, Any]) -> str:
    return "sha256:" + sha256_hex(environment)


def oracle_fingerprint() -> dict[str, str]:
    """The oracle (the contract engine) and a hash of its implementation (its lineage)."""
    package_dir = Path(uef_conformance.__file__).resolve().parent
    files: list[list[str]] = []
    for path in sorted(package_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        files.append([path.relative_to(package_dir).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()])
    return {
        "name": "uef-conformance",
        "version": getattr(uef_conformance, "__version__", "unknown"),
        "implementation_sha256": "sha256:" + hashlib.sha256(canonical_bytes(files)).hexdigest(),
    }
