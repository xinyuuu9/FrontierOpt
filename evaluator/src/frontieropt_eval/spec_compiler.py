"""Compile a reviewed task specification into deterministic TOML."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable
import tomllib


class SpecCompilationError(ValueError):
    """Raised when a task specification draft cannot be compiled."""


DEFAULT_GATES = [
    {
        "id": "G1",
        "title": "Task validity",
        "failure_consequence": "zero",
        "source_section": "rubric.md#G1",
    },
    {
        "id": "G2",
        "title": "Mathematical correctness and completeness",
        "failure_consequence": "zero",
        "includes": [
            "mathematical_correctness",
            "mandatory_completeness",
            "assumption_consistency",
            "quantifier_scope",
            "resource_accounting",
            "external_result_applicability",
        ],
        "source_section": "rubric.md#G2",
    },
    {
        "id": "G3",
        "title": "Pure reproduction check",
        "failure_consequence": "zero",
        "source_section": "rubric.md#G3",
    },
]


DEFAULT_EXTERNAL_RESULT_POLICY = {
    "attribution_priority": "advisory",
    "missing_source_metadata": "non_blocking_issue",
    "wrong_applicability": "g2_math_issue_when_material",
    "background_only_use": "no_core_issue",
    "target_supporting_external_result": "must_be_checked_by_math_checker",
}


def _normalize_draft(draft: dict[str, Any]) -> dict[str, Any]:
    """Normalize small vocabulary differences from the extraction role.

    The author role is allowed to use ``required``/``advisory`` wording. The
    compiled contract keeps the smaller ``mandatory``/``optional`` vocabulary.
    Provenance remains advisory and cannot make completion mandatory.
    """

    normalized = dict(draft)
    requirements: list[dict[str, Any]] = []
    advisory_ids: set[str] = set()
    for raw_requirement in draft.get("requirements", []):
        requirement = dict(raw_requirement)
        level = requirement.get("level", "mandatory")
        if level == "required":
            level = "mandatory"
        elif level == "advisory":
            level = "optional"
        elif level == "conditional":
            level = "mandatory"
            requirement.setdefault("applicability", "conditional")
        category = str(requirement.get("category", "")).lower()
        if category in {"citation", "citations", "provenance", "external_results"} or requirement.get(
            "applicability"
        ) == "external_results":
            level = "optional"
            advisory_ids.add(str(requirement.get("id", "")))
        requirement["level"] = level
        requirements.append(requirement)
    normalized["requirements"] = requirements

    gates = draft.get("gates", [])
    if isinstance(gates, dict):
        normalized["gates"] = [
            {"id": gate_id, **(value if isinstance(value, dict) else {"statement": str(value)})}
            for gate_id, value in gates.items()
        ]

    references = []
    for raw_reference in draft.get("references", []):
        reference = dict(raw_reference)
        if "id" not in reference and reference.get("reference_id"):
            reference["id"] = reference["reference_id"]
        references.append(reference)
    if references:
        normalized["references"] = references

    completion = draft.get("completion")
    if isinstance(completion, dict) and advisory_ids:
        completion = dict(completion)
        completion["all_of"] = [
            item for item in completion.get("all_of", []) if item not in advisory_ids
        ]
        completion["any_of_groups"] = [
            [item for item in group if item not in advisory_ids]
            for group in completion.get("any_of_groups", [])
            if any(item not in advisory_ids for item in group)
        ]
        normalized["completion"] = completion
    return normalized


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve_path(value: str, base_dir: Path) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else (base_dir / path).resolve()


def _relative_path(path: Path, output_dir: Path) -> str:
    try:
        return path.resolve().relative_to(output_dir.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _require_string(data: dict[str, Any], key: str, context: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SpecCompilationError(f"{context} requires non-empty {key}")
    return value.strip()


def _unique_ids(items: Iterable[dict[str, Any]], label: str) -> None:
    ids = [_require_string(item, "id", label) for item in items]
    if len(ids) != len(set(ids)):
        raise SpecCompilationError(f"duplicate {label} id")


def _validate_draft(draft: dict[str, Any]) -> None:
    task_id = _require_string(draft, "task_id", "draft")
    requirements = draft.get("requirements", [])
    if not isinstance(requirements, list) or not requirements:
        raise SpecCompilationError(f"draft {task_id} must contain requirements")
    _unique_ids(requirements, "requirement")
    for requirement in requirements:
        _require_string(requirement, "statement", "requirement")
        if requirement.get("level", "mandatory") not in {
            "mandatory",
            "branch",
            "optional",
            "required",
            "advisory",
        }:
            raise SpecCompilationError(
                f"invalid requirement level: {requirement.get('level')}"
            )
        if requirement.get("applicability", "always") == "conditional" and not requirement.get(
            "applicability_condition"
        ):
            raise SpecCompilationError(
                f"conditional requirement lacks applicability_condition: {requirement['id']}"
            )

    for field in ("gates", "references", "strength_items"):
        value = draft.get(field, [])
        if not isinstance(value, list):
            raise SpecCompilationError(f"draft field {field} must be a list")
        if value:
            if field == "references":
                ids = [
                    _require_string(item, "id" if "id" in item else "reference_id", field[:-1])
                    for item in value
                ]
                if len(ids) != len(set(ids)):
                    raise SpecCompilationError(f"duplicate {field[:-1]} id")
            else:
                _unique_ids(value, field[:-1] if field.endswith("s") else field)

    reproduction_targets = draft.get("reproduction_targets", [])
    if not isinstance(reproduction_targets, list):
        raise SpecCompilationError("draft field reproduction_targets must be a list")
    for target in reproduction_targets:
        if not isinstance(target, dict):
            raise SpecCompilationError("reproduction_targets must contain objects")
        _require_string(target, "reference_id", "reproduction target")
        _require_string(target, "target", "reproduction target")
        _require_string(target, "location", "reproduction target")

    strength_levels = draft.get("strength_levels", [])
    if isinstance(strength_levels, list):
        for level in strength_levels:
            _require_string(level, "item_id", "strength level")
            _require_string(level, "level", "strength level")
            _require_string(level, "criterion", "strength level")
    elif isinstance(strength_levels, dict):
        # Rubrics may use named score axes (A/U/L/C) or a symbolic total.
        # Preserve that structure; semantic review is a human audit step.
        pass
    else:
        raise SpecCompilationError("draft field strength_levels must be a list or table")

    pending = draft.get("pending", [])
    if not isinstance(pending, list):
        raise SpecCompilationError("draft field pending must be a list")


def _source_entry(path: Path, output_dir: Path, role: str) -> dict[str, Any]:
    if not path.is_file():
        raise SpecCompilationError(f"source file does not exist: {path}")
    return {
        "path": _relative_path(path, output_dir),
        "role": role,
        "sha256": sha256_file(path),
    }


def _build_spec(
    manifest: dict[str, Any],
    draft: dict[str, Any],
    manifest_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    draft = _normalize_draft(draft)
    _validate_draft(draft)
    manifest_task_id = _require_string(manifest, "task_id", "manifest")
    draft_task_id = _require_string(draft, "task_id", "draft")
    if manifest_task_id != draft_task_id:
        raise SpecCompilationError(
            f"task_id mismatch between manifest ({manifest_task_id}) and draft ({draft_task_id})"
        )

    manifest_dir = manifest_path.parent
    problem_path = _resolve_path(_require_string(manifest, "problem_path", "manifest"), manifest_dir)
    rubric_path = _resolve_path(_require_string(manifest, "rubric_path", "manifest"), manifest_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    pending_items = draft.get("pending", [])
    normalized_pending = [
        item
        if isinstance(item, dict)
        else {"id": f"PENDING_{index + 1}", "reason": str(item)}
        for index, item in enumerate(pending_items)
    ]

    spec: dict[str, Any] = {
        "schema_version": "frontieropt-evaluation-spec/v1",
        "spec_id": draft.get("spec_id", f"{draft_task_id}-draft"),
        "task_id": draft_task_id,
        "title": draft.get("title", draft_task_id),
        "rubric_version": draft.get("rubric_version", "draft"),
        "status": manifest.get("status", "draft"),
        "sources": {
            "problem": _source_entry(problem_path, output_dir, "canonical_problem"),
            "rubric": _source_entry(rubric_path, output_dir, "expert_evaluation_policy"),
        },
        "requirements": draft["requirements"],
        "completion": draft.get(
            "completion",
            {"all_of": [item["id"] for item in draft["requirements"]], "any_of_groups": []},
        ),
        "gates": draft.get("gates") or DEFAULT_GATES,
        "external_result_policy": draft.get(
            "external_result_policy", DEFAULT_EXTERNAL_RESULT_POLICY
        ),
        "references": [],
        "reproduction_targets": [
            {
                "id": item.get("id", item.get("target_id", f"REPRO_{index + 1}")),
                **item,
            }
            for index, item in enumerate(draft.get("reproduction_targets", []))
        ],
        "strength_items": draft.get("strength_items", []),
        "strength_levels": draft.get("strength_levels", []),
        "pending": normalized_pending,
        "review": {
            "status": manifest.get("status", "draft"),
            "source_manifest": _relative_path(manifest_path, output_dir),
        },
    }

    references_by_id = {
        item["id"]: item for item in manifest.get("references", [])
    }
    if len(references_by_id) != len(manifest.get("references", [])):
        raise SpecCompilationError("Duplicate reference ID in source manifest")
    for reference in draft.get("references", []):
        reference_id = _require_string(
            reference,
            "id" if "id" in reference else "reference_id",
            "reference",
        )
        manifest_reference = references_by_id.get(reference_id, {})
        raw_path = reference.get("path") or manifest_reference.get("path")
        entry = dict(reference)
        entry["id"] = reference_id
        reference_path = None
        if isinstance(raw_path, str) and raw_path.strip():
            reference_path = _resolve_path(raw_path, manifest_dir)
            entry["path"] = _relative_path(reference_path, output_dir)
            entry["sha256"] = sha256_file(reference_path)
        # A proposed draft cannot promote an unpublished source, or swap the file
        # under a reviewed public citation. The curated manifest owns these fields.
        for field in ("public_at_freeze", "public_sources", "source_kind"):
            entry.pop(field, None)
            if field in manifest_reference:
                entry[field] = manifest_reference[field]
        entry["roles"] = manifest_reference.get("roles", entry.get("roles", []))
        if any(t["reference_id"] == reference_id for t in spec["reproduction_targets"]):
            registered_path = manifest_reference.get("path")
            roles = manifest_reference.get("roles")
            sources = manifest_reference.get("public_sources")
            kind = str(manifest_reference.get("source_kind", "")).lower()
            if (
                not isinstance(registered_path, str) or not registered_path.strip()
                or reference_path is None
                or _resolve_path(registered_path, manifest_dir) != reference_path
                or manifest_reference.get("sha256", entry["sha256"]) != entry["sha256"]
                or entry.get("public_at_freeze") is not True
                or not isinstance(roles, list) or "reproduction" not in roles
                or not isinstance(sources, list) or not sources
                or any(not isinstance(s, str) or not s.strip() for s in sources)
                or any(word in kind for word in ("internal", "private", "unpublished"))
            ):
                raise SpecCompilationError(f"Unverified public reproduction source: {reference_id}")
        spec["references"].append(entry)

    known = {r["id"] for r in spec["references"]}
    if any(t["reference_id"] not in known for t in spec["reproduction_targets"]):
        raise SpecCompilationError("Reproduction target lacks a registered public reference")
    return spec


def _toml_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, dict):
        return "{" + ", ".join(
            f"{json.dumps(str(key), ensure_ascii=False)} = {_toml_scalar(item)}"
            for key, item in value.items()
        ) + "}"
    if isinstance(value, list) and all(not isinstance(item, dict) for item in value):
        return "[" + ", ".join(_toml_scalar(item) for item in value) + "]"
    raise SpecCompilationError(f"unsupported TOML value: {value!r}")


def _toml_key(value: str) -> str:
    """Return a TOML-safe key, quoting dotted or otherwise unusual keys."""

    return value if re.fullmatch(r"[A-Za-z0-9_-]+", value) else json.dumps(value)


def _write_table(lines: list[str], name: str, table: dict[str, Any]) -> None:
    lines.append(f"[{name}]")
    for key, value in table.items():
        if isinstance(value, dict):
            continue
        if value is not None:
            lines.append(f"{_toml_key(key)} = {_toml_scalar(value)}")
    lines.append("")


def _write_nested_table(lines: list[str], name: str, table: dict[str, Any]) -> None:
    """Write a table and its one-level nested tables."""

    _write_table(lines, name, table)
    for key, value in table.items():
        if isinstance(value, dict):
            _write_table(lines, f"{name}.{key}", value)


def dump_toml(spec: dict[str, Any]) -> str:
    """Serialize the compiler's intentionally small TOML data model."""

    lines: list[str] = []
    scalar_keys = [
        "schema_version",
        "spec_id",
        "task_id",
        "title",
        "rubric_version",
        "status",
    ]
    for key in scalar_keys:
        if key in spec:
            lines.append(f"{key} = {_toml_scalar(spec[key])}")
    lines.append("")

    for table_name in (
        "sources",
        "completion",
        "external_result_policy",
        "strength_levels",
        "review",
    ):
        table = spec.get(table_name)
        if isinstance(table, dict):
            if any(isinstance(value, dict) for value in table.values()):
                _write_nested_table(lines, table_name, table)
            else:
                _write_table(lines, table_name, table)

    list_table_names = (
        "requirements",
        "gates",
        "references",
        "reproduction_targets",
        "strength_items",
        "pending",
    )
    for table_name in list_table_names:
        for item in spec.get(table_name, []):
            if not isinstance(item, dict):
                raise SpecCompilationError(f"{table_name} must contain objects")
            lines.append(f"[[{table_name}]]")
            for key, value in item.items():
                if value is not None:
                    lines.append(f"{_toml_key(key)} = {_toml_scalar(value)}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def compile_spec(manifest_path: Path, draft_path: Path, output_dir: Path | None = None) -> Path:
    manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    target_dir = output_dir or Path(manifest.get("output_dir", manifest_path.parent))
    if not target_dir.is_absolute():
        target_dir = (manifest_path.parent / target_dir).resolve()
    spec = _build_spec(manifest, draft, manifest_path, target_dir)
    spec_path = target_dir / "evaluation_spec.toml"
    spec_path.write_text(dump_toml(spec), encoding="utf-8")
    report = [
        f"# Evaluation spec compilation report",
        "",
        f"- task_id: `{spec['task_id']}`",
        f"- spec_id: `{spec['spec_id']}`",
        f"- status: `{spec['status']}`",
        f"- requirements: {len(spec['requirements'])}",
        f"- references: {len(spec['references'])}",
        f"- reproduction_targets: {len(spec['reproduction_targets'])}",
        f"- strength_items: {len(spec['strength_items'])}",
        f"- pending_items: {len(spec['pending'])}",
        "",
    ]
    if spec["pending"]:
        report.extend(["## Pending", ""])
        report.extend(f"- {item}" for item in spec["pending"])
        report.append("")
    (target_dir / "compile_report.md").write_text("\n".join(report), encoding="utf-8")
    return spec_path


def validate_spec_file(path: Path) -> None:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    _require_string(data, "task_id", "spec")
    _require_string(data, "spec_id", "spec")
    requirements = data.get("requirements", [])
    if not requirements:
        raise SpecCompilationError("compiled spec has no requirements")
    _unique_ids(requirements, "requirement")
    _unique_ids(data.get("gates", []), "gate")
    _unique_ids(data.get("references", []), "reference")
    _unique_ids(data.get("strength_items", []), "strength item")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    compile_parser = subparsers.add_parser("compile")
    compile_parser.add_argument("--manifest", type=Path, required=True)
    compile_parser.add_argument("--draft", type=Path, required=True)
    compile_parser.add_argument("--output-dir", type=Path)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("spec", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.command == "compile":
            output_dir = args.output_dir.resolve() if args.output_dir else None
            print(compile_spec(args.manifest.resolve(), args.draft.resolve(), output_dir))
        else:
            validate_spec_file(args.spec.resolve())
            print(f"valid: {args.spec}")
    except (OSError, json.JSONDecodeError, tomllib.TOMLDecodeError, SpecCompilationError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
