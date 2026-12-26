"""Portable immutable model/configuration resources and integrity checks."""

from __future__ import annotations
import hashlib
import json
from pathlib import Path

RESOURCE_ROOT = Path(__file__).resolve().parent / "_resources"


def read(path: str | Path) -> dict:
    """Read an explicit JSON file without searching a private checkout."""
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path: str | Path) -> str:
    """Return the SHA-256 of file bytes."""
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def config():
    """Construct the exact native trajectory dataclass from its frozen payload."""
    from .cloud.geometry import DemoConfig

    return DemoConfig(**read(RESOURCE_ROOT / "configuration.json")["uav"])


def verify_resources() -> dict:
    """Fail closed if any distributed scientific input/model has changed."""
    manifest = read(RESOURCE_ROOT / "manifest.json")
    for relative, expected in manifest["files"].items():
        path = (RESOURCE_ROOT / relative).resolve()
        if not path.is_relative_to(RESOURCE_ROOT) or not path.is_file() or sha(path) != expected:
            raise ValueError(f"Frozen resource identity mismatch: {relative}")
    return manifest
