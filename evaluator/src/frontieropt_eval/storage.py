"""Atomic TOML and JSON checkpoint and artifact storage."""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any


def _toml_key(value: str) -> str:
    return value if re.fullmatch(r"[A-Za-z0-9_-]+", value) else json.dumps(value)


def _toml_inline(value: Any) -> str:
    """Serialize the small JSON-like data model used by evaluator artifacts."""

    if value is None:
        # TOML has no null literal. Empty strings are the canonical encoding
        # for nullable string fields such as ``supersedes``.
        return '""'
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        if any(item is None for item in value):
            raise ValueError("TOML arrays cannot contain null values")
        return "[" + ", ".join(_toml_inline(item) for item in value) + "]"
    if isinstance(value, dict):
        fields = [
            f"{_toml_key(str(key))} = {_toml_inline(item)}"
            for key, item in value.items()
        ]
        return "{" + ", ".join(fields) + "}"
    raise TypeError(f"unsupported TOML value: {value!r}")


def dump_toml(payload: dict[str, Any]) -> str:
    """Serialize a nested evaluator payload as valid TOML.

    Nested objects and arrays are emitted as inline TOML values. This keeps the
    writer deterministic and preserves the result payload without introducing
    another dependency just for TOML writing.
    """

    if not isinstance(payload, dict):
        raise TypeError("TOML documents must be objects")
    lines = [
        f"{_toml_key(str(key))} = {_toml_inline(value)}"
        for key, value in payload.items()
    ]
    return "\n".join(lines).rstrip() + "\n"


class JsonStore:
    """Write JSON atomically so a checkpoint is never half-written."""

    def save(self, path: Path, payload: Any) -> Path:
        path = path.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(
            prefix=f".{path.name}.",
            suffix=".tmp",
            dir=path.parent,
            text=True,
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_name, path)
        except BaseException:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise
        return path

    def load(self, path: Path) -> Any:
        return json.loads(path.resolve().read_text(encoding="utf-8"))


class TomlStore:
    """Write TOML atomically and read it with the standard-library parser."""

    def save(self, path: Path, payload: dict[str, Any]) -> Path:
        path = path.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(
            prefix=f".{path.name}.",
            suffix=".tmp",
            dir=path.parent,
            text=True,
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(dump_toml(payload))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_name, path)
        except BaseException:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise
        return path

    def load(self, path: Path) -> dict[str, Any]:
        import tomllib

        payload = tomllib.loads(path.resolve().read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError(f"TOML document must contain a table: {path}")
        return payload
