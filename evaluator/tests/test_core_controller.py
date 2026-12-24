from __future__ import annotations

import tempfile
import unittest
import hashlib
import os
from pathlib import Path

from frontieropt_eval.agent_runner import AgentResponse, ScriptedAgentRunner
from frontieropt_eval.contract_validation import (
    ContractViolation,
    normalize_compact_annotation,
    validate_annotation,
    validate_math_report,
)
from frontieropt_eval.controller import CoreController, CoreRunConfig
from frontieropt_eval.schema_validation import SchemaRegistry, SchemaValidationError
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.task_spec import EvaluationCase, TaskSpec


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"
LOCATION = {"material_id": "candidate", "ranges": [[2, 2]]}
LOCATION_PREMISE = {"material_id": "candidate", "ranges": [[1, 1]]}


def input_payload(requirement_count: int = 1) -> dict:
    requirements = [
        {"id": f"R{index}", "statement": f"Prove P part {index}.", "mandatory": True}
        for index in range(1, requirement_count + 1)
    ]
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "task_id": "task-core",
        "submission_id": "submission-core",
        "problem": {"material_id": "problem", "text": "Prove P."},
        "requirements": requirements,
        "candidate": {"material_id": "candidate", "text": "Assume Q.\nTherefore P."},
    }


def task_spec_case(payload: dict, root: Path) -> tuple[TaskSpec, EvaluationCase]:
    """Create a reviewed TOML task/case pair for controller tests."""

    task_dir = root / "task"
    case_dir = root / "case"
    task_dir.mkdir(parents=True, exist_ok=True)
    case_dir.mkdir(parents=True, exist_ok=True)
    problem_path = task_dir / "problem.md"
    rubric_path = task_dir / "rubric.md"
    candidate_path = case_dir / "candidate.md"
    problem_path.write_text(payload["problem"]["text"], encoding="utf-8")
    rubric_path.write_text("# Test rubric\n", encoding="utf-8")
    candidate_path.write_text(payload["candidate"]["text"], encoding="utf-8")

    def sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    requirements = []
    all_of = []
    for requirement in payload["requirements"]:
        item = {
            "id": requirement["id"],
            "level": "mandatory" if requirement.get("mandatory", True) else "optional",
            "applicability": (
                "conditional"
                if requirement.get("applicability") == "conditional"
                else "all"
            ),
            "statement": requirement["statement"],
        }
        if requirement.get("applicability_condition"):
            item["applicability_condition"] = requirement["applicability_condition"]
        requirements.append(item)
        if item["level"] == "mandatory":
            all_of.append(item["id"])

    spec_path = task_dir / "evaluation_spec.toml"
    spec_path.write_text(
        "\n".join(
            [
                'schema_version = "frontieropt-evaluation-spec/v1"',
                'spec_id = "test-spec"',
                f'task_id = "{payload["task_id"]}"',
                'title = "Test task"',
                'rubric_version = "test"',
                'status = "reviewed"',
                "",
                "[sources.problem]",
                'path = "problem.md"',
                f'sha256 = "{sha256(problem_path)}"',
                "",
                "[sources.rubric]",
                'path = "rubric.md"',
                f'sha256 = "{sha256(rubric_path)}"',
                "",
                "[completion]",
                "all_of = " + str(all_of).replace("'", '"'),
                "any_of_groups = []",
                "",
            ]
            + [
                "[[requirements]]\n"
                + "\n".join(
                    f'{key} = "{value}"'
                    for key, value in item.items()
                    if key != "applicability_condition"
                )
                + (
                    f'\napplicability_condition = "{item["applicability_condition"]}"'
                    if item.get("applicability_condition")
                    else ""
                )
                for item in requirements
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    spec = TaskSpec.load(spec_path)
    case_path = case_dir / "evaluation_case.toml"
    case_path.write_text(
        "\n".join(
            [
                f'task_id = "{payload["task_id"]}"',
                f'submission_id = "{payload["submission_id"]}"',
                f'spec_path = "{os.path.relpath(spec_path, case_dir)}"',
                'candidate_path = "candidate.md"',
                f'spec_sha256 = "{spec.sha256}"',
                "",
            ]
        ),
        encoding="utf-8",
    )
    return spec, EvaluationCase.load(case_path)


def annotation(requirement_count: int = 1, two_modules: bool = False) -> dict:
    modules = [
        {
            "id": "M1",
            "role": "conclusion",
            "locations": [LOCATION],
            "claim_ids": ["C1"],
        }
    ]
    claims = [
        {
            "id": "C1",
            "module_id": "M1",
            "role": "target",
            "statement": "P",
            "locations": [LOCATION],
        }
    ]
    if two_modules:
        modules = [
            {
                "id": "M2",
                "role": "premise",
                "locations": [LOCATION_PREMISE],
                "claim_ids": ["C2"],
            },
            modules[0],
        ]
        claims.append(
            {
                "id": "C2",
                "module_id": "M2",
                "role": "other",
                "statement": "Q",
                "locations": [LOCATION_PREMISE],
            }
        )
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "task_id": "task-core",
        "submission_id": "submission-core",
        "candidate_material_id": "candidate",
        "modules": modules,
        "claims": claims,
        "dependencies": [],
        "target_claim_id": "C1",
        "target_path_claim_ids": ["C1"],
        "requirements": [
            {
                "requirement_id": f"R{index}",
                "statement": f"Prove P part {index}.",
                "mandatory": True,
                "applicability": "always",
                "claim_ids": ["C1"],
            }
            for index in range(1, requirement_count + 1)
        ],
        "external_results": [],
        "covered_ranges": [LOCATION],
        "unmapped_ranges": [],
    }


def compact_annotation() -> dict:
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "task_id": "task-core",
        "submission_id": "submission-core",
        "candidate_material_id": "candidate",
        "modules": [
            {
                "id": "M1",
                "role": "conclusion",
                "range": [1, 2],
                "claim_ids": ["C1"],
            }
        ],
        "claims": [
            {
                "id": "C1",
                "module_id": "M1",
                "role": "target",
                "statement": "P",
                "evidence_ranges": [[2, 2]],
            }
        ],
        "target_claim_id": "C1",
        "target_path_claim_ids": ["C1"],
        "requirements": [{"requirement_id": "R1", "claim_ids": ["C1"]}],
    }


def local_report(report_id: str, module_id: str = "M1", claim_ids: list[str] | None = None, *, error: bool = False, external_source: bool = False) -> AgentResponse:
    claim_ids = claim_ids or ["C1"]
    observations = []
    for claim_id in claim_ids:
        status = "uncertain" if external_source else "error_candidate" if error else "supported"
        dimensions = {
            "local_inference": "uncertain" if external_source else "error_candidate" if error else "supported",
            "dependency_support": "uncertain" if external_source else "error_candidate" if error else "supported",
            "conclusion_support": "uncertain" if external_source else "error_candidate" if error else "supported",
        }
        observations.append(
            {
                "id": f"O-{report_id}-{claim_id}",
                "claim_id": claim_id,
                "status": status,
                "issue_type": "external_source" if external_source else "algebra" if error else "other",
                "basis": (
                    "an external result needed for this requirement is not in the supplied view"
                    if external_source else "the local derivation is inconsistent" if error
                    else "local derivation is supported"
                ),
                "evidence": [LOCATION],
                "dimensions": dimensions,
                "affected_requirement_ids": ["R1"] if error or external_source else [],
            }
        )
    return AgentResponse(
        report_id,
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": report_id,
            "checker_kind": "local",
            "scope": {
                "module_ids": [module_id],
                "claim_ids": claim_ids,
                "locations": [LOCATION],
            },
            "observations": observations,
        },
    )


def decisive_report(report_id: str, discovery="math-1", module="M1", claim="C1") -> AgentResponse:
    return AgentResponse(
        report_id,
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": report_id,
            "checker_kind": "decisive",
            "scope": {"module_ids": [module], "claim_ids": [claim], "locations": [LOCATION]},
            "observations": [],
            "independent_of_report_ids": [discovery],
            "decisive_assessment": {
                "verdict": "confirmed",
                "substantive": "yes",
                "affected_requirement_ids": ["R1"],
                "basis": "repair changes the mathematical derivation and removes target support",
                "evidence": [LOCATION],
            },
        },
    )


def pending_decisive_report(report_id: str, *args) -> AgentResponse:
    response = decisive_report(report_id, *args)
    response.payload["decisive_assessment"] = {
        "verdict": "pending",
        "substantive": "pending",
        "affected_requirement_ids": [],
        "basis": "the target interpretation remains unresolved",
        "evidence": [LOCATION],
    }
    return response


def completeness_report(report_id: str, requirement_id: str, status: str) -> AgentResponse:
    basis = "mandatory deliverable is absent" if status == "not_met" else "requirement is explicitly met"
    return AgentResponse(
        report_id,
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": report_id,
            "checker_kind": "completeness",
            "scope": {"requirement_ids": [requirement_id]},
            "observations": [
                {
                    "requirement_id": requirement_id,
                    "status": status,
                    "basis": basis,
                    "evidence": [LOCATION],
                    "support_claim_ids": ["C1"],
                }
            ],
        },
    )


class CoreControllerTests(unittest.TestCase):
    def controller(self, runner: ScriptedAgentRunner) -> CoreController:
        return CoreController(
            SCHEMA_DIR,
            agent_runner=runner,
            config=CoreRunConfig(max_parallel_module_checkers=1),
        )

    def run_case(
        self,
        controller: CoreController,
        payload: dict,
        directory: str,
        evaluation_id: str,
    ) -> dict:
        spec, case = task_spec_case(payload, Path(directory))
        return controller.run_core(
            spec,
            case,
            evaluation_id=evaluation_id,
            run_dir=Path(directory),
        )

    def test_complete_run_finalizes_snapshot(self) -> None:
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation())],
                "module_checker": [local_report("math-1")],
                "completeness_checker": [completeness_report("comp-1", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner), input_payload(), directory, "eval-complete"
            )
            self.assertEqual(result["decision"]["math_status"], "pass")
            self.assertEqual(result["decision"]["completion_status"], "pass")
            self.assertEqual(result["decision"]["zero_eligible"], "not_eligible")
            self.assertEqual(result["execution"]["stop_reason"], "completed")
            self.assertEqual(result["spec_id"], "test-spec")
            self.assertTrue(result["spec_sha256"])
            self.assertTrue(result["candidate_sha256"])
            result_path = Path(directory) / "correctness_completeness.toml"
            self.assertTrue(result_path.is_file())
            roundtrip = TomlStore().load(result_path)
            SchemaRegistry(SCHEMA_DIR).validate("correctness_completeness.schema.json", roundtrip)
            self.assertEqual([request.role for request in runner.requests], [
                "annotation", "module_checker", "completeness_checker"
            ])

    def test_resume_skips_annotation_and_completed_modules(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec, case = task_spec_case(input_payload(), Path(directory))
            run_dir = Path(directory) / "run"
            first_runner = ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                    "module_checker:M1": [local_report("math-1")],
                }
            )
            with self.assertRaises(RuntimeError):
                self.controller(first_runner).run_core(
                    spec,
                    case,
                    evaluation_id="eval-resume",
                    run_dir=run_dir,
                )

            second_runner = ScriptedAgentRunner(
                {
                    "module_checker:M2": [local_report("math-2", "M2", ["C2"])],
                    "completeness_checker": [completeness_report("comp-1", "R1", "met")],
                }
            )
            result = self.controller(second_runner).run_core(
                spec,
                case,
                evaluation_id="eval-resume",
                run_dir=run_dir,
                resume=True,
            )
            self.assertEqual(result["decision"]["math_status"], "pass")
            self.assertEqual(result["decision"]["completion_status"], "pass")
            self.assertEqual(
                [request.role for request in second_runner.requests],
                ["module_checker", "completeness_checker"],
            )
            self.assertEqual(second_runner.requests[0].view["assigned_module_id"], "M2")

    def test_external_source_marker_and_live_resume_only_reruns_source_module(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec, case = task_spec_case(input_payload(), Path(directory))
            run_dir = Path(directory) / "run"
            first_runner = ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-source", annotation(two_modules=True))],
                    "module_checker:M1": [local_report("math-source", external_source=True)],
                    "module_checker:M2": [local_report("math-premise", "M2", ["C2"])],
                    "decisive_checker": [pending_decisive_report("decisive-source", "math-source")],
                    "completeness_checker": [completeness_report("comp-source", "R1", "met")],
                }
            )
            first = CoreController(
                SCHEMA_DIR,
                agent_runner=first_runner,
                config=CoreRunConfig(max_parallel_module_checkers=1, web_search="disabled"),
            ).run_core(spec, case, evaluation_id="eval-source", run_dir=run_dir)
            self.assertTrue(first["external_source_required"])
            self.assertIn("pending_source", {item["code"] for item in first["pending_reasons"]})
            checkpoint = TomlStore().load(run_dir / "run_state.toml")
            self.assertEqual(checkpoint["external_source_scope"]["module_ids"], ["M1"])

            second_runner = ScriptedAgentRunner(
                {
                    "module_checker:M1": [local_report("math-live")],
                    "completeness_checker": [completeness_report("comp-live", "R1", "met")],
                }
            )
            second = CoreController(
                SCHEMA_DIR,
                agent_runner=second_runner,
                config=CoreRunConfig(max_parallel_module_checkers=1, web_search="live"),
            ).run_core(
                spec,
                case,
                evaluation_id="eval-source",
                run_dir=run_dir,
                resume=True,
            )
            self.assertFalse(second["external_source_required"])
            self.assertEqual(
                [request.role for request in second_runner.requests],
                ["module_checker", "completeness_checker"],
            )
            self.assertEqual(second_runner.requests[0].view["assigned_module_id"], "M1")
            self.assertTrue(list((run_dir / "history").glob("correctness_completeness.*.toml")))
            self.assertEqual(second["artifact_version"], 2)

    def test_target_source_without_mapped_requirement_and_separate_math_gap(self) -> None:
        ann = annotation(two_modules=True)
        ann["target_path_claim_ids"] = ["C2", "C1"]
        missing_lemma = local_report("missing-lemma", "M2", ["C2"], external_source=True)
        observation = missing_lemma.payload["observations"][0]
        observation["affected_requirement_ids"] = []
        observation["dimensions"]["local_inference"] = "supported"
        observation["dimensions"]["conclusion_support"] = "supported"
        math_gap = local_report("math-gap")
        gap = math_gap.payload["observations"][0]
        gap["status"] = "uncertain"
        gap["dimensions"]["local_inference"] = "uncertain"
        gap["dimensions"]["conclusion_support"] = "uncertain"
        gap["basis"] = "The final inference requires a separate unproved inequality."
        with tempfile.TemporaryDirectory() as directory:
            spec, case = task_spec_case(input_payload(), Path(directory))
            run_dir = Path(directory) / "run"
            first = self.controller(ScriptedAgentRunner({
                "annotation": [AgentResponse("ann-source", ann)],
                "module_checker:M2": [missing_lemma],
                "module_checker:M1": [math_gap],
                "decisive_checker": [
                    pending_decisive_report("check-source","missing-lemma","M2","C2"),
                    pending_decisive_report("check-gap","math-gap"),
                ],
                "completeness_checker": [completeness_report("comp-before", "R1", "met")],
            })).run_core(spec, case, evaluation_id="eval-source", run_dir=run_dir)
            reasons = {row["code"]: row["claim_ids"] for row in first["pending_reasons"]}
            self.assertEqual(reasons, {"pending_source": ["C2"], "pending_math": ["C1"]})
            state = TomlStore().load(run_dir / "run_state.toml")
            self.assertTrue(state["external_source_required"])
            self.assertEqual(state["external_source_scope"], {
                "module_ids": ["M2"], "claim_ids": ["C2"], "requirement_ids": []
            })
            live_runner = ScriptedAgentRunner({
                "module_checker:M2": [local_report("verified-lemma", "M2", ["C2"])],
                "decisive_checker": [pending_decisive_report("recheck-gap","math-gap")],
                "completeness_checker": [completeness_report("comp-after", "R1", "met")],
            })
            resolved = CoreController(
                SCHEMA_DIR, agent_runner=live_runner, config=CoreRunConfig(web_search="live")
            ).run_core(spec, case, evaluation_id="eval-source", run_dir=run_dir, resume=True)
            self.assertFalse(resolved["external_source_required"])
            self.assertEqual(resolved["decision"]["math_status"], "pending")
            self.assertEqual([r["code"] for r in resolved["pending_reasons"]], ["pending_math"])
            self.assertEqual([r.view["assigned_module_id"] for r in live_runner.requests
                              if r.role == "module_checker"], ["M2"])

    def test_self_contained_claim_with_attribution_note_passes(self) -> None:
        local = local_report("self-contained")
        note = "The submitted recurrence proves P independently; the attribution is unverified."
        local.payload["observations"][0].update(basis=note, issue_type="external_source")
        runner = ScriptedAgentRunner({
            "annotation": [AgentResponse("ann", annotation())],
            "module_checker": [local],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(self.controller(runner), input_payload(), directory, "attribution")
        self.assertFalse(result["external_source_required"])
        self.assertEqual(result["decision"]["math_status"], "pass")
        self.assertEqual(result["pending_reasons"], [])
        self.assertIn(note, result["claim_reviews"][0]["basis"])

    def test_citation_version_guidance_reaches_reviewers_without_adding_a_requirement(self) -> None:
        guidance = "Record an omitted citation version as a reminder."
        note = "The cited lemma applies. Its version is omitted."
        local = local_report("math")
        local.payload["observations"][0].update(basis=note, issue_type="external_source")
        runner = ScriptedAgentRunner({
            "annotation": [AgentResponse("ann", annotation())],
            "module_checker": [local],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case = task_spec_case(input_payload(), root)
            with spec.path.open("a") as f:
                f.write(f'\n[external_result_policy]\ncitation_version = "{guidance}"\n')
            spec = TaskSpec.load(spec.path)
            store = TomlStore()
            store.save(case.path, {**store.load(case.path), "spec_sha256": spec.sha256})
            result = self.controller(runner).run_core(
                spec, EvaluationCase.load(case.path), evaluation_id="citation", run_dir=root / "run"
            )
        for request in runner.requests:
            view = request.view["input"] if request.role == "annotation" else request.view
            self.assertEqual(view["background_materials"],
                             [{"material_id": "citation_version_policy", "text": guidance}])
            self.assertEqual([r["id"] for r in view["requirements"]], ["R1"])
        self.assertEqual(result["decision"]["math_status"], "pass")
        self.assertEqual(result["decision"]["completion_status"], "pass")
        self.assertFalse(result["external_source_required"])
        self.assertIn(note, result["claim_reviews"][0]["basis"])

    def test_live_resume_without_source_marker_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec, case = task_spec_case(input_payload(), Path(directory))
            run_dir = Path(directory) / "run"
            runner = ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-pass", annotation())],
                    "module_checker": [local_report("math-pass")],
                    "completeness_checker": [completeness_report("comp-pass", "R1", "met")],
                }
            )
            self.controller(runner).run_core(
                spec, case, evaluation_id="eval-pass", run_dir=run_dir
            )
            with self.assertRaisesRegex(ContractViolation, "result snapshot already exists"):
                CoreController(
                    SCHEMA_DIR,
                    agent_runner=ScriptedAgentRunner({}),
                    config=CoreRunConfig(max_parallel_module_checkers=1, web_search="live"),
                ).run_core(
                    spec, case, evaluation_id="eval-pass", run_dir=run_dir, resume=True
                )

    def test_compact_annotation_runs_without_legacy_fields(self) -> None:
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-compact", compact_annotation())],
                "module_checker": [local_report("math-compact")],
                "completeness_checker": [completeness_report("comp-compact", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner), input_payload(), directory, "eval-compact"
            )
            self.assertEqual(result["decision"]["math_status"], "pass")
            self.assertEqual(result["decision"]["completion_status"], "pass")
            self.assertNotIn("dependencies", result["annotation"])
            self.assertNotIn("covered_ranges", result["annotation"])
            self.assertNotIn("unmapped_ranges", result["annotation"])

    def test_target_error_stops_unrelated_work(self) -> None:
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                "module_checker": [local_report("math-1", error=True)],
                "decisive_checker": [decisive_report("decisive-1")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner), input_payload(), directory, "eval-math-stop"
            )
            decision = result["decision"]
            self.assertEqual(decision["math_status"], "fail")
            self.assertEqual(decision["completion_status"], "pending")
            self.assertEqual(decision["zero_eligible"], "eligible")
            self.assertEqual(result["execution"]["stop_reason"], "substantive_math_error")
            self.assertEqual(result["execution"]["stages"]["completeness"], "not_run")
            self.assertEqual(result["requirements"][0]["status"], "not_run")
            self.assertIn("M2", result["execution"]["cancelled_scope"]["module_ids"])
            self.assertEqual(
                [request.role for request in runner.requests],
                ["annotation", "module_checker", "decisive_checker"],
            )

    def test_fixed_requirement_impact_overrides_annotation_target_path(self) -> None:
        """A non-target-path claim can still block a fixed task requirement."""
        local = local_report("math-2", "M2", ["C2"], error=True)
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                "module_checker": [local_report("math-1"), local],
                "decisive_checker": [decisive_report("decisive-2", "math-2", "M2", "C2")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner), input_payload(), directory, "eval-fixed-requirement"
            )
        self.assertEqual(result["decision"]["math_status"], "fail")
        self.assertEqual(result["decision"]["zero_eligible"], "eligible")
        self.assertEqual(result["execution"]["stop_reason"], "substantive_math_error")
        self.assertEqual(result["issues"][0]["requirement_ids"], ["R1"])
        decisive_request = next(
            request for request in runner.requests if request.role == "decisive_checker"
        )
        self.assertEqual(decisive_request.view["target_requirement_ids"], ["R1"])
        self.assertEqual(
            [item["id"] for item in decisive_request.view["target_requirements"]], ["R1"]
        )
        self.assertEqual(
            [request.role for request in runner.requests],
            ["annotation", "module_checker", "module_checker", "decisive_checker"],
        )

    def test_auxiliary_error_without_requirement_is_confirmed(self) -> None:
        ann = annotation(two_modules=True)
        ann["target_path_claim_ids"] = ["C2", "C1"]
        local = local_report("math-2", "M2", ["C2"], error=True)
        observation = local.payload["observations"][0]
        observation["affected_requirement_ids"] = []
        observation["dimensions"].update(dependency_support="supported", conclusion_support="supported")
        observation["basis"] = "The singleton graph contradicts the aside; the required bound already covers it."
        check = decisive_report("decisive-aside", "math-2", "M2", "C2")
        check.payload["decisive_assessment"].update(affected_requirement_ids=[], basis=observation["basis"])
        runner = ScriptedAgentRunner({
            "decisive_checker": [check],
            "annotation": [AgentResponse("ann", ann)],
            "module_checker:M2": [local],
            "module_checker:M1": [local_report("math-1")],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(self.controller(runner), input_payload(), directory, "eval-aside")
        self.assertEqual(result["decision"]["math_status"], "fail")
        self.assertEqual(result["decision"]["zero_eligible"], "eligible")
        self.assertEqual(result["pending_reasons"], [])
        issue, = result["issues"]
        self.assertEqual(issue["basis"], observation["basis"])
        self.assertEqual(issue["target_impact"], "not_assessed")
        review = next(r for r in result["claim_reviews"] if r["claim_id"] == "C2")
        self.assertEqual(review["local_inference"], "error_candidate")
        self.assertIn(issue["id"], review["issue_ids"])

    def test_confirmed_comparator_error_zeros_independent_proof(self) -> None:
        local = local_report("math-1", error=True)
        local.payload["observations"][0]["basis"] = "The cited method proves a different output guarantee."
        decisive = decisive_report("decisive")
        decisive.payload["decisive_assessment"].update(
            basis="The quoted bound is unsupported. The submitted method proves R1 independently.",
        )
        runner = ScriptedAgentRunner({
            "annotation": [AgentResponse("ann", annotation())],
            "module_checker": [local],
            "decisive_checker": [decisive],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(self.controller(runner), input_payload(), directory, "eval-comparison-error")
        self.assertEqual(result["decision"]["math_status"], "fail")
        self.assertEqual(result["decision"]["completion_status"], "pending")
        self.assertEqual(result["decision"]["zero_eligible"], "eligible")
        issue, = result["issues"]
        self.assertEqual(issue["substantive"], "yes")
        self.assertEqual(issue["target_impact"], "not_assessed")
        self.assertIn(issue["id"], result["claim_reviews"][0]["issue_ids"])

    def test_uncertain_comparison_keeps_total_pending(self) -> None:
        local = local_report("math-1", error=True)
        observation = local.payload["observations"][0]
        observation["status"] = "uncertain"
        observation["dimensions"] = dict.fromkeys(observation["dimensions"], "uncertain")
        observation["basis"] = "The comparison with an additional method needs a bias bound."
        decisive = pending_decisive_report("decisive")
        decisive.payload["decisive_assessment"].update(
            basis="Removing the extra comparison leaves independent proofs of R1 and the fixed-baseline result.",
        )
        runner = ScriptedAgentRunner({
            "annotation": [AgentResponse("ann", annotation())],
            "module_checker": [local],
            "decisive_checker": [decisive],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(self.controller(runner), input_payload(), directory, "eval-extra-comparison")
        self.assertEqual(result["decision"]["math_status"], "pending")
        self.assertEqual(result["decision"]["zero_eligible"], "pending")
        self.assertTrue(result["pending_reasons"])
        self.assertEqual(result["claim_reviews"][0]["dependency_support"], "uncertain")
        issue, = result["issues"]
        self.assertEqual(issue["substantive"], "pending")
        self.assertEqual(issue["target_impact"], "not_assessed")
        check, = result["decision"]["zero_checks"]
        self.assertEqual(check["cut_test"], "not_applicable")
        self.assertEqual(check["zero_eligible"], "pending")

    def test_auxiliary_issue_does_not_hide_independent_unchecked_dependency(self) -> None:
        local = local_report("math-1", error=True)
        aside = local.payload["observations"][0]
        aside["affected_requirement_ids"] = []
        aside["dimensions"].update(dependency_support="supported", conclusion_support="supported")
        gap = local_report("separate-premise").payload["observations"][0]
        gap["dimensions"]["dependency_support"] = "uncertain"
        gap["basis"] = "The algebraic step is valid, but support for its input assumption is unclear."
        local.payload["observations"].append(gap)
        refutation = decisive_report("check-aside")
        refutation.payload["decisive_assessment"].update(verdict="refuted", substantive="no")
        runner = ScriptedAgentRunner({
            "decisive_checker": [refutation],
            "annotation": [AgentResponse("ann", annotation())],
            "module_checker": [local],
            "completeness_checker": [completeness_report("comp", "R1", "met")],
        })
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(self.controller(runner), input_payload(), directory, "eval-separate-premise")
        self.assertEqual(result["decision"]["math_status"], "pending")
        self.assertEqual(result["decision"]["zero_eligible"], "pending")
        self.assertEqual(result["issues"][0]["target_impact"], "not_assessed")
        self.assertEqual(result["claim_reviews"][0]["dependency_support"], "uncertain")

    def test_unresolved_target_stays_pending_without_cancellation(self) -> None:
        local = local_report("math-1")
        local.payload["observations"][0]["status"] = "uncertain"
        local.payload["observations"][0]["issue_type"] = "ambiguity"
        local.payload["observations"][0]["dimensions"] = {
            "local_inference": "uncertain",
            "dependency_support": "uncertain",
            "conclusion_support": "uncertain",
        }
        local.payload["observations"][0]["affected_requirement_ids"] = ["R1"]
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation())],
                "module_checker": [local],
                "decisive_checker": [pending_decisive_report("decisive-1")],
                "completeness_checker": [completeness_report("comp-1", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner), input_payload(), directory, "eval-pending"
            )
            self.assertEqual(result["decision"]["math_status"], "pending")
            self.assertEqual(result["decision"]["completion_status"], "pass")
            self.assertEqual(result["decision"]["zero_eligible"], "pending")
            self.assertEqual(result["execution"]["stop_reason"], "pending_math")
            self.assertEqual(result["execution"]["stages"]["math"], "pending")
            self.assertEqual(result["execution"]["cancelled_scope"], {
                "module_ids": [], "claim_ids": [], "requirement_ids": []
            })

    def test_mandatory_missing_stops_remaining_requirements(self) -> None:
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation(requirement_count=2))],
                "module_checker": [local_report("math-1")],
                "completeness_checker": [completeness_report("comp-1", "R1", "not_met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_case(
                self.controller(runner),
                input_payload(requirement_count=2),
                directory,
                "eval-completion-stop",
            )
            decision = result["decision"]
            self.assertEqual(decision["math_status"], "pass")
            self.assertEqual(decision["completion_status"], "fail")
            self.assertEqual(decision["zero_eligible"], "eligible")
            self.assertEqual(result["execution"]["stop_reason"], "mandatory_requirement_missing")
            self.assertEqual(result["requirements"][0]["status"], "not_met")
            self.assertEqual(result["requirements"][1]["status"], "not_run")
            self.assertEqual(result["execution"]["stages"]["completeness"], "pending")
            self.assertIn("R2", result["execution"]["cancelled_scope"]["requirement_ids"])
            self.assertEqual(
                [request.role for request in runner.requests],
                ["annotation", "module_checker", "completeness_checker"],
            )

    def test_host_rejects_invalid_target_path(self) -> None:
        payload = input_payload()
        invalid = annotation()
        invalid["target_path_claim_ids"] = ["C-not-in-claims"]
        with self.assertRaises(ContractViolation):
            validate_annotation(payload, invalid)

    def test_target_path_may_follow_logical_order(self) -> None:
        candidate_annotation = annotation(two_modules=True)
        candidate_annotation["target_path_claim_ids"] = ["C2", "C1"]
        validate_annotation(input_payload(), candidate_annotation)

    def test_host_moves_declared_target_to_path_end(self) -> None:
        candidate_annotation = annotation(two_modules=True)
        candidate_annotation["target_path_claim_ids"] = ["C1", "C2"]
        normalized = normalize_compact_annotation(candidate_annotation)
        self.assertEqual(normalized["target_path_claim_ids"], ["C2", "C1"])
        validate_annotation(input_payload(), normalized)

    def test_backend_call_id_makes_agent_report_ids_unique(self) -> None:
        response = AgentResponse(
            "reused-report-id",
            local_report("reused-report-id").payload,
            {"call_id": "codex-call-002"},
        )
        runner = ScriptedAgentRunner({"module_checker": [response]})
        normalized = self.controller(runner)._call_agent(
            role="module_checker",
            stage="math",
            schema_name="math_check.schema.json",
            view={},
            prompt="test",
            deadline_seconds=1,
            run_id="test",
        )
        self.assertEqual(normalized.report_id, "reused-report-id-codex-call-002")
        self.assertEqual(normalized.payload["report_id"], normalized.report_id)

    def test_host_requires_three_local_dimensions(self) -> None:
        payload = input_payload()
        ann = annotation()
        report = local_report("math-1").payload
        del report["observations"][0]["dimensions"]
        with self.assertRaises(ContractViolation):
            validate_math_report(
                payload,
                ann,
                report,
                expected_checker_kind="local",
                assigned_module_id="M1",
            )

    def test_host_requires_affected_requirements_for_local_uncertainty(self) -> None:
        payload = input_payload()
        ann = annotation()
        report = local_report("math-1").payload
        del report["observations"][0]["affected_requirement_ids"]
        report["observations"][0]["status"] = "uncertain"
        report["observations"][0]["dimensions"] = {
            "local_inference": "uncertain",
            "dependency_support": "uncertain",
            "conclusion_support": "uncertain",
        }
        with self.assertRaisesRegex(ContractViolation, "affected_requirement_ids"):
            validate_math_report(
                payload,
                ann,
                report,
                expected_checker_kind="local",
                assigned_module_id="M1",
            )

    def test_host_rejects_overlapping_or_unordered_modules(self) -> None:
        payload = input_payload()
        overlapping = annotation(two_modules=True)
        overlapping["modules"][0]["locations"] = [LOCATION]
        with self.assertRaises(ContractViolation):
            validate_annotation(payload, overlapping)

        unordered = annotation(two_modules=True)
        unordered["modules"] = list(reversed(unordered["modules"]))
        with self.assertRaises(ContractViolation):
            validate_annotation(payload, unordered)

    def test_host_requires_claim_evidence_inside_its_module(self) -> None:
        payload = input_payload()
        invalid = annotation()
        invalid["claims"][0]["locations"] = [LOCATION_PREMISE]
        with self.assertRaises(ContractViolation):
            validate_annotation(payload, invalid)

    def test_compact_annotation_rejects_evidence_crossing_module_boundary(self) -> None:
        payload = input_payload()
        invalid = compact_annotation()
        invalid["modules"][0]["range"] = [1, 1]
        invalid["claims"][0]["evidence_ranges"] = [[1, 2]]
        with self.assertRaisesRegex(ContractViolation, "fully contained"):
            validate_annotation(payload, invalid)

    def test_compact_annotation_normalization_expands_module_envelope(self) -> None:
        invalid = compact_annotation()
        invalid["modules"][0]["range"] = [1, 1]
        invalid["claims"][0]["evidence_ranges"] = [[1, 2]]
        normalized = normalize_compact_annotation(invalid, candidate_line_count=5)
        self.assertEqual(normalized["modules"][0]["range"], [1, 5])
        payload = input_payload()
        payload["candidate"]["text"] = "a\nb\nc\nd\ne"
        validate_annotation(payload, normalized)

    def test_compact_annotation_normalization_keeps_one_target_role(self) -> None:
        invalid = compact_annotation()
        invalid["claims"].append(
            {
                "id": "C2",
                "module_id": "M1",
                "role": "target",
                "statement": "Auxiliary conclusion",
                "evidence_ranges": [[1, 1]],
            }
        )
        invalid["modules"][0]["claim_ids"].append("C2")
        normalized = normalize_compact_annotation(invalid)
        self.assertEqual(
            [claim["id"] for claim in normalized["claims"] if claim["role"] == "target"],
            ["C1"],
        )
        validate_annotation(input_payload(), normalized)

    def test_host_rejects_multiple_target_roles(self) -> None:
        payload = input_payload()
        invalid = annotation(two_modules=True)
        invalid["claims"][1]["role"] = "target"
        with self.assertRaisesRegex(ContractViolation, "only target_claim_id"):
            validate_annotation(payload, invalid)

    def test_schema_rejects_context_module_role(self) -> None:
        invalid = annotation()
        invalid["modules"][0]["role"] = "context"
        with self.assertRaises(SchemaValidationError):
            SchemaRegistry(SCHEMA_DIR).validate("annotation.schema.json", invalid)


if __name__ == "__main__":
    unittest.main()
