"""Local JSON Schema validation for the core evaluator contracts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, RefResolver


class SchemaValidationError(ValueError):
    """Raised when a payload does not satisfy a named local schema."""


class SchemaRegistry:
    """Load local schemas and validate payloads without network resolution."""

    def __init__(self, schema_dir: Path) -> None:
        self.schema_dir = schema_dir.resolve()
        self._schemas: dict[str, dict[str, Any]] = {}

    def schema(self, name: str) -> dict[str, Any]:
        if name not in self._schemas:
            path = self.schema_dir / name
            if not path.is_file():
                raise FileNotFoundError(f"schema not found: {path}")
            self._schemas[name] = json.loads(path.read_text(encoding="utf-8"))
        return self._schemas[name]

    def validate(self, name: str, payload: Any) -> None:
        schema = self.schema(name)
        store = {
            path.resolve().as_uri(): self.schema(path.name)
            for path in self.schema_dir.glob("*.json")
        }
        resolver = RefResolver(
            (self.schema_dir / name).resolve().as_uri(),
            schema,
            store=store,
        )
        validator = Draft202012Validator(schema, resolver=resolver)
        errors = sorted(validator.iter_errors(payload), key=lambda error: list(error.absolute_path))
        if errors:
            error = errors[0]
            path = ".".join(str(part) for part in error.absolute_path) or "<root>"
            raise SchemaValidationError(f"{name} at {path}: {error.message}")

    def validate_file(self, name: str, payload_path: Path) -> None:
        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        self.validate(name, payload)
