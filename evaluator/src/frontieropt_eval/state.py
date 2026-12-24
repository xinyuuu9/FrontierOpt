"""Serializable controller state for one evaluation run."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from .contract_validation import MATH_POLICY
from .task_spec import EvaluationCase, TaskSpec


Phase = Literal[
    "created",
    "input_validated",
    "annotation",
    "math",
    "completeness",
    "finalized",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def empty_scope() -> dict[str, list[str]]:
    return {"module_ids": [], "claim_ids": [], "requirement_ids": []}


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass
class RunState:
    protocol_version: str
    evaluation_id: str
    task_id: str
    submission_id: str
    spec_id: str
    spec_sha256: str
    candidate_sha256: str
    math_policy: str = MATH_POLICY
    phase: Phase = "created"
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)
    checked_scope: dict[str, list[str]] = field(default_factory=empty_scope)
    cancelled_scope: dict[str, list[str]] = field(default_factory=empty_scope)
    report_ids: list[str] = field(default_factory=list)
    stop_reason: str | None = None
    web_search: str = "disabled"
    external_source_required: bool = False
    external_source_scope: dict[str, list[str]] = field(default_factory=empty_scope)

    @classmethod
    def from_task_spec(
        cls,
        task_spec: TaskSpec,
        evaluation_case: EvaluationCase,
        *,
        evaluation_id: str,
        protocol_version: str,
        web_search: str = "disabled",
    ) -> "RunState":
        return cls(
            protocol_version=protocol_version,
            evaluation_id=evaluation_id,
            task_id=task_spec.task_id,
            submission_id=evaluation_case.submission_id,
            spec_id=task_spec.spec_id,
            spec_sha256=task_spec.sha256,
            candidate_sha256=file_sha256(evaluation_case.candidate_path),
            phase="input_validated",
            web_search=web_search,
        )

    def transition(self, phase: Phase) -> None:
        self.phase = phase
        self.updated_at = utc_now()

    def add_report(self, report_id: str) -> None:
        if report_id not in self.report_ids:
            self.report_ids.append(report_id)
        self.updated_at = utc_now()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "RunState":
        return cls(**payload)
