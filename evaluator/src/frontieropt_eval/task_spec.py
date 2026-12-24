"""Task-level TOML and submission-case loading for the evaluator."""

from __future__ import annotations

import hashlib
import math
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class TaskSpecError(ValueError):
    """Raised when a task spec or evaluation case is invalid."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve(base: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (base / path).resolve()


def _require_string(data: dict[str, Any], key: str, context: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise TaskSpecError(f"{context} requires non-empty {key}")
    return value.strip()


@dataclass(frozen=True)
class EvaluationCase:
    """Submission-specific references used for one evaluator run."""

    path: Path
    task_id: str
    submission_id: str
    spec_path: Path
    candidate_path: Path
    spec_sha256: str

    @classmethod
    def load(cls, path: Path) -> "EvaluationCase":
        path = path.resolve()
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            raise TaskSpecError(f"cannot load evaluation case {path}: {exc}") from exc
        if not isinstance(data, dict):
            raise TaskSpecError("evaluation case must be a TOML table")
        return cls(
            path=path,
            task_id=_require_string(data, "task_id", "evaluation case"),
            submission_id=_require_string(data, "submission_id", "evaluation case"),
            spec_path=_resolve(path.parent, _require_string(data, "spec_path", "evaluation case")),
            candidate_path=_resolve(
                path.parent,
                _require_string(data, "candidate_path", "evaluation case"),
            ),
            spec_sha256=_require_string(data, "spec_sha256", "evaluation case"),
        )

    def candidate_text(self) -> str:
        try:
            return self.candidate_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise TaskSpecError(f"cannot read candidate {self.candidate_path}: {exc}") from exc

    def candidate_material(self) -> dict[str, str]:
        return {"material_id": "candidate", "text": self.candidate_text()}


@dataclass(frozen=True)
class TaskSpec:
    """Complete task specification loaded from one canonical TOML file."""

    path: Path
    raw: dict[str, Any]
    sha256: str

    @classmethod
    def load(cls, path: Path, *, allow_draft: bool = False) -> "TaskSpec":
        path = path.resolve()
        try:
            raw = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            raise TaskSpecError(f"cannot load task spec {path}: {exc}") from exc
        if not isinstance(raw, dict):
            raise TaskSpecError("task spec must be a TOML table")
        spec = cls(path=path, raw=raw, sha256=sha256_file(path))
        spec.validate(allow_draft=allow_draft)
        return spec

    @property
    def task_id(self) -> str:
        return _require_string(self.raw, "task_id", "task spec")

    @property
    def spec_id(self) -> str:
        return _require_string(self.raw, "spec_id", "task spec")

    @property
    def status(self) -> str:
        return str(self.raw.get("status", "draft"))

    @property
    def requirements(self) -> list[dict[str, Any]]:
        return list(self.raw.get("requirements", []))

    @property
    def completion(self) -> dict[str, Any]:
        value = self.raw.get("completion", {})
        return dict(value) if isinstance(value, dict) else {}

    @property
    def gates(self) -> list[dict[str, Any]]:
        return list(self.raw.get("gates", []))

    @property
    def references(self) -> list[dict[str, Any]]:
        return list(self.raw.get("references", []))

    @property
    def reproduction_targets(self) -> list[dict[str, Any]]:
        return list(self.raw.get("reproduction_targets", []))

    @property
    def strength_items(self) -> list[dict[str, Any]]:
        items = self.raw.get("strength_items", [])
        if not isinstance(items, list) or not items:
            raise TaskSpecError("strength evaluation requires a non-empty strength_items list")
        ids = [_require_string(item, "id", "strength item") for item in items]
        if len(set(ids)) != len(ids):
            raise TaskSpecError("task spec has duplicate strength item IDs")
        return [dict(item) for item in items]

    def strength_view(self) -> list[dict[str, Any]]:
        """Retain each rubric record and expose only explicit numerical tiers."""
        levels = self.raw.get("strength_levels", {})
        common = levels.get("scores", []) if isinstance(levels, dict) else []
        result = []
        for item in self.strength_items:
            fallback = common.get(item["id"], []) if isinstance(common, dict) else common
            scores = item.get("scores", fallback)
            explicit = (
                isinstance(scores, list) and bool(scores)
                and all(type(score) in {int, float} and math.isfinite(score) and score >= 0
                        for score in scores)
            )
            result.append({**item, "allowed_scores": list(dict.fromkeys(scores)) if explicit else []})
        return result

    def validate_reproduction_scope(self) -> None:
        """Only a frozen, explicit public designation can authorize a reproduction check."""
        sources = {r["id"]: r for r in self.references}
        for target in self.reproduction_targets:
            ref_id = target["reference_id"]
            ref = sources.get(ref_id)
            if ref is None:
                raise TaskSpecError(f"reproduction target references unknown source: {ref_id}")
            roles = ref.get("roles")
            publication = ref.get("public_sources")
            kind = str(ref.get("source_kind", "")).lower()
            digest = ref.get("sha256")
            if (not isinstance(digest, str) or len(digest) != 64
                    or any(c not in "0123456789abcdef" for c in digest)
                    or ref.get("public_at_freeze") is not True
                    or not isinstance(roles, list) or "reproduction" not in roles
                    or not isinstance(publication, list) or not publication
                    or any(not isinstance(s, str) or not s.strip() for s in publication)
                    or any(word in kind for word in ("internal", "private", "unpublished"))):
                raise TaskSpecError(
                    f"{ref_id} is not designated public at freeze. "
                    "Remove it from reproduction targets or verify the public edition."
                )

    def reference_material(self, reference_id: str) -> dict[str, Any]:
        """Load one frozen local source, rechecking its registered hash."""

        reference = next(
            (item for item in self.references if item["id"] == reference_id), None
        )
        if reference is None:
            raise TaskSpecError(f"unknown reference: {reference_id}")
        path = _resolve(
            self.path.parent, _require_string(reference, "path", reference_id)
        )
        expected = _require_string(reference, "sha256", reference_id)
        try:
            actual = sha256_file(path)
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise TaskSpecError(f"cannot read reference {reference_id}: {exc}") from exc
        if actual != expected:
            raise TaskSpecError(f"reference hash mismatch: {reference_id}")
        return {
            "id": reference_id,
            "title": reference.get("title", reference_id),
            "sha256": actual,
            "text": text,
            "line_count": max(1, len(text.splitlines())),
        }

    def source_path(self, name: str) -> Path:
        sources = self.raw.get("sources", {})
        entry = sources.get(name) if isinstance(sources, dict) else None
        if not isinstance(entry, dict):
            raise TaskSpecError(f"task spec is missing sources.{name}")
        return _resolve(self.path.parent, _require_string(entry, "path", f"sources.{name}"))

    def source_text(self, name: str) -> str:
        source_path = self.source_path(name)
        try:
            return source_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise TaskSpecError(f"cannot read task source {source_path}: {exc}") from exc

    def core_requirements(self) -> list[dict[str, Any]]:
        """Return the correctness/completeness requirement view in memory.

        The full requirement records remain in ``raw``. This view only removes
        optional policy-only entries that the core controller must not check.
        """

        all_of = set(self.completion.get("all_of", []))
        result: list[dict[str, Any]] = []
        for source in self.requirements:
            requirement_id = _require_string(source, "id", "requirement")
            level = source.get("level", "mandatory")
            applicability = source.get("applicability", "all")
            is_conditional_mandatory = (
                level in {"mandatory", "required"} and applicability == "conditional"
            )
            if requirement_id not in all_of and not is_conditional_mandatory:
                continue
            item = {
                "id": requirement_id,
                "statement": _require_string(source, "statement", "requirement"),
                "mandatory": True,
                "applicability": (
                    "conditional" if applicability == "conditional" else "always"
                ),
            }
            if source.get("applicability_condition"):
                item["applicability_condition"] = source["applicability_condition"]
            result.append(item)
        return result

    def runtime_payload(self, case: EvaluationCase, protocol_version: str) -> dict[str, Any]:
        """Build the controller's in-memory view without writing JSON."""

        if case.task_id != self.task_id:
            raise TaskSpecError(
                f"task_id mismatch: spec={self.task_id}, case={case.task_id}"
            )
        if case.spec_sha256 != self.sha256:
            raise TaskSpecError("evaluation case spec_sha256 does not match task spec")
        payload = {
            "protocol_version": protocol_version,
            "task_id": self.task_id,
            "submission_id": case.submission_id,
            "problem": {"material_id": "problem", "text": self.source_text("problem")},
            "requirements": self.core_requirements(),
            "candidate": case.candidate_material(),
        }
        policy = self.raw.get("external_result_policy")
        if isinstance(policy, dict) and "citation_version" in policy:
            payload["background_materials"] = [
                {"material_id": "citation_version_policy",
                 "text": _require_string(policy, "citation_version", "external_result_policy")}
            ]
        return payload

    def validate(self, *, allow_draft: bool = False) -> None:
        _require_string(self.raw, "task_id", "task spec")
        _require_string(self.raw, "spec_id", "task spec")
        status = self.status
        if status not in {"draft", "reviewed", "frozen"}:
            raise TaskSpecError(f"invalid task spec status: {status}")
        if status == "draft" and not allow_draft:
            raise TaskSpecError("draft task spec requires allow_draft=True")
        requirements = self.requirements
        if not requirements:
            raise TaskSpecError("task spec has no requirements")
        requirement_ids = [
            _require_string(item, "id", "requirement") for item in requirements
        ]
        if len(requirement_ids) != len(set(requirement_ids)):
            raise TaskSpecError("task spec has duplicate requirement IDs")
        requirement_map = dict(zip(requirement_ids, requirements))
        all_of = self.completion.get("all_of", [])
        any_of_groups = self.completion.get("any_of_groups", [])
        if not isinstance(all_of, list) or not isinstance(any_of_groups, list):
            raise TaskSpecError("completion.all_of and any_of_groups must be lists")
        completion_ids = set(all_of) | {
            item for group in any_of_groups if isinstance(group, list) for item in group
        }
        unknown = completion_ids - set(requirement_map)
        if unknown:
            raise TaskSpecError(f"completion references unknown requirements: {sorted(unknown)}")
        mandatory_always = {
            r["id"] for r in requirements
            if r.get("level", "mandatory") in {"mandatory", "required"}
            and r.get("applicability", "all") == "all"
        }
        if mandatory_always - completion_ids:
            raise TaskSpecError(f"completion omits mandatory requirements: {sorted(mandatory_always - completion_ids)}")
        for requirement_id in all_of:
            if requirement_id not in requirement_map:
                continue
            requirement = requirement_map[requirement_id]
            level = requirement.get("level", "mandatory")
            applicability = requirement.get("applicability", "all")
            if level not in {"mandatory", "required"}:
                raise TaskSpecError(
                    f"completion includes non-mandatory requirement: {requirement_id}"
                )
            if applicability == "external_results":
                raise TaskSpecError(
                    f"completion includes external-results requirement: {requirement_id}"
                )
        for requirement in requirements:
            applicability = requirement.get("applicability", "all")
            if applicability not in {"all", "conditional", "external_results"}:
                raise TaskSpecError(
                    f"invalid applicability for {requirement['id']}: {applicability}"
                )
            if applicability == "conditional" and not requirement.get(
                "applicability_condition"
            ):
                raise TaskSpecError(
                    f"conditional requirement lacks condition: {requirement['id']}"
                )
        for name in ("problem", "rubric"):
            source_path = self.source_path(name)
            if not source_path.is_file():
                raise TaskSpecError(f"task source does not exist: {source_path}")
            expected = self.raw["sources"][name].get("sha256")
            if expected and expected != sha256_file(source_path):
                raise TaskSpecError(f"source hash mismatch for {name}: {source_path}")
        reference_ids = [
            _require_string(item, "id", "reference") for item in self.references
        ]
        if len(reference_ids) != len(set(reference_ids)):
            raise TaskSpecError("task spec has duplicate reference IDs")
        target_ids = []
        for target in self.reproduction_targets:
            target_ids.append(_require_string(target, "id", "reproduction target"))
            reference_id = _require_string(target, "reference_id", "reproduction target")
            if reference_id not in reference_ids:
                raise TaskSpecError(f"reproduction target references unknown source: {reference_id}")
            _require_string(target, "target", "reproduction target")
            _require_string(target, "location", "reproduction target")
            applicability = target.get("applicability", "all")
            if applicability not in {"all", "conditional"}:
                raise TaskSpecError(f"invalid reproduction target applicability: {applicability}")
            if applicability == "conditional":
                _require_string(target, "applicability_condition", "reproduction target")
        if len(target_ids) != len(set(target_ids)):
            raise TaskSpecError("task spec has duplicate reproduction target IDs")
        self.validate_reproduction_scope()
        for reference in self.references:
            if not isinstance(reference, dict):
                raise TaskSpecError("references must contain tables")
            if not reference.get("path"):
                # Citation-only references can be retained as rubric metadata
                # when no local frozen source was registered.
                continue
            reference_path = _resolve(
                self.path.parent,
                _require_string(reference, "path", "reference"),
            )
            if not reference_path.is_file():
                raise TaskSpecError(f"reference file does not exist: {reference_path}")
            expected = reference.get("sha256")
            if expected and expected != sha256_file(reference_path):
                raise TaskSpecError(f"reference hash mismatch: {reference_path}")


def load_task_spec(path: Path, *, allow_draft: bool = False) -> TaskSpec:
    return TaskSpec.load(path, allow_draft=allow_draft)


def load_evaluation_case(path: Path) -> EvaluationCase:
    return EvaluationCase.load(path)
