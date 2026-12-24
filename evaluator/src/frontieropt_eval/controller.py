"""Controller for the correctness/completeness vertical slice."""

from __future__ import annotations

import re
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from .agent_runner import (
    AgentBackendError,
    AgentCapacityError,
    AgentRequest,
    AgentResponse,
    AgentRunner,
    AgentTimeout,
    UnavailableAgentRunner,
)
from .contract_validation import (
    ContractViolation,
    annotation_digest,
    annotation_coverage,
    annotation_claim_locations,
    annotation_module_locations,
    normalize_compact_annotation,
    validate_annotation,
    validate_annotation_repair,
    validate_completeness_report,
    validate_external_source_marker,
    MATH_INSTRUCTION, MATH_POLICY, MATH_ZERO, is_math_zero, validate_whole_submission,
    validate_math_report,
    validate_reproduction_report,
    validate_reproduction_result,
    validate_strength_report,
    validate_strength_result,
)
from .reproduction import (
    RESULT_PROTOCOL,
    STRATEGY,
    ReproductionRunConfig,
    derive_reproduction_decision,
    derive_target_status,
    unreviewed_target,
)
from .schema_validation import SchemaRegistry
from .strength import RESULT_PROTOCOL as STRENGTH_PROTOCOL, StrengthRunConfig, combine_assessments
from .state import RunState
from .storage import JsonStore, TomlStore
from .task_spec import EvaluationCase, TaskSpec, TaskSpecError, sha256_file


@dataclass(frozen=True)
class CoreRunConfig:
    """Runtime values that belong to the evaluator, not to agent TOML."""

    protocol_version: str = "frontieropt-correctness-completeness/v1"
    annotation_seconds: int = 0
    annotation_repair_seconds: int = 0
    math_seconds: int = 0
    completeness_seconds: int = 0
    hard_timeout_seconds: int = 0
    max_parallel_module_checkers: int = 4
    max_annotation_repairs: int = 1
    early_stop_on_math_error: bool = True
    early_stop_on_mandatory_requirement_missing: bool = True
    web_search: str = "disabled"

    def __post_init__(self) -> None:
        if self.web_search == "enabled":
            object.__setattr__(self, "web_search", "live")
        if self.web_search not in {"disabled", "live"}:
            raise ValueError("web_search must be disabled or live")

    @classmethod
    def from_toml(cls, path: Path) -> "CoreRunConfig":
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        budgets = data.get("budgets", {})
        execution = data.get("execution", {})
        return cls(
            protocol_version=data.get("protocol_version", cls.protocol_version),
            annotation_seconds=int(budgets.get("annotation_seconds", cls.annotation_seconds)),
            annotation_repair_seconds=int(
                budgets.get("annotation_repair_seconds", cls.annotation_repair_seconds)
            ),
            math_seconds=int(budgets.get("math_seconds", cls.math_seconds)),
            completeness_seconds=int(
                budgets.get("completeness_seconds", cls.completeness_seconds)
            ),
            hard_timeout_seconds=int(
                budgets.get("hard_timeout_seconds", cls.hard_timeout_seconds)
            ),
            max_parallel_module_checkers=int(
                execution.get("max_parallel_module_checkers", cls.max_parallel_module_checkers)
            ),
            max_annotation_repairs=int(
                execution.get("max_annotation_repairs", cls.max_annotation_repairs)
            ),
            early_stop_on_math_error=bool(
                execution.get(
                    "early_stop_on_math_error",
                    cls.early_stop_on_math_error,
                )
            ),
            early_stop_on_mandatory_requirement_missing=bool(
                execution.get(
                    "early_stop_on_mandatory_requirement_missing",
                    cls.early_stop_on_mandatory_requirement_missing,
                )
            ),
            web_search=str(execution.get("web_search", cls.web_search)),
        )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _safe_filename(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def _location_key(location: Mapping[str, Any]) -> str:
    return repr(
        (
            location["material_id"],
            tuple(tuple(item) for item in location["ranges"]),
            location.get("quote"),
        )
    )


def _merge_locations(target: list[dict[str, Any]], incoming: list[dict[str, Any]]) -> None:
    seen = {_location_key(location) for location in target}
    for location in incoming:
        key = _location_key(location)
        if key not in seen:
            target.append(location)
            seen.add(key)


_STATUS_RANK = {"not_run": 0, "supported": 1, "uncertain": 2, "error_candidate": 3}
_DIMENSION_RANK = {
    "not_assessed": 0,
    "supported": 1,
    "uncertain": 2,
    "error_candidate": 3,
}


def _merge_status(left: str, right: str) -> str:
    return left if _STATUS_RANK[left] >= _STATUS_RANK[right] else right


def _merge_dimension(left: str, right: str) -> str:
    return left if _DIMENSION_RANK[left] >= _DIMENSION_RANK[right] else right


def _issue_kind(issue_type: str) -> str:
    return {
        "resource_count": "resource_accounting",
        "ambiguity": "ambiguity",
        "dependency": "dependency",
        "annotation_gap": "annotation_gap",
        "external_source": "external_source",
    }.get(issue_type, "math_error")


def _empty_claim_review(claim: Mapping[str, Any], basis: str = "claim was not run") -> dict[str, Any]:
    return {
        "claim_id": claim["id"],
        "module_id": claim["module_id"],
        "status": "not_run",
        "local_inference": "not_assessed",
        "dependency_support": "not_assessed",
        "conclusion_support": "not_assessed",
        "basis": basis,
        "evidence": [],
        "issue_ids": [],
        "checked_by": [],
    }


def _problem_view(runtime_input: dict[str, Any]) -> dict[str, Any]:
    view = {"problem": runtime_input["problem"]}
    if "background_materials" in runtime_input:
        view["background_materials"] = runtime_input["background_materials"]
    return view


class CoreController:
    """Own stage order, report validation, early stopping and snapshots."""

    def __init__(
        self,
        schema_dir: Path,
        *,
        store: TomlStore | None = None,
        report_store: JsonStore | None = None,
        agent_runner: AgentRunner | None = None,
        config: CoreRunConfig | None = None,
    ) -> None:
        self.schemas = SchemaRegistry(schema_dir)
        self.store = store or TomlStore()
        self.report_store = report_store or JsonStore()
        self.agent_runner = agent_runner or UnavailableAgentRunner()
        self.config = config or CoreRunConfig()

    def prepare(
        self,
        task_spec: TaskSpec,
        evaluation_case: EvaluationCase,
        *,
        evaluation_id: str,
        run_dir: Path,
    ) -> tuple[RunState, Path]:
        try:
            runtime_input = task_spec.runtime_payload(
                evaluation_case,
                self.config.protocol_version,
            )
        except TaskSpecError as exc:
            raise ContractViolation(str(exc)) from exc
        if task_spec.completion.get("any_of_groups"):
            raise ContractViolation(
                "core controller does not yet support completion.any_of_groups"
            )
        state = RunState.from_task_spec(
            task_spec,
            evaluation_case,
            evaluation_id=evaluation_id,
            protocol_version=runtime_input["protocol_version"],
            web_search=self.config.web_search,
        )
        checkpoint_path = run_dir / "run_state.toml"
        self.store.save(checkpoint_path, state.to_dict())
        return state, checkpoint_path

    def resume(self, checkpoint_path: Path) -> RunState:
        return RunState.from_dict(self.store.load(checkpoint_path))

    def _load_resume_reports(self, reports_dir: Path) -> tuple[AgentResponse | None, dict[str, AgentResponse]]:
        """Load the last annotation and one local report per completed module."""

        annotation: AgentResponse | None = None
        modules: dict[str, AgentResponse] = {}
        paths = sorted(reports_dir.glob("*.json"), key=lambda item: item.stat().st_mtime)
        for path in paths:
            payload = dict(self.report_store.load(path))
            report_id = str(payload.get("report_id") or path.stem)
            response = AgentResponse(report_id, payload, {"resumed": True})
            if "modules" in payload and "claims" in payload and "target_claim_id" in payload:
                annotation = response
            elif payload.get("checker_kind") == "local":
                module_ids = payload.get("scope", {}).get("module_ids", [])
                if len(module_ids) == 1:
                    modules[module_ids[0]] = response
        if annotation is None and paths:
            raise ContractViolation(
                f"resume checkpoint has no annotation report in {reports_dir}"
            )
        return annotation, modules

    @staticmethod
    def _source_modules_from_snapshot(snapshot: dict[str, Any]) -> set[str]:
        claims = {claim["id"]: claim["module_id"] for claim in snapshot["annotation"]["claims"]}
        return {
            claims[claim_id]
            for issue in snapshot["issues"]
            if issue.get("external_source_required") and issue["disposition"] == "unresolved"
            for claim_id in issue["claim_ids"]
        }

    def save_state(self, state: RunState, checkpoint_path: Path) -> Path:
        return self.store.save(checkpoint_path, state.to_dict())

    def validate_report(self, schema_name: str, payload: dict[str, Any]) -> None:
        self.schemas.validate(schema_name, payload)

    def write_result_snapshot(self, result_payload: dict[str, Any], path: Path) -> Path:
        self.schemas.validate("correctness_completeness.schema.json", result_payload)
        return self.store.save(path, result_payload)

    def load_toml(self, path: Path) -> Any:
        return self.store.load(path)

    def run_reproduction(
        self,
        task_spec: TaskSpec,
        evaluation_case: EvaluationCase,
        *,
        core_result_path: Path,
        evaluation_id: str,
        run_dir: Path,
        config: ReproductionRunConfig | None = None,
        artifact_version: int = 1,
        supersedes: str | None = None,
    ) -> dict[str, Any]:
        """Consume a core snapshot and write an independent reproduction result."""

        config = config or ReproductionRunConfig()
        result_path = run_dir / "pure_reproduction.toml"
        if result_path.exists():
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        runtime_input = task_spec.runtime_payload(evaluation_case, self.config.protocol_version)
        if sha256_file(task_spec.path) != task_spec.sha256:
            raise ContractViolation("task spec changed after it was loaded")
        core = self.store.load(core_result_path)
        self.schemas.validate("correctness_completeness.schema.json", core)
        validate_whole_submission(core)
        binding = {
            "protocol_version": RESULT_PROTOCOL,
            "evaluation_id": evaluation_id,
            "artifact_version": artifact_version,
            "supersedes": supersedes or "",
            "task_id": task_spec.task_id,
            "submission_id": evaluation_case.submission_id,
            "spec_id": task_spec.spec_id,
            "spec_sha256": task_spec.sha256,
            "candidate_sha256": sha256_file(evaluation_case.candidate_path),
            "core_result_sha256": sha256_file(core_result_path),
            "strategy": STRATEGY,
        }
        for key in ("task_id", "submission_id", "spec_id", "spec_sha256", "candidate_sha256"):
            if core.get(key) != binding[key]:
                raise ContractViolation(f"core snapshot {key} does not match the current case")
        validate_annotation(runtime_input, core["annotation"])
        core_passed = all(
            core["decision"][key] == "pass" for key in ("math_status", "completion_status")
        )
        task_spec.validate_reproduction_scope()
        targets = task_spec.reproduction_targets
        reference_ids = list(dict.fromkeys(target["reference_id"] for target in targets))
        if core_passed and targets and config.gate_id not in {gate["id"] for gate in task_spec.gates}:
            raise ContractViolation(f"reproduction gate is missing from task spec: {config.gate_id}")
        references = (
            [task_spec.reference_material(reference_id) for reference_id in reference_ids]
            if core_passed else []
        )
        reference_hashes = [
            {"reference_id": item["id"], "sha256": item["sha256"]} for item in references
        ]
        checkpoint = run_dir / "reproduction_state.toml"
        checkpoint_payload = {
            **binding,
            "gate_id": config.gate_id,
            "references": reference_hashes,
        }
        reports_dir = run_dir / "reports" / "reproduction"
        if checkpoint.exists():
            if self.store.load(checkpoint) != checkpoint_payload:
                raise ContractViolation("reproduction checkpoint belongs to different inputs")
        else:
            if reports_dir.exists() and any(reports_dir.glob("*.json")):
                raise ContractViolation("reproduction reports have no input-binding checkpoint")
            self.store.save(checkpoint, checkpoint_payload)

        warnings = []
        if task_spec.status == "draft":
            warnings.append("draft_spec: this is an experimental run against an unfrozen task spec")
        missing_metadata = [
            target["id"] for target in targets
            if not target.get("target_role") or not target.get("check_policy")
        ]
        if missing_metadata:
            warnings.append(
                "target_metadata: applying strict_substantive_match; missing target_role/check_policy: "
                + ", ".join(missing_metadata)
            )
        report_ids: list[str] = []
        checked_reference_ids: list[str] = []
        results: dict[str, dict[str, Any]] = {}
        extras: list[dict[str, Any]] = []
        math_requests: list[dict[str, Any]] = []
        pending_reasons: list[dict[str, Any]] = []

        def numbered(text: str) -> str:
            return "\n".join(f"{index}: {line}" for index, line in enumerate(text.splitlines(), 1))

        source_views = [{**item, "text": numbered(item["text"])} for item in references]

        def check_reference(index: int, reference: dict[str, Any]) -> AgentResponse:
            reference_id = reference["id"]
            view = {
                "strategy": STRATEGY,
                "reference": {"id": reference_id, "title": reference["title"]},
                "references": source_views,
                "targets": [target for target in targets if target["reference_id"] == reference_id],
                "designated_targets": targets,
                **_problem_view(runtime_input),
                "reproduction_scope": "public-designated/v1",
                "candidate": {"material_id": "candidate", "text": numbered(runtime_input["candidate"]["text"])},
                "candidate_line_count": max(1, len(runtime_input["candidate"]["text"].splitlines())),
                "core_result": {
                    key: core[key] for key in (
                        "annotation", "target_claim_id", "claim_reviews", "issues", "decision"
                    )
                },
            }
            report_path = reports_dir / f"reference-{index + 1:03d}.json"
            if report_path.exists():
                payload = self.report_store.load(report_path)
                self.schemas.validate("reproduction_check.schema.json", payload)
                response = AgentResponse(payload["report_id"], payload)
            else:
                applicability_rule = "An absent applicable target is a mismatch. "
                if any(target.get("applicability") == "conditional" for target in view["targets"]):
                    applicability_rule += (
                        "Read each explicit applicability condition first. If it is false "
                        "for the submitted claims, mark the target not_applicable. "
                        "Assess routine specializations and joint derivations on the "
                        "submitted domain using the designated sources. "
                    )
                response = self._call_agent(
                    role="reproduction_checker",
                    stage="reproduction",
                    schema_name="reproduction_check.schema.json",
                    view=view,
                    prompt=(
                        f"Compare every assigned target for {reference_id} in one report. "
                        f"Apply the supplied strict_substantive_match rule. {applicability_rule}"
                        "Only the supplied designated public sources can establish reproduction. "
                        "Strength baselines, internal notes and shared problem data cannot. "
                        "Also scan the entire "
                        "candidate for substantive results outside the designated reference set. "
                        "Use the displayed 1-based original line numbers for evidence. "
                        "Return observations only, without a gate, score or final decision."
                    ),
                    deadline_seconds=config.checker_seconds,
                    run_id=evaluation_id,
                )
            validate_reproduction_report(view, dict(response.payload))
            if not report_path.exists():
                self.report_store.save(report_path, dict(response.payload))
            return response

        if not core_passed:
            for target in targets:
                results[target["id"]] = unreviewed_target(
                    target, status="not_run", basis="core correctness/completeness did not pass"
                )
            pending_reasons.append({
                "code": "core_not_passed", "reference_id": "",
                "target_ids": [target["id"] for target in targets],
                "basis": "reproduction requires math_status=pass and completion_status=pass",
            })
        elif references:
            with ThreadPoolExecutor(max_workers=min(config.max_parallel_references, len(references))) as executor:
                futures = [executor.submit(check_reference, index, item) for index, item in enumerate(references)]
                for reference, future in zip(references, futures):
                    reference_id = reference["id"]
                    assigned = [target for target in targets if target["reference_id"] == reference_id]
                    try:
                        response = future.result()
                    except AgentCapacityError:
                        for remaining in futures:
                            remaining.cancel()
                        raise  # The batch can resume this checkpoint after backoff.
                    except (AgentTimeout, AgentBackendError) as exc:
                        basis = str(exc) or "reproduction backend did not complete"
                        for target in assigned:
                            results[target["id"]] = unreviewed_target(target, status="pending", basis=basis)
                        extras.append({
                            "reference_id": reference_id, "status": "not_assessed",
                            "candidate_claim_ids": [], "candidate_evidence": [],
                            "basis": basis, "checked_by": [],
                        })
                        pending_reasons.append({
                            "code": "pending_technical", "reference_id": reference_id,
                            "target_ids": [target["id"] for target in assigned], "basis": basis,
                        })
                        continue
                    report_ids.append(response.report_id)
                    checked_reference_ids.append(reference_id)
                    for request in response.payload.get("review_requests", []):
                        math_requests.append({**request, "reference_id": reference_id,
                                              "report_id": response.report_id})
                        pending_reasons.append({
                            "code": "pending_comparison", "reference_id": reference_id,
                            "target_ids": [], "basis": request["basis"],
                        })
                    for observation in response.payload["targets"]:
                        status = derive_target_status(observation)
                        results[observation["target_id"]] = {
                            **observation, "reference_id": reference_id, "status": status,
                            "checked_by": [response.report_id],
                        }
                        if status == "pending":
                            pending_reasons.append({
                                "code": "pending_comparison", "reference_id": reference_id,
                                "target_ids": [observation["target_id"]], "basis": observation["basis"],
                            })
                    extra = dict(response.payload["additional_contribution"])
                    extras.append({**extra, "reference_id": reference_id, "checked_by": [response.report_id]})
                    if extra["status"] in {"uncertain", "not_assessed"}:
                        pending_reasons.append({
                            "code": "pending_additional_contribution", "reference_id": reference_id,
                            "target_ids": [], "basis": extra["basis"],
                        })

        target_results = [results[target["id"]] for target in targets]
        if not core_passed:
            stage, stop_reason = "not_run", "core_not_passed"
        elif not targets:
            stage, stop_reason = "not_needed", "no_designated_targets"
        elif pending_reasons:
            stage = "pending"
            stop_reason = (
                "pending_technical" if any(item["code"] == "pending_technical" for item in pending_reasons)
                else "pending_comparison"
            )
        else:
            stage, stop_reason = "completed", "completed"
        result = {
            **binding, "artifact_type": "pure_reproduction",
            "references": reference_hashes, "targets": target_results,
            "additional_contributions": extras, "review_requests": math_requests,
            "decision": derive_reproduction_decision(
                target_results, extras, gate_id=config.gate_id, core_passed=core_passed,
                open_math=bool(math_requests),
            ),
            "execution": {
                "stage": stage, "stop_reason": stop_reason,
                "reference_ids": reference_ids,
                "checked_reference_ids": checked_reference_ids,
                "target_ids": [target["id"] for target in targets],
                "cancelled_target_ids": [] if core_passed else [target["id"] for target in targets],
                "report_ids": report_ids,
            },
            "pending_reasons": pending_reasons, "warnings": warnings, "generated_at": _utc_now(),
        }
        self.schemas.validate("pure_reproduction.schema.json", result)
        validate_reproduction_result(result, targets)
        if result_path.exists():
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        self.store.save(result_path, result)
        return result

    def run_strength(
        self,
        task_spec: TaskSpec,
        evaluation_case: EvaluationCase,
        *,
        core_result_path: Path,
        reproduction_result_path: Path,
        evaluation_id: str,
        run_dir: Path,
        config: StrengthRunConfig | None = None,
        artifact_version: int = 1,
        supersedes: str | None = None,
    ) -> dict[str, Any]:
        """Reuse frozen stages; optionally obtain a blind second assessment."""
        started = time.monotonic()
        config = config or StrengthRunConfig()
        result_path = run_dir / "conclusion_strength.toml"
        if result_path.exists():
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        task_spec.validate(allow_draft=task_spec.status == "draft")
        runtime = task_spec.runtime_payload(evaluation_case, self.config.protocol_version)
        if sha256_file(task_spec.path) != task_spec.sha256:
            raise ContractViolation("task spec changed after it was loaded")
        core = self.store.load(core_result_path)
        reproduction = self.store.load(reproduction_result_path)
        self.schemas.validate("correctness_completeness.schema.json", core)
        validate_whole_submission(core)
        self.schemas.validate("pure_reproduction.schema.json", reproduction)
        validate_annotation(runtime, core["annotation"])
        task_spec.validate_reproduction_scope()
        validate_reproduction_result(reproduction, task_spec.reproduction_targets)
        binding = {
            "protocol_version": STRENGTH_PROTOCOL, "artifact_type": "conclusion_strength",
            "evaluation_id": evaluation_id, "artifact_version": artifact_version,
            "supersedes": supersedes or "", "task_id": task_spec.task_id,
            "submission_id": evaluation_case.submission_id, "spec_id": task_spec.spec_id,
            "spec_sha256": task_spec.sha256,
            "candidate_sha256": sha256_file(evaluation_case.candidate_path),
            "core_result_sha256": sha256_file(core_result_path),
            "reproduction_result_sha256": sha256_file(reproduction_result_path),
        }
        for snapshot in (core, reproduction):
            for key in ("task_id", "submission_id", "spec_id", "spec_sha256", "candidate_sha256"):
                if snapshot.get(key) != binding[key]:
                    raise ContractViolation(f"upstream snapshot {key} does not match current case")
        if reproduction["core_result_sha256"] != binding["core_result_sha256"]:
            raise ContractViolation("reproduction snapshot belongs to a different core result")
        upstream_passed = (
            core["decision"]["math_status"] == core["decision"]["completion_status"] == "pass"
            and core["decision"]["zero_eligible"] == "not_eligible"
            and reproduction["decision"]["gate_status"] == "pass"
            and reproduction["decision"]["pure_reproduction"] in {"no", "not_applicable"}
        )
        items = task_spec.strength_view()
        warnings = ["draft_spec: experimental evaluation of an unfrozen spec"] if task_spec.status == "draft" else []
        materials = []
        def add_material(material_id: str, text: str) -> None:
            materials.append({
                "material_id": material_id, "line_count": max(1, len(text.splitlines())),
                "text": "\n".join(f"{i}: {line}" for i, line in enumerate(text.splitlines(), 1)),
            })
        for material_id, text in (("candidate", runtime["candidate"]["text"]),
                                  ("problem", task_spec.source_text("problem")),
                                  ("rubric", task_spec.source_text("rubric"))):
            add_material(material_id, text)
        references, unavailable = [], []
        if upstream_passed:
            for reference in task_spec.references:
                if "strength" not in reference.get("roles", ["strength"]):
                    continue
                if not reference.get("path"):
                    unavailable.append(reference["id"])
                    warnings.append(f"reference_unavailable: {reference['id']}")
                    continue
                material = task_spec.reference_material(reference["id"])
                add_material(material["id"], material["text"])
                references.append({"reference_id": material["id"], "sha256": material["sha256"]})
        for item in items:
            if not item["allowed_scores"]:
                warnings.append(f"score_metadata_unresolved: {item['id']}")
        role_path = self.schemas.schema_dir.parent / ".codex/agents/strength_checker.toml"
        runner_config = getattr(self.agent_runner, "config", None)
        checkpoint_data = {
            **binding, "references": references, "assessment_kinds": config.assessment_kinds,
            "checker_seconds": config.checker_seconds,
            "schema_sha256": sha256_file(self.schemas.schema_dir / "strength_check.schema.json"),
            "contract_sha256": sha256_file(role_path),
            "model": getattr(runner_config, "model", None) or "",
            "reasoning_effort": getattr(runner_config, "reasoning_effort", None) or "",
        }
        checkpoint = run_dir / "strength_state.toml"
        reports_dir = run_dir / "reports/strength"
        if checkpoint.exists():
            if self.store.load(checkpoint) != checkpoint_data:
                raise ContractViolation("strength checkpoint belongs to different inputs or configuration")
        else:
            if reports_dir.exists() and any(reports_dir.glob("*.json")):
                raise ContractViolation("strength reports have no input-binding checkpoint")
            self.store.save(checkpoint, checkpoint_data)
        common_view = {
            "task_id": task_spec.task_id, "submission_id": evaluation_case.submission_id,
            "materials": materials, "gates": task_spec.gates, "strength_items": items,
            "strength_levels": task_spec.raw.get("strength_levels", {}),
            "unavailable_reference_ids": unavailable,
            "core_result": {k: core[k] for k in ("annotation", "claim_reviews", "issues", "decision")},
            "reproduction_result": {k: reproduction[k] for k in ("decision", "targets", "additional_contributions")},
        }
        if "background_materials" in runtime:
            common_view["background_materials"] = runtime["background_materials"]
        reports, assessments, technical = [], [], []
        calls, reused = 0, 0
        if upstream_passed:
            for kind in config.assessment_kinds:
                view = {**common_view, "assessment_kind": kind}
                report_path = reports_dir / f"{kind}.json"
                call_started = time.monotonic()
                record = {"assessment_kind": kind, "status": "pending_technical", "report_id": "",
                          "elapsed_seconds": 0.0, "cached": False, "error_type": "", "basis": ""}
                try:
                    if report_path.exists():
                        payload = self.report_store.load(report_path)
                        self.schemas.validate("strength_check.schema.json", payload)
                        record["cached"] = True
                    else:
                        calls += 1
                        response = self._call_agent(
                            role="strength_checker", stage="strength",
                            schema_name="strength_check.schema.json", view=view,
                            prompt=(f"Produce the {kind} strength assessment from original materials. "
                                    "No other strength assessment is available to you. First assess task validity "
                                    "under the actual rubric; then score every assigned item if eligible. "
                                    "Use original line numbers, exact legal item scores and proved compatible "
                                    "comparisons. Preserve uncertainty and mathematical review requests. "
                                    "Return only the required assessment JSON, without total score or host decisions."),
                            deadline_seconds=config.checker_seconds, run_id=evaluation_id,
                        )
                        payload = dict(response.payload)
                    validate_strength_report(view, payload)
                    if report_path.exists():
                        reused += 1
                    else:
                        self.report_store.save(report_path, payload)
                    reports.append(payload)
                    record.update(status="completed", report_id=payload["report_id"])
                except AgentCapacityError:
                    raise  # Leave completed assessments available for the next attempt.
                except (AgentTimeout, AgentBackendError, ValueError) as exc:
                    record.update(error_type=type(exc).__name__, basis=str(exc))
                    technical.append({"code": "pending_technical", "item_ids": [],
                                      "basis": f"{kind}: {type(exc).__name__}: {exc}"})
                record["elapsed_seconds"] = time.monotonic() - call_started
                assessments.append(record)
        combined = combine_assessments(items, reports, config.assessment_kinds, upstream_passed=upstream_passed)
        strength_status = combined["decision"]["strength_status"]
        stage = (
            "not_run" if not upstream_passed else "completed"
            if combined["task_validity"]["status"] == "fail" or strength_status == "completed" else "pending"
        )
        result = {
            **binding, "references": references, "assessment_kinds": config.assessment_kinds,
            "assessments": assessments, **combined,
            "execution": {
                "stage": stage, "stop_reason": "upstream_not_passed" if not upstream_passed
                else "task_validity_failed" if combined["task_validity"]["status"] == "fail"
                else "completed" if stage == "completed" else "pending_assessment",
                "checker_calls": calls, "reused_reports": reused,
                "elapsed_seconds": time.monotonic() - started,
                "report_ids": [report["report_id"] for report in reports],
                "checked_item_ids": [i["item_id"] for i in combined["items"] if i["status"] != "not_run"],
                "cancelled_item_ids": [i["item_id"] for i in combined["items"] if i["status"] == "not_run"],
            }, "warnings": warnings, "generated_at": _utc_now(),
        }
        result["pending_reasons"].extend(technical)
        if not upstream_passed:
            result["pending_reasons"].append({"code": "upstream_not_passed", "item_ids": [],
                                               "basis": "core and pure-reproduction eligibility must pass"})
        self.schemas.validate("conclusion_strength.schema.json", result)
        validate_strength_result(result, items, reports, upstream_passed=upstream_passed)
        if result_path.exists():
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        self.store.save(result_path, result)
        return result

    def run_core(
        self,
        task_spec: TaskSpec,
        evaluation_case: EvaluationCase,
        *,
        evaluation_id: str,
        run_dir: Path,
        artifact_version: int = 1,
        supersedes: str | None = None,
        resume: bool = False,
        followups: tuple[dict[str, Any], ...] = (),
    ) -> dict[str, Any]:
        """Run the core slice from a canonical task spec and submission case."""

        result_path = run_dir / "correctness_completeness.toml"
        checkpoint_path = run_dir / "run_state.toml"
        if result_path.exists() and not (resume and self.config.web_search == "live"):
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        try:
            runtime_input = task_spec.runtime_payload(
                evaluation_case,
                self.config.protocol_version,
            )
        except TaskSpecError as exc:
            raise ContractViolation(str(exc)) from exc
        if resume:
            if not checkpoint_path.exists():
                raise ContractViolation(f"resume checkpoint does not exist: {checkpoint_path}")
            if self.store.load(checkpoint_path).get("math_policy") != MATH_POLICY:
                raise ContractViolation("use a fresh directory for a different math policy")
            state = self.resume(checkpoint_path)
            expected = RunState.from_task_spec(
                task_spec,
                evaluation_case,
                evaluation_id=evaluation_id,
                protocol_version=self.config.protocol_version,
                web_search=self.config.web_search,
            )
            for key in (
                "evaluation_id",
                "task_id",
                "submission_id",
                "spec_id",
                "spec_sha256",
                "candidate_sha256",
            ):
                if getattr(state, key) != getattr(expected, key):
                    raise ContractViolation(
                        f"resume checkpoint {key} does not match current evaluation"
                    )
            previous_path = result_path if result_path.is_file() else None
            history = run_dir / "history"
            if previous_path is None and self.config.web_search == "live" and (
                state.external_source_required or state.web_search == "live"
            ):
                previous_path = max(
                    history.glob("correctness_completeness.*.toml"),
                    key=lambda path: path.stat().st_mtime_ns, default=None,
                )
            previous_result = self.store.load(previous_path) if previous_path else None
            source_rerun = self.config.web_search == "live" and (
                state.external_source_required if previous_result is None
                else previous_result.get("external_source_required", state.external_source_required)
            )
            if previous_path == result_path and not source_rerun:
                raise ContractViolation(f"result snapshot already exists: {result_path}")
            if state.web_search != self.config.web_search:
                if not (
                    source_rerun
                    and state.web_search == "disabled"
                    and self.config.web_search == "live"
                ):
                    raise ContractViolation(
                        "resume checkpoint web_search mode changed without an external source rerun"
                    )
            source_module_ids = set(state.external_source_scope.get("module_ids", []))
            if source_rerun:
                if previous_result is not None:
                    self.schemas.validate("correctness_completeness.schema.json", previous_result)
                    for key in ("evaluation_id", "task_id", "submission_id", "spec_id", "spec_sha256", "candidate_sha256"):
                        if previous_result[key] != getattr(expected, key):
                            raise ContractViolation(f"previous core snapshot {key} does not match current evaluation")
                    source_module_ids.update(self._source_modules_from_snapshot(previous_result))
                    if previous_path == result_path:
                        history.mkdir(parents=True, exist_ok=True)
                        digest = sha256_file(result_path)[:12]
                        previous_path = history / f"correctness_completeness.{digest}.toml"
                        index = 2
                        while previous_path.exists():
                            previous_path = history / f"correctness_completeness.{digest}.{index}.toml"
                            index += 1
                        result_path.replace(previous_path)
                    artifact_version = max(artifact_version, previous_result["artifact_version"] + 1)
                    supersedes = str(previous_path)
                state.report_ids = []
                state.checked_scope = {"module_ids": [], "claim_ids": [], "requirement_ids": []}
                state.cancelled_scope = {"module_ids": [], "claim_ids": [], "requirement_ids": []}
                state.stop_reason = None
                # Preserve the source scope until this core attempt has a final snapshot.
                state.external_source_required = True
                state.external_source_scope["module_ids"] = sorted(source_module_ids)
                state.web_search = self.config.web_search
                state.transition("input_validated")
                self.save_state(state, checkpoint_path)
        else:
            state, checkpoint_path = self.prepare(
                task_spec,
                evaluation_case,
                evaluation_id=evaluation_id,
                run_dir=run_dir,
            )
            source_rerun = False
            source_module_ids = set()
        reports_dir = run_dir / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)

        resumed_modules: dict[str, AgentResponse] = {}
        if resume:
            annotation_response, resumed_modules = self._load_resume_reports(reports_dir)
            if annotation_response is None and (state.report_ids or source_rerun):
                raise ContractViolation(f"resume checkpoint has no annotation report in {reports_dir}")
            if source_rerun:
                resumed_modules = {
                    module_id: response
                    for module_id, response in resumed_modules.items()
                    if module_id not in source_module_ids
                }
        else:
            annotation_response = None

        if annotation_response is None:
            annotation_response = self._call_agent(
                role="annotation",
                stage="annotation",
                schema_name="annotation.schema.json",
                view={
                    "input": runtime_input,
                    "candidate_line_count": len(runtime_input["candidate"]["text"].splitlines()),
                },
                prompt=(
                    "Create one structural annotation for this frozen input. "
                    "Modules and claims must follow candidate text order, but the logical "
                    "target path may use a different order. Include the target claim exactly "
                    "once and put it at the end of target_path_claim_ids; every evidence "
                    "range must be within the candidate line count."
                ),
                deadline_seconds=self.config.annotation_seconds,
                run_id=evaluation_id,
            )
        annotation = normalize_compact_annotation(
            dict(annotation_response.payload),
            candidate_line_count=max(1, len(runtime_input["candidate"]["text"].splitlines())),
        )
        annotation_response = AgentResponse(
            annotation_response.report_id,
            annotation,
            {**annotation_response.metadata, "host_normalized": True},
        )
        validate_annotation(runtime_input, annotation)
        _, unmapped_ranges = annotation_coverage(runtime_input, annotation)
        self._record_report(annotation_response, reports_dir, state, checkpoint_path)
        state.transition("annotation")
        self.save_state(state, checkpoint_path)

        requirements = {item["id"]: item for item in runtime_input["requirements"]}
        # Requirements govern completeness. All submitted assertions govern correctness.
        requirement_results: dict[str, dict[str, Any]] = {}
        issues: list[dict[str, Any]] = []
        pending_reasons: list[dict[str, Any]] = []
        evidence_ledger: list[dict[str, Any]] = []
        checked_module_ids: list[str] = []
        checked_claim_ids: set[str] = set()
        checked_requirement_ids: set[str] = set()
        stop_reason: str | None = None
        math_stage = "completed"
        interface_stage = "not_needed"
        completeness_stage = "not_run"
        annotation_repair_count = 0
        preflight_repair_pending = False
        preflight_pending_code = "pending_math"
        preflight_pending_basis = ""
        preflight_trigger: dict[str, Any] | None = None
        preflight_repair_response: AgentResponse | None = None

        if unmapped_ranges:
            anchor_module_id = self._repair_anchor_module(
                annotation,
                unmapped_ranges,
            )
            anchor_claim_id = self._repair_anchor_claim(annotation, anchor_module_id)
            preflight_trigger = {
                "id": "host-unmapped-ranges",
                "claim_id": anchor_claim_id,
                "status": "uncertain",
                "issue_type": "annotation_gap",
                "basis": "Host found candidate ranges that the initial annotation did not map.",
                "evidence": list(unmapped_ranges),
                "affected_requirement_ids": list(requirements),
                "dimensions": {
                    "local_inference": "uncertain",
                    "dependency_support": "uncertain",
                    "conclusion_support": "uncertain",
                },
            }
            if annotation_repair_count < self.config.max_annotation_repairs:
                annotation_repair_count += 1
                try:
                    preflight_repair_response, repaired_annotation = (
                        self._call_annotation_repair(
                            runtime_input=runtime_input,
                            annotation=annotation,
                            module_id=anchor_module_id,
                            observation=preflight_trigger,
                            run_id=evaluation_id,
                            preflight=True,
                        )
                    )
                except AgentTimeout as exc:
                    preflight_repair_pending = True
                    preflight_pending_code = "pending_technical"
                    preflight_pending_basis = (
                        str(exc) or "annotation preflight repair deadline expired"
                    )
                else:
                    self._record_report(
                        preflight_repair_response,
                        reports_dir,
                        state,
                        checkpoint_path,
                    )
                    self._add_evidence(
                        evidence_ledger,
                        preflight_repair_response.report_id,
                        "agent_report",
                        preflight_repair_response.payload["basis"],
                        preflight_repair_response.payload["evidence"],
                    )
                    if preflight_repair_response.payload["outcome"] == "repaired":
                        _, repaired_unmapped_ranges = annotation_coverage(
                            runtime_input,
                            repaired_annotation,
                        )
                        if repaired_unmapped_ranges:
                            raise ContractViolation(
                                "preflight repair must resolve all initial unmapped_ranges"
                            )
                        annotation = repaired_annotation
                    else:
                        preflight_repair_pending = True
                        preflight_pending_basis = preflight_repair_response.payload["basis"]
            else:
                preflight_repair_pending = True
                preflight_pending_basis = "annotation repair budget is exhausted"

        claims = {claim["id"]: claim for claim in annotation["claims"]}
        modules = {module["id"]: module for module in annotation["modules"]}
        target_path = list(annotation["target_path_claim_ids"])
        target_module_ids = self._ordered_target_modules(annotation, target_path)
        target_module_set = set(target_module_ids)
        remaining_module_ids = [
            module_id for module_id in modules if module_id not in target_module_set
        ]

        claim_reviews = {claim_id: _empty_claim_review(claim) for claim_id, claim in claims.items()}

        if preflight_repair_pending and preflight_trigger is not None:
            preflight_issue_id = f"issue-{annotation_response.report_id}-unmapped"
            preflight_claim_ids = (
                [preflight_trigger["claim_id"]]
                if preflight_trigger.get("claim_id")
                else []
            )
            issues.append(
                {
                    "id": preflight_issue_id,
                    "kind": "annotation_gap",
                    "disposition": "unresolved",
                    "claim_ids": preflight_claim_ids,
                    "requirement_ids": preflight_trigger["affected_requirement_ids"],
                    "locations": preflight_trigger["evidence"],
                    "basis": preflight_pending_basis,
                    "substantive": "pending",
                    "target_impact": "not_assessed",
                    "discovery_report_ids": [annotation_response.report_id],
                    "confirmation_report_ids": [],
                }
            )
            for claim_id in preflight_claim_ids:
                claim_reviews[claim_id]["issue_ids"].append(preflight_issue_id)
            pending_reasons.append(
                {
                    "code": preflight_pending_code,
                    "basis": preflight_pending_basis,
                    "claim_ids": preflight_claim_ids,
                    "issue_ids": [preflight_issue_id],
                }
            )
            stop_reason = preflight_pending_code
            math_stage = "pending"

        def process_module_response(
            module_id: str,
            response: AgentResponse,
            *,
            allow_targeted_repair: bool = True,
        ) -> bool:
            nonlocal annotation, claims, modules, target_path
            nonlocal target_module_ids, stop_reason, math_stage, annotation_repair_count
            report = dict(response.payload)
            validate_math_report(
                runtime_input,
                annotation,
                report,
                expected_checker_kind="local",
                assigned_module_id=module_id,
            )
            source_observations = [
                observation
                for observation in report["observations"]
                if observation["issue_type"] == "external_source"
                and observation["status"] in {"error_candidate", "uncertain"}
            ]
            source_observation_ids = {observation["id"] for observation in source_observations}
            if source_observations:
                state.external_source_required = True
                state.external_source_scope["module_ids"] = sorted(
                    set(state.external_source_scope["module_ids"]) | {module_id}
                )
                state.external_source_scope["claim_ids"] = sorted(
                    set(state.external_source_scope["claim_ids"])
                    | {observation["claim_id"] for observation in source_observations}
                )
                state.external_source_scope["requirement_ids"] = sorted(
                    set(state.external_source_scope["requirement_ids"])
                    | {
                        requirement_id
                        for observation in source_observations
                        for requirement_id in observation.get("affected_requirement_ids", [])
                    }
                )
                self.save_state(state, checkpoint_path)
            self._record_report(response, reports_dir, state, checkpoint_path)
            if module_id not in checked_module_ids:
                checked_module_ids.append(module_id)
            state.checked_scope["module_ids"] = sorted(set(checked_module_ids))
            self.save_state(state, checkpoint_path)
            module_claim_ids = set(modules[module_id]["claim_ids"])
            observed_claim_ids: set[str] = set()
            for observation in report["observations"]:
                observed_claim_ids.add(observation["claim_id"])
                checked_claim_ids.add(observation["claim_id"])
                state.checked_scope["claim_ids"] = sorted(checked_claim_ids)
                self.save_state(state, checkpoint_path)
                claim_review = claim_reviews[observation["claim_id"]]
                claim_review["status"] = _merge_status(
                    claim_review["status"], observation["status"]
                )
                dimensions = observation["dimensions"]
                for key in ("local_inference", "dependency_support", "conclusion_support"):
                    claim_review[key] = _merge_dimension(claim_review[key], dimensions[key])
                claim_review["basis"] = self._append_basis(
                    claim_review["basis"], observation["basis"]
                )
                _merge_locations(claim_review["evidence"], observation["evidence"])
                claim_review["checked_by"] = sorted(
                    set(claim_review["checked_by"]) | {response.report_id}
                )
                self._add_evidence(
                    evidence_ledger,
                    response.report_id,
                    "agent_report",
                    observation["basis"],
                    observation["evidence"],
                )
                if (observation["status"] == "supported"
                        and ("supported" not in dimensions.values()
                             or any(value in {"uncertain", "error_candidate"} for value in dimensions.values()))):
                    # No issue will be created for this inconsistent observation.
                    # A separate, cleared issue on the same claim cannot resolve it.
                    math_stage = "pending"
                    pending_reasons.append({
                        "code": "pending_math", "claim_ids": [observation["claim_id"]],
                        "basis": "local report marks a claim supported with an unresolved dimension",
                    })
                if observation["status"] in {"error_candidate", "uncertain"}:
                    repair_response: AgentResponse | None = None
                    repair_basis: str | None = None
                    if (
                        self._requires_annotation_repair(annotation, observation)
                        and allow_targeted_repair
                        and annotation_repair_count < self.config.max_annotation_repairs
                    ):
                        annotation_repair_count += 1
                        try:
                            repair_response, repaired_annotation = self._call_annotation_repair(
                                runtime_input=runtime_input,
                                annotation=annotation,
                                module_id=module_id,
                                observation=observation,
                                run_id=evaluation_id,
                            )
                        except AgentTimeout as exc:
                            timeout_issue_id = f"issue-{response.report_id}-{observation['id']}"
                            timeout_issue = {
                                "id": timeout_issue_id,
                                "kind": "annotation_gap",
                                "disposition": "unresolved",
                                "claim_ids": [observation["claim_id"]],
                                "requirement_ids": observation.get(
                                    "affected_requirement_ids", []
                                ),
                                "locations": observation["evidence"],
                                "basis": observation["basis"],
                                "substantive": "pending",
                                "target_impact": "not_assessed",
                                "discovery_report_ids": [response.report_id],
                                "confirmation_report_ids": [],
                            }
                            issues.append(timeout_issue)
                            claim_review["issue_ids"].append(timeout_issue_id)
                            stop_reason = "pending_technical"
                            math_stage = "pending"
                            pending_reasons.append(
                                {
                                    "code": "pending_technical",
                                    "basis": str(exc) or "annotation repair deadline expired",
                                    "claim_ids": [observation["claim_id"]],
                                    "issue_ids": [timeout_issue_id],
                                }
                            )
                            return True
                        self._record_report(
                            repair_response,
                            reports_dir,
                            state,
                            checkpoint_path,
                        )
                        repair_basis = repair_response.payload["basis"]
                        self._add_evidence(
                            evidence_ledger,
                            repair_response.report_id,
                            "agent_report",
                            repair_basis,
                            repair_response.payload["evidence"],
                        )
                        if repair_response.payload["outcome"] == "repaired":
                            if {
                                module["id"] for module in repaired_annotation["modules"]
                            } != set(modules):
                                raise ContractViolation(
                                    "module-triggered annotation repair cannot add or remove a module"
                                )
                            repaired_target_modules = self._ordered_target_modules(
                                repaired_annotation,
                                repaired_annotation["target_path_claim_ids"],
                            )
                            if repaired_target_modules != target_module_ids:
                                raise ContractViolation(
                                    "targeted annotation repair cannot change target module scope"
                                )
                            annotation = repaired_annotation
                            claims = {
                                claim["id"]: claim for claim in annotation["claims"]
                            }
                            modules = {
                                module["id"]: module for module in annotation["modules"]
                            }
                            target_path = list(annotation["target_path_claim_ids"])
                            for claim_id, claim in claims.items():
                                claim_reviews.setdefault(
                                    claim_id,
                                    _empty_claim_review(claim),
                                )
                            repaired_claim_ids = {
                                claim_id
                                for claim_id in repair_response.payload["scope"]["claim_ids"]
                                if claim_id in claims
                                and claims[claim_id]["module_id"] == module_id
                            }
                            for repaired_claim_id in repaired_claim_ids:
                                previous_issue_ids = list(
                                    claim_reviews[repaired_claim_id]["issue_ids"]
                                )
                                claim_reviews[repaired_claim_id] = _empty_claim_review(
                                    claims[repaired_claim_id],
                                    basis="recheck after targeted annotation repair",
                                )
                                claim_reviews[repaired_claim_id]["issue_ids"] = previous_issue_ids
                            try:
                                repaired_response = self._call_module_agent(
                                    runtime_input,
                                    annotation,
                                    module_id,
                                    evaluation_id,
                                )
                            except AgentTimeout as exc:
                                stop_reason = "pending_technical"
                                math_stage = "pending"
                                pending_reasons.append(
                                    {
                                        "code": "pending_technical",
                                        "basis": str(exc)
                                        or "module recheck deadline expired",
                                        "claim_ids": sorted(repaired_claim_ids),
                                    }
                                )
                                return True
                            return process_module_response(
                                module_id,
                                repaired_response,
                                allow_targeted_repair=False,
                            )
                    issue = {
                        "id": f"issue-{response.report_id}-{observation['id']}",
                        "kind": _issue_kind(observation["issue_type"]),
                        "disposition": "unresolved",
                        "claim_ids": [observation["claim_id"]],
                        "requirement_ids": observation.get("affected_requirement_ids", []),
                        "locations": observation["evidence"],
                        "basis": (
                            f"{observation['basis']}; {repair_basis}"
                            if repair_basis
                            else observation["basis"]
                        ),
                        "substantive": "pending",
                        "target_impact": "not_assessed",
                        "discovery_report_ids": [response.report_id],
                        "confirmation_report_ids": (
                            [repair_response.report_id]
                            if repair_response is not None
                            else []
                        ),
                        "external_source_required": observation["id"] in source_observation_ids,
                    }
                    issues.append(issue)
                    claim_review["issue_ids"].append(issue["id"])
                    # Claim evidence suffices even with no mandatory requirement IDs.
                    should_confirm = observation["issue_type"] != "annotation_gap"
                    if should_confirm:
                        try:
                            confirmed = self._confirm_issue(
                                runtime_input=runtime_input,
                                annotation=annotation,
                                issue=issue,
                                observation=observation,
                                discovery_report=report,
                                run_id=evaluation_id,
                                reports_dir=reports_dir,
                                state=state,
                                checkpoint_path=checkpoint_path,
                                evidence_ledger=evidence_ledger,
                            )
                        except AgentTimeout as exc:
                            stop_reason = "pending_technical"
                            math_stage = "pending"
                            pending_reasons.append(
                                {
                                    "code": "pending_technical",
                                    "basis": str(exc) or "decisive checker deadline expired",
                                    "claim_ids": issue["claim_ids"],
                                    "issue_ids": [issue["id"]],
                                }
                            )
                            return True
                        if confirmed:
                            stop_reason = MATH_ZERO
                            math_stage = "completed"
                            return True
                    if issue["disposition"] == "unresolved":
                        math_stage = "pending"
                        if not issue["external_source_required"]:
                            pending_reasons.append({
                                "code": "pending_math",
                                "basis": issue["basis"],
                                "claim_ids": issue["claim_ids"],
                                "issue_ids": [issue["id"]],
                            })
            missing_claims = module_claim_ids - observed_claim_ids
            if missing_claims:
                for claim_id in sorted(missing_claims):
                    claim_reviews[claim_id]["basis"] = "module report did not observe this claim"
                    pending_reasons.append({
                        "code": "pending_math", "claim_ids": [claim_id],
                        "basis": "module report did not observe this claim",
                    })
                    math_stage = "pending"
            return False

        # Start on the principal route. Any independently confirmed error can stop the run.
        if stop_reason is None:
            for module_id in target_module_ids:
                try:
                    response = resumed_modules.get(module_id)
                    if response is None:
                        response = self._call_module_agent(
                            runtime_input, annotation, module_id, evaluation_id
                        )
                except AgentTimeout as exc:
                    stop_reason = "pending_technical"
                    math_stage = "pending"
                    pending_reasons.append(
                        {
                            "code": "pending_technical",
                            "basis": str(exc) or "module checker deadline expired",
                        }
                    )
                    break
                if process_module_response(module_id, response):
                    break

        if stop_reason is None and remaining_module_ids:
            responses: dict[str, AgentResponse] = {}
            responses.update(
                {
                    module_id: resumed_modules[module_id]
                    for module_id in remaining_module_ids
                    if module_id in resumed_modules
                }
            )
            for module_id in remaining_module_ids:
                if module_id in responses:
                    if process_module_response(module_id, responses[module_id]):
                        break
            if stop_reason is not None:
                remaining_module_ids = []
            uncached_module_ids = [
                module_id for module_id in remaining_module_ids if module_id not in responses
            ]
            if stop_reason is not None:
                uncached_module_ids = []
            workers = max(1, min(self.config.max_parallel_module_checkers, len(uncached_module_ids)))
            if workers == 1:
                for module_id in uncached_module_ids:
                    try:
                        responses[module_id] = self._call_module_agent(
                            runtime_input, annotation, module_id, evaluation_id
                        )
                    except AgentTimeout as exc:
                        stop_reason = "pending_technical"
                        math_stage = "pending"
                        pending_reasons.append(
                            {
                                "code": "pending_technical",
                                "basis": str(exc) or "module checker deadline expired",
                            }
                        )
                        break
            else:
                with ThreadPoolExecutor(max_workers=workers) as executor:
                    futures = {
                        executor.submit(
                            self._call_module_agent,
                            runtime_input,
                            annotation,
                            module_id,
                            evaluation_id,
                        ): module_id
                        for module_id in uncached_module_ids
                    }
                    for future, module_id in ((future, futures[future]) for future in futures):
                        try:
                            responses[module_id] = future.result()
                        except AgentCapacityError:
                            for remaining in futures:
                                remaining.cancel()
                            raise
                        except AgentTimeout as exc:
                            stop_reason = "pending_technical"
                            math_stage = "pending"
                            pending_reasons.append(
                                {
                                    "code": "pending_technical",
                                    "basis": str(exc) or "module checker deadline expired",
                                }
                            )
                            break
            if stop_reason is None:
                for module_id in uncached_module_ids:
                    if process_module_response(module_id, responses[module_id]):
                        break

        # A later stage may discover a concern that was not in the initial map.
        # Keep the original discovery, including its report ID, apart from the decision.
        for entry in followups:
            if stop_reason is not None:
                break
            discovery = entry["report_id"]
            candidate_locations = [e for e in entry["evidence"] if e["material_id"] == "candidate"]
            mapped = [cid for cid in entry["claim_ids"] if cid in claims]
            if not mapped:
                # No fabricated mandatory requirement or claim for an unmapped passage.
                pending_reasons.append({"code": "pending_math", "basis": entry["basis"]})
                math_stage = "pending"
                continue
            issue = {
                "id": "late-" + entry["key"], "kind": "math_error",
                "disposition": "unresolved", "claim_ids": mapped, "requirement_ids": [],
                "locations": candidate_locations, "basis": entry["basis"],
                "substantive": "pending", "target_impact": "not_assessed",
                "discovery_report_ids": [discovery], "confirmation_report_ids": [],
            }
            issues.append(issue)
            for cid in mapped:
                claim_reviews[cid]["issue_ids"].append(issue["id"])
            state.add_report(discovery)
            self._add_evidence(evidence_ledger, discovery, "agent_report", entry["basis"],
                               candidate_locations)
            try:
                confirmed = self._confirm_issue(
                    runtime_input=runtime_input, annotation=annotation, issue=issue,
                    observation=entry, discovery_report=entry, run_id=evaluation_id,
                    reports_dir=reports_dir, state=state, checkpoint_path=checkpoint_path,
                    evidence_ledger=evidence_ledger,
                )
            except AgentTimeout as exc:
                math_stage = "pending"
                stop_reason = "pending_technical"
                pending_reasons.append({"code": "pending_technical", "basis": str(exc) or "review timeout"})
                break
            if confirmed:
                stop_reason = MATH_ZERO
            elif issue["disposition"] == "unresolved":
                math_stage = "pending"
                pending_reasons.append({"code": "pending_math", "basis": issue["basis"],
                                        "issue_ids": [issue["id"]], "claim_ids": mapped})

        state.transition("math")
        self.save_state(state, checkpoint_path)

        if stop_reason is None:
            if len(modules) > 1:
                unresolved_interface = any(
                    i["disposition"] == "unresolved" and i["kind"] == "dependency"
                    for i in issues
                )
                interface_stage = "pending" if unresolved_interface else "completed"

            for requirement_id in requirements:
                if stop_reason is not None:
                    break
                try:
                    response = self._call_completeness_agent(
                        runtime_input,
                        annotation,
                        {requirement_id},
                        evaluation_id,
                    )
                except AgentTimeout as exc:
                    stop_reason = "pending_technical"
                    completeness_stage = "pending"
                    pending_reasons.append(
                        {
                            "code": "pending_technical",
                            "basis": str(exc) or "completeness checker deadline expired",
                            "requirement_ids": [requirement_id],
                        }
                    )
                    break
                report = dict(response.payload)
                validate_completeness_report(
                    runtime_input,
                    annotation,
                    report,
                    {requirement_id},
                )
                self._record_report(response, reports_dir, state, checkpoint_path)
                observation = report["observations"][0]
                checked_requirement_ids.add(requirement_id)
                requirement_results[requirement_id] = {
                    "requirement_id": requirement_id,
                    "status": observation["status"],
                    "basis": observation["basis"],
                    "evidence": observation["evidence"],
                    "support_claim_ids": observation["support_claim_ids"],
                    "checked_by": [response.report_id],
                }
                self._add_evidence(
                    evidence_ledger,
                    response.report_id,
                    "agent_report",
                    observation["basis"],
                    observation["evidence"],
                )
                source_requirement = requirements[requirement_id]
                if (
                    source_requirement["mandatory"]
                    and observation["status"] == "not_met"
                ):
                    issue = {
                        "id": f"issue-{response.report_id}-{requirement_id}-missing",
                        "kind": "missing_requirement",
                        "disposition": "confirmed",
                        "claim_ids": observation["support_claim_ids"],
                        "requirement_ids": [requirement_id],
                        "locations": observation["evidence"],
                        "basis": observation["basis"],
                        "substantive": "not_applicable",
                        "target_impact": "not_assessed",
                        "discovery_report_ids": [response.report_id],
                        "confirmation_report_ids": [response.report_id],
                    }
                    issues.append(issue)
                    if self.config.early_stop_on_mandatory_requirement_missing:
                        stop_reason = "mandatory_requirement_missing"
                        break
                elif observation["status"] == "pending" and source_requirement["mandatory"]:
                    pending_reasons.append(
                        {
                            "code": "pending_requirement",
                            "basis": observation["basis"],
                            "requirement_ids": [requirement_id],
                        }
                    )
            if stop_reason is None:
                completeness_stage = "completed"
            else:
                completeness_stage = "pending"

        if stop_reason == MATH_ZERO:
            completeness_stage = "not_run"
            if len(modules) > 1:
                interface_stage = "not_run"
        elif stop_reason == "mandatory_requirement_missing":
            completeness_stage = "pending"

        all_requirements = []
        for requirement_id in requirements:
            if requirement_id not in requirement_results:
                requirement_results[requirement_id] = {
                    "requirement_id": requirement_id,
                    "status": "not_run",
                    "basis": "cancelled after early stop",
                    "evidence": [],
                    "support_claim_ids": [],
                    "checked_by": [],
                }
            all_requirements.append(requirement_results[requirement_id])

        if stop_reason is not None:
            for review in claim_reviews.values():
                if not review["checked_by"]:
                    review["basis"] = "cancelled after early stop"

        math_status = self._derive_math_status(
            issues,
            pending_reasons,
            claim_reviews,
            stop_reason,
            interface_stage,
        )
        completion_status = self._derive_completion_status(
            requirements,
            requirement_results,
            stop_reason,
        )
        if stop_reason is None:
            if math_status == "fail":
                stop_reason = MATH_ZERO
            elif math_status == "pending":
                stop_reason = "pending_math"
            elif completion_status == "pending":
                stop_reason = "pending_requirement"
        zero_eligible, zero_reasons = self._derive_zero(
            math_status, completion_status, issues
        )
        unresolved_source_issues = [
            issue
            for issue in issues
            if issue.get("external_source_required")
            and issue["disposition"] == "unresolved"
        ]
        for issue in unresolved_source_issues:
            pending_reasons.append({
                "code": "pending_source",
                "basis": issue["basis"],
                "claim_ids": issue["claim_ids"],
                "issue_ids": [issue["id"]],
            })
        if zero_eligible == "pending" and not pending_reasons:
            pending_reasons.append(
                {
                    "code": "pending_math" if math_status == "pending" else "pending_requirement",
                    "basis": "a required core decision remains unresolved",
                }
            )

        state.external_source_required = bool(unresolved_source_issues)
        if state.external_source_required:
            claim_to_module = {claim["id"]: claim["module_id"] for claim in annotation["claims"]}
            state.external_source_scope = {
                "module_ids": sorted({
                    claim_to_module[claim_id]
                    for issue in unresolved_source_issues
                    for claim_id in issue["claim_ids"]
                    if claim_id in claim_to_module
                }),
                "claim_ids": sorted({
                    claim_id
                    for issue in unresolved_source_issues
                    for claim_id in issue["claim_ids"]
                }),
                "requirement_ids": sorted({
                    requirement_id
                    for issue in unresolved_source_issues
                    for requirement_id in issue["requirement_ids"]
                }),
            }
        else:
            state.external_source_scope = {
                "module_ids": [], "claim_ids": [], "requirement_ids": []
            }

        checked_scope = {
            "module_ids": checked_module_ids,
            "claim_ids": sorted(checked_claim_ids),
            "requirement_ids": sorted(checked_requirement_ids),
        }
        cancelled_scope = self._cancelled_scope(
            annotation,
            requirements,
            checked_module_ids,
            checked_claim_ids,
            checked_requirement_ids,
            stop_reason,
        )
        state.checked_scope = checked_scope
        state.cancelled_scope = cancelled_scope
        state.stop_reason = stop_reason or "completed"

        result = {
            "protocol_version": runtime_input["protocol_version"],
            "math_policy": MATH_POLICY,
            "artifact_type": "correctness_completeness",
            "evaluation_id": evaluation_id,
            "artifact_version": artifact_version,
            "supersedes": supersedes,
            "task_id": runtime_input["task_id"],
            "submission_id": runtime_input["submission_id"],
            "spec_id": task_spec.spec_id,
            "spec_sha256": task_spec.sha256,
            "candidate_sha256": state.candidate_sha256,
            "external_source_required": state.external_source_required,
            "annotation": annotation,
            "target_claim_id": annotation["target_claim_id"],
            "claim_reviews": list(claim_reviews.values()),
            "requirements": all_requirements,
            "issues": issues,
            "pending_reasons": pending_reasons,
            "decision": {
                "math_status": math_status,
                "completion_status": completion_status,
                "zero_eligible": zero_eligible,
                "zero_reasons": zero_reasons,
                "basis": self._decision_basis(math_status, completion_status, stop_reason),
                "decisive_issue_ids": [
                    issue["id"]
                    for issue in issues
                    if issue["confirmation_report_ids"]
                    and issue["disposition"] in {"confirmed", "non_blocking"}
                ],
                "zero_checks": self._zero_checks_from_issues(issues),
            },
            "execution": {
                "stop_reason": state.stop_reason,
                "checked_scope": checked_scope,
                "cancelled_scope": cancelled_scope,
                "report_ids": list(state.report_ids),
                "stages": {
                    "annotation": "completed",
                    "math": math_stage,
                    "interface": interface_stage,
                    "completeness": completeness_stage,
                },
            },
            "evidence_ledger": evidence_ledger,
            "generated_at": _utc_now(),
        }
        validate_external_source_marker(result)
        validate_whole_submission(result)
        self.schemas.validate("correctness_completeness.schema.json", result)
        result_path = run_dir / "correctness_completeness.toml"
        if result_path.exists():
            raise ContractViolation(f"result snapshot already exists: {result_path}")
        self.store.save(result_path, result)
        state.transition("finalized")
        self.save_state(state, checkpoint_path)
        return result

    def _call_agent(
        self,
        *,
        role: str,
        stage: str,
        schema_name: str,
        view: Mapping[str, Any],
        prompt: str,
        deadline_seconds: int,
        run_id: str,
    ) -> AgentResponse:
        response = self.agent_runner.run(
            AgentRequest(
                role=role,
                view=view,
                prompt=f"{MATH_POLICY}: {MATH_INSTRUCTION}\n{prompt}",
                deadline_seconds=deadline_seconds,
                run_id=run_id,
                stage=stage,
                schema_name=schema_name,
            )
        )
        if not response.report_id or not isinstance(response.payload, Mapping):
            raise ContractViolation("agent response must contain a report_id and object payload")
        payload = dict(response.payload)
        self.schemas.validate(schema_name, payload)
        if schema_name != "annotation.schema.json" and payload.get("report_id") != response.report_id:
            raise ContractViolation("AgentResponse.report_id must match report payload report_id")
        backend_call_id = response.metadata.get("call_id")
        if isinstance(backend_call_id, str) and backend_call_id and payload.get("report_id"):
            unique_report_id = f"{response.report_id}-{backend_call_id}"
            payload["report_id"] = unique_report_id
            return AgentResponse(unique_report_id, payload, response.metadata)
        return AgentResponse(response.report_id, payload, response.metadata)

    def _record_report(
        self,
        response: AgentResponse,
        reports_dir: Path,
        state: RunState,
        checkpoint_path: Path,
    ) -> None:
        if response.report_id in state.report_ids:
            path = reports_dir / f"{_safe_filename(response.report_id)}.json"
            if path.is_file() and self.report_store.load(path) == dict(response.payload):
                return
            raise ContractViolation(f"duplicate report_id with different payload: {response.report_id}")
        path = reports_dir / f"{_safe_filename(response.report_id)}.json"
        if path.exists():
            if self.report_store.load(path) != dict(response.payload):
                raise ContractViolation(f"existing report differs from resumed receipt: {path}")
        else:
            self.report_store.save(path, dict(response.payload))
        state.add_report(response.report_id)
        self.save_state(state, checkpoint_path)

    @staticmethod
    def _requires_annotation_repair(
        annotation: dict[str, Any], observation: dict[str, Any]
    ) -> bool:
        if observation["issue_type"] != "annotation_gap":
            return False
        if not any("range" in module for module in annotation["modules"]):
            return True
        claim = next(
            (item for item in annotation["claims"] if item["id"] == observation["claim_id"]),
            None,
        )
        if claim is None:
            return True
        claim_locations = annotation_claim_locations(annotation, claim)
        for observed_location in observation["evidence"]:
            for observed_start, observed_end in observed_location["ranges"]:
                if not any(
                    location["material_id"] == observed_location["material_id"]
                    and any(
                        start <= observed_start
                        and observed_end <= end
                        for start, end in location["ranges"]
                    )
                    for location in claim_locations
                ):
                    return True
        return False

    @staticmethod
    def _repair_anchor_module(
        annotation: dict[str, Any],
        locations: list[dict[str, Any]],
    ) -> str | None:
        best: tuple[int, int, str] | None = None
        for gap_location in locations:
            for gap_start, gap_end in gap_location["ranges"]:
                for index, module in enumerate(annotation["modules"]):
                    module_location = annotation_module_locations(annotation, module)[0]
                    if module_location["material_id"] != gap_location["material_id"]:
                        continue
                    module_start, module_end = module_location["ranges"][0]
                    if module_start <= gap_end and gap_start <= module_end:
                        return module["id"]
                    distance = (
                        module_start - gap_end
                        if gap_end < module_start
                        else gap_start - module_end
                    )
                    candidate = (distance, index, module["id"])
                    if best is None or candidate[:2] < best[:2]:
                        best = candidate
        return best[2] if best is not None else None

    @staticmethod
    def _repair_anchor_claim(
        annotation: dict[str, Any],
        module_id: str | None,
    ) -> str | None:
        if module_id is None:
            return None
        for module in annotation["modules"]:
            if module["id"] == module_id and module["claim_ids"]:
                return module["claim_ids"][0]
        return None

    def _call_annotation_repair(
        self,
        *,
        runtime_input: dict[str, Any],
        annotation: dict[str, Any],
        module_id: str | None,
        observation: dict[str, Any],
        run_id: str,
        preflight: bool = False,
    ) -> tuple[AgentResponse, dict[str, Any]]:
        module_map = {module["id"]: module for module in annotation["modules"]}
        claim_map = {claim["id"]: claim for claim in annotation["claims"]}
        scope_claim_ids: set[str] = set()
        if module_id is not None:
            module = module_map[module_id]
            scope_claim_ids.update(module["claim_ids"])
        observation_claim_id = observation.get("claim_id")
        if observation_claim_id:
            scope_claim_ids.add(observation_claim_id)
        dependencies = annotation.get("dependencies", [])
        boundary_claim_ids = {
            dependency["from_claim_id"]
            for dependency in dependencies
            if dependency["from_claim_id"] in scope_claim_ids
            or dependency["to_claim_id"] in scope_claim_ids
        }
        scope_claim_ids.update(boundary_claim_ids)
        scope_requirement_ids = set(observation.get("affected_requirement_ids", []))
        for requirement in annotation["requirements"]:
            if set(requirement["claim_ids"]) & scope_claim_ids:
                scope_requirement_ids.add(requirement["requirement_id"])
        if preflight and not scope_requirement_ids:
            scope_requirement_ids = {
                requirement["requirement_id"]
                for requirement in annotation["requirements"]
            }
        scope_locations = list(observation["evidence"])
        scoped_module_ids = {module_id} if module_id is not None else set()
        scoped_modules = [
            item for item in annotation["modules"] if item["id"] in scoped_module_ids
        ]
        scoped_claims = [
            item for item in annotation["claims"] if item["id"] in scope_claim_ids
        ]
        scoped_dependencies = [
            item
            for item in dependencies
            if item["from_claim_id"] in scope_claim_ids
            or item["to_claim_id"] in scope_claim_ids
        ]
        scoped_requirements = [
            item
            for item in annotation["requirements"]
            if item["requirement_id"] in scope_requirement_ids
        ]
        scope = {
            "module_ids": sorted(scoped_module_ids),
            "claim_ids": sorted(scope_claim_ids),
            "requirement_ids": sorted(scope_requirement_ids),
            "locations": scope_locations,
        }
        view = {
            **_problem_view(runtime_input),
            "requirements": [
                item
                for item in runtime_input["requirements"]
                if item["id"] in scope_requirement_ids
            ],
            "candidate_excerpts": self._candidate_excerpts(
                runtime_input,
                scope_locations,
            ),
            "base_annotation_digest": annotation_digest(annotation),
            "base_annotation_scope": {
                "target_claim_id": annotation["target_claim_id"],
                "target_path_claim_ids": annotation["target_path_claim_ids"],
                "modules": scoped_modules,
                "claims": scoped_claims,
                "dependencies": scoped_dependencies,
                "requirements": scoped_requirements,
            },
            "repair_scope": scope,
            "trigger": observation,
            "preflight": preflight,
        }
        response = self._call_agent(
            role="annotation_repair",
            stage="annotation",
            schema_name="annotation_repair.schema.json",
            view=view,
            prompt=(
                f"Repair only the annotation gap in module {module_id}."
                if module_id is not None
                else "Repair only the annotation gap in the supplied unmapped ranges."
            ),
            deadline_seconds=self.config.annotation_repair_seconds,
            run_id=run_id,
        )
        repaired_annotation = validate_annotation_repair(
            runtime_input,
            annotation,
            dict(response.payload),
        )
        return response, repaired_annotation

    @staticmethod
    def _candidate_excerpts(
        runtime_input: dict[str, Any],
        locations: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        materials = {
            material["material_id"]: material
            for material in [
                runtime_input["problem"],
                runtime_input["candidate"],
                *runtime_input.get("background_materials", []),
            ]
        }
        excerpts: list[dict[str, Any]] = []
        for location in locations:
            material = materials[location["material_id"]]
            lines = material["text"].splitlines()
            selected: list[str] = []
            for start, end in location["ranges"]:
                selected.extend(
                    f"{line_number}: {lines[line_number - 1]}"
                    for line_number in range(start, end + 1)
                )
            excerpts.append(
                {
                    "material_id": location["material_id"],
                    "ranges": location["ranges"],
                    "text": "\n".join(selected),
                }
            )
        return excerpts

    def _call_module_agent(
        self,
        runtime_input: dict[str, Any],
        annotation: dict[str, Any],
        module_id: str,
        run_id: str,
    ) -> AgentResponse:
        module = next(item for item in annotation["modules"] if item["id"] == module_id)
        claim_map = {claim["id"]: claim for claim in annotation["claims"]}
        view = {
            **_problem_view(runtime_input),
            "requirements": runtime_input["requirements"],
            "candidate": runtime_input["candidate"],
            "candidate_line_count": len(runtime_input["candidate"]["text"].splitlines()),
            "module": module,
            "claims": [claim_map[claim_id] for claim_id in module["claim_ids"]],
            "dependencies": [],
            "assigned_module_id": module_id,
        }
        return self._call_agent(
            role="module_checker",
            stage="math",
            schema_name="math_check.schema.json",
            view=view,
            prompt=f"Check assigned proof module {module_id} and return a local math report.",
            deadline_seconds=self.config.math_seconds,
            run_id=run_id,
        )

    def _call_completeness_agent(
        self,
        runtime_input: dict[str, Any],
        annotation: dict[str, Any],
        requirement_ids: set[str],
        run_id: str,
    ) -> AgentResponse:
        requirement_map = {item["id"]: item for item in runtime_input["requirements"]}
        links = {
            item["requirement_id"]: item
            for item in annotation["requirements"]
            if item["requirement_id"] in requirement_ids
        }
        claim_ids = {claim_id for link in links.values() for claim_id in link["claim_ids"]}
        view = {
            **_problem_view(runtime_input),
            "candidate": runtime_input["candidate"],
            "candidate_line_count": len(runtime_input["candidate"]["text"].splitlines()),
            "requirements": [requirement_map[requirement_id] for requirement_id in requirement_ids],
            "annotation_requirement_links": list(links.values()),
            "supporting_claim_ids": sorted(claim_ids),
        }
        return self._call_agent(
            role="completeness_checker",
            stage="completeness",
            schema_name="completeness_check.schema.json",
            view=view,
            prompt="Check only the assigned requirements for completeness.",
            deadline_seconds=self.config.completeness_seconds,
            run_id=run_id,
        )

    def _confirm_issue(
        self,
        *,
        runtime_input: dict[str, Any],
        annotation: dict[str, Any],
        issue: dict[str, Any],
        observation: dict[str, Any],
        discovery_report: dict[str, Any],
        run_id: str,
        reports_dir: Path,
        state: RunState,
        checkpoint_path: Path,
        evidence_ledger: list[dict[str, Any]],
    ) -> bool:
        goal_requirement_ids = {
            requirement["id"] for requirement in runtime_input["requirements"]
        }
        affected = set(issue["claim_ids"]) | set(annotation["target_path_claim_ids"])
        view = {
            **_problem_view(runtime_input),
            "candidate": runtime_input["candidate"],
            "annotation": {
                "target_claim_id": annotation["target_claim_id"],
                "target_path_claim_ids": annotation["target_path_claim_ids"],
                "claims": [claim for claim in annotation["claims"] if claim["id"] in affected],
                "dependencies": annotation.get("dependencies", []),
            },
            "target_requirements": [
                requirement
                for requirement in runtime_input["requirements"]
                if requirement["id"] in goal_requirement_ids
            ],
            "target_requirement_ids": sorted(goal_requirement_ids),
            "concern": observation,
            "discovery_report": discovery_report,
            "affected_requirement_ids": issue["requirement_ids"],
        }
        response = self._call_agent(
            role="decisive_checker",
            stage="math",
            schema_name="math_check.schema.json",
            view=view,
            prompt=f"Independently assess concern {issue['id']}.",
            deadline_seconds=self.config.math_seconds,
            run_id=run_id,
        )
        validate_math_report(
            runtime_input,
            annotation,
            dict(response.payload),
            expected_checker_kind="decisive",
        )
        self._record_report(response, reports_dir, state, checkpoint_path)
        payload = response.payload
        if not set(issue["discovery_report_ids"]) <= set(payload["independent_of_report_ids"]):
            raise ContractViolation("decisive review is not bound to the discovery report")
        if not set(issue["claim_ids"]) <= set(payload["scope"]["claim_ids"]):
            raise ContractViolation("decisive report omits the disputed claim")
        assessment = payload["decisive_assessment"]
        if not any(e["material_id"] == "candidate" for e in assessment["evidence"]):
            raise ContractViolation("decisive review needs original candidate evidence")
        issue["confirmation_report_ids"] = [response.report_id]
        issue["requirement_ids"] = sorted(
            set(issue["requirement_ids"]) |
            set(assessment["affected_requirement_ids"])
        )
        issue["substantive"] = assessment["substantive"]
        issue["basis"] = assessment["basis"]
        _merge_locations(issue["locations"], assessment["evidence"])
        self._add_evidence(
            evidence_ledger,
            response.report_id,
            "agent_report",
            assessment["basis"],
            assessment["evidence"],
        )
        verdict = assessment["verdict"]
        if verdict == "pending" or (verdict == "confirmed" and issue["substantive"] == "pending"):
            issue["disposition"] = "unresolved"
        elif verdict == "confirmed" and issue["substantive"] == "yes":
            issue["disposition"] = "confirmed"
        else:
            issue["substantive"] = "no"
            issue["disposition"] = "non_blocking"
        return is_math_zero(issue) and self.config.early_stop_on_math_error

    @staticmethod
    def _ordered_target_modules(annotation: dict[str, Any], target_path: list[str]) -> list[str]:
        module_by_claim = {claim["id"]: claim["module_id"] for claim in annotation["claims"]}
        ordered: list[str] = []
        for claim_id in target_path:
            module_id = module_by_claim[claim_id]
            if module_id not in ordered:
                ordered.append(module_id)
        return ordered

    @staticmethod
    def _append_basis(current: str, addition: str) -> str:
        if current == "claim was not run":
            return addition
        if addition in current:
            return current
        return f"{current}; {addition}"

    @staticmethod
    def _add_evidence(
        ledger: list[dict[str, Any]],
        report_id: str,
        source_type: str,
        summary: str,
        locations: list[dict[str, Any]],
    ) -> None:
        if not locations:
            return
        ledger.append(
            {
                "id": f"evidence-{report_id}-{len(ledger) + 1}",
                "source_type": source_type,
                "summary": summary,
                "locations": locations,
            }
        )

    @staticmethod
    def _derive_math_status(
        issues: list[dict[str, Any]],
        pending_reasons: list[dict[str, Any]],
        claim_reviews: dict[str, dict[str, Any]],
        stop_reason: str | None,
        interface_stage: str,
    ) -> str:
        if any(is_math_zero(i) for i in issues):
            return "fail"
        if (
            not claim_reviews
            or any(i["disposition"] == "unresolved" for i in issues)
            or any(not r["checked_by"] for r in claim_reviews.values())
            or interface_stage == "pending"
            or any(r["code"] == "pending_math" for r in pending_reasons)
            or stop_reason == "pending_technical"
        ):
            return "pending"
        return "pass"

    @staticmethod
    def _derive_completion_status(
        requirements: dict[str, dict[str, Any]],
        results: dict[str, dict[str, Any]],
        stop_reason: str | None,
    ) -> str:
        if stop_reason == MATH_ZERO:
            return "pending"
        for requirement_id, requirement in requirements.items():
            if not requirement["mandatory"]:
                continue
            result = results.get(requirement_id)
            if result is None or result["status"] == "not_run":
                return "pending"
            if result["status"] == "not_met":
                return "fail"
            if result["status"] == "pending":
                return "pending"
        return "fail" if stop_reason == "mandatory_requirement_missing" else "pass"

    @staticmethod
    def _derive_zero(
        math_status: str,
        completion_status: str,
        issues: list[dict[str, Any]],
    ) -> tuple[str, list[str]]:
        if any(is_math_zero(i) for i in issues):
            return "eligible", [MATH_ZERO]
        if any(
            issue["kind"] == "missing_requirement" and issue["disposition"] == "confirmed"
            for issue in issues
        ):
            return "eligible", ["mandatory_requirement_missing"]
        if math_status == "pending" or completion_status == "pending":
            return "pending", []
        return "not_eligible", []

    @staticmethod
    def _zero_checks_from_issues(issues: list[dict[str, Any]]) -> list[dict[str, Any]]:
        checks: list[dict[str, Any]] = []
        for issue in issues:
            if not issue["confirmation_report_ids"]:
                continue
            if issue["kind"] == "missing_requirement":
                repair_test = "not_applicable"
                cut_test = "not_applicable"
                eligible = "eligible" if issue["disposition"] == "confirmed" else "not_eligible"
            else:
                repair_test = {
                    "yes": "substantive",
                    "no": "non_substantive",
                    "pending": "pending",
                    "not_applicable": "not_applicable",
                }[issue["substantive"]]
                cut_test = "not_applicable"
                eligible = (
                    "eligible"
                    if is_math_zero(issue)
                    else "pending"
                    if issue["disposition"] == "unresolved"
                    else "not_eligible"
                )
            checks.append(
                {
                    "issue_id": issue["id"],
                    "repair_test": repair_test,
                    "cut_test": cut_test,
                    "zero_eligible": eligible,
                    "basis": issue["basis"],
                }
            )
        return checks

    @staticmethod
    def _decision_basis(math_status: str, completion_status: str, stop_reason: str | None) -> str:
        if math_status == "fail":
            return "independently confirmed substantive mathematical error in the submitted work"
        if stop_reason == "mandatory_requirement_missing":
            return "an applicable mandatory requirement was confirmed missing"
        if math_status == "pending" or completion_status == "pending":
            return "required core evidence remains unresolved"
        return "all executed core checks reached a determinate result"

    @staticmethod
    def _cancelled_scope(
        annotation: dict[str, Any],
        requirements: dict[str, dict[str, Any]],
        checked_module_ids: list[str],
        checked_claim_ids: set[str],
        checked_requirement_ids: set[str],
        stop_reason: str | None,
    ) -> dict[str, list[str]]:
        if stop_reason in {None, "pending_math", "pending_requirement"}:
            return {"module_ids": [], "claim_ids": [], "requirement_ids": []}
        all_module_ids = {module["id"] for module in annotation["modules"]}
        all_claim_ids = {claim["id"] for claim in annotation["claims"]}
        all_requirement_ids = set(requirements)
        return {
            "module_ids": sorted(all_module_ids - set(checked_module_ids)),
            "claim_ids": sorted(all_claim_ids - checked_claim_ids),
            "requirement_ids": sorted(all_requirement_ids - checked_requirement_ids),
        }
