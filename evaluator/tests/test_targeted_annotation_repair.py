from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

from frontieropt_eval.agent_runner import AgentResponse, ScriptedAgentRunner
from frontieropt_eval.contract_validation import (
    ContractViolation,
    annotation_digest,
    validate_annotation_repair,
)
from frontieropt_eval.controller import CoreController, CoreRunConfig

from test_core_controller import (
    LOCATION,
    annotation,
    completeness_report,
    input_payload,
    local_report,
    task_spec_case,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"
FIXTURE_PATH = PROJECT_ROOT / "tests" / "fixtures" / "annotation_repair_cases.json"
UNMAPPED_LOCATION = {"material_id": "candidate", "ranges": [[1, 1]]}


def annotation_gap_report() -> AgentResponse:
    return AgentResponse(
        "math-gap",
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": "math-gap",
            "checker_kind": "local",
            "scope": {
                "module_ids": ["M1"],
                "claim_ids": ["C1"],
                "locations": [LOCATION],
            },
            "observations": [
                {
                    "id": "gap-1",
                    "claim_id": "C1",
                    "status": "uncertain",
                    "issue_type": "annotation_gap",
                    "basis": "The premise on the cited line is absent from the module map.",
                    "evidence": [LOCATION],
                    "affected_requirement_ids": ["R1"],
                    "dimensions": {
                        "local_inference": "uncertain",
                        "dependency_support": "uncertain",
                        "conclusion_support": "uncertain",
                    },
                }
            ],
        },
    )


def annotation_repair_report() -> AgentResponse:
    base = annotation()
    return AgentResponse(
        "repair-1",
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": "repair-1",
            "base_annotation_digest": annotation_digest(base),
            "scope": {
                "module_ids": ["M1"],
                "claim_ids": ["C1", "C2"],
                "requirement_ids": ["R1"],
                "locations": [LOCATION],
            },
            "outcome": "repaired",
            "operations": [
                {
                    "kind": "add_claim",
                    "claim": {
                        "id": "C2",
                        "module_id": "M1",
                        "role": "derivation",
                        "statement": "Q",
                        "locations": [LOCATION],
                    },
                },
                {
                    "kind": "replace_module",
                    "module_id": "M1",
                    "module": {
                        "id": "M1",
                        "role": "conclusion",
                        "locations": [LOCATION],
                        "claim_ids": ["C2", "C1"],
                    },
                },
                {
                    "kind": "add_dependency",
                    "dependency": {
                        "from_claim_id": "C1",
                        "to_claim_id": "C2",
                        "relation": "depends_on",
                    },
                },
                {
                    "kind": "replace_requirement",
                    "requirement_id": "R1",
                    "requirement": {
                        "requirement_id": "R1",
                        "statement": "Prove P part 1.",
                        "mandatory": True,
                        "applicability": "always",
                        "claim_ids": ["C2", "C1"],
                        "evidence": [LOCATION],
                    },
                },
                {
                    "kind": "replace_target_path",
                    "target_path_claim_ids": ["C2", "C1"],
                },
            ],
            "basis": "The omitted premise is present in the local candidate range and can be added without changing the target claim.",
            "evidence": [LOCATION],
        },
    )


def preflight_annotation() -> dict:
    result = annotation()
    result["unmapped_ranges"] = [UNMAPPED_LOCATION]
    return result


def preflight_repair_report() -> AgentResponse:
    base = preflight_annotation()
    return AgentResponse(
        "repair-preflight-1",
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": "repair-preflight-1",
            "base_annotation_digest": annotation_digest(base),
            "scope": {
                "module_ids": ["M1"],
                "claim_ids": ["C1", "C2"],
                "requirement_ids": ["R1"],
                "locations": [UNMAPPED_LOCATION],
            },
            "outcome": "repaired",
            "operations": [
                {
                    "kind": "add_claim",
                    "claim": {
                        "id": "C2",
                        "module_id": "M1",
                        "role": "premise",
                        "statement": "Q",
                        "locations": [UNMAPPED_LOCATION],
                    },
                },
                {
                    "kind": "add_dependency",
                    "dependency": {
                        "from_claim_id": "C1",
                        "to_claim_id": "C2",
                        "relation": "depends_on",
                    },
                },
                {
                    "kind": "replace_module",
                    "module_id": "M1",
                    "module": {
                        "id": "M1",
                        "role": "conclusion",
                        "locations": [{"material_id": "candidate", "ranges": [[1, 2]]}],
                        "claim_ids": ["C2", "C1"],
                    },
                },
                {
                    "kind": "replace_requirement",
                    "requirement_id": "R1",
                    "requirement": {
                        "requirement_id": "R1",
                        "statement": "Prove P part 1.",
                        "mandatory": True,
                        "applicability": "always",
                        "claim_ids": ["C2", "C1"],
                        "evidence": [UNMAPPED_LOCATION],
                    },
                },
                {
                    "kind": "replace_target_path",
                    "target_path_claim_ids": ["C2", "C1"],
                },
                {
                    "kind": "add_covered_range",
                    "location": UNMAPPED_LOCATION,
                },
                {
                    "kind": "remove_unmapped_range",
                    "location": UNMAPPED_LOCATION,
                },
            ],
            "basis": "The initially unmapped premise belongs to the adjacent conclusion module and is added as a local claim.",
            "evidence": [UNMAPPED_LOCATION],
        },
    )


class TargetedAnnotationRepairTests(unittest.TestCase):
    def test_gap_is_repaired_and_only_the_affected_module_is_rechecked(self) -> None:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))["cases"][0]
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation())],
                "module_checker": [
                    annotation_gap_report(),
                    local_report("math-recheck", "M1", ["C2", "C1"]),
                ],
                "annotation_repair": [annotation_repair_report()],
                "completeness_checker": [completeness_report("comp-1", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            spec, evaluation_case = task_spec_case(input_payload(), Path(directory))
            result = CoreController(
                SCHEMA_DIR,
                agent_runner=runner,
                config=CoreRunConfig(max_parallel_module_checkers=1),
            ).run_core(
                spec,
                evaluation_case,
                evaluation_id="eval-targeted-repair",
                run_dir=Path(directory),
            )

        self.assertEqual(result["decision"]["math_status"], fixture["expected_math_status"])
        self.assertEqual(result["decision"]["completion_status"], "pass")
        self.assertEqual(result["execution"]["stop_reason"], fixture["expected_stop_reason"])
        self.assertEqual(result["annotation"]["target_path_claim_ids"], ["C2", "C1"])
        self.assertEqual([claim["id"] for claim in result["annotation"]["claims"]], ["C1", "C2"])
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["decision"]["decisive_issue_ids"], [])
        self.assertTrue(all(not review["issue_ids"] for review in result["claim_reviews"]))
        self.assertIn("repair-1", result["execution"]["report_ids"])
        self.assertEqual(
            [request.role for request in runner.requests],
            fixture["expected_roles"],
        )

    def test_unmapped_ranges_trigger_host_preflight_repair(self) -> None:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))["cases"][2]
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-preflight", preflight_annotation())],
                "annotation_repair": [preflight_repair_report()],
                "module_checker": [
                    local_report("math-preflight-M1", "M1", ["C2", "C1"]),
                ],
                "completeness_checker": [completeness_report("comp-preflight", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            spec, evaluation_case = task_spec_case(input_payload(), Path(directory))
            result = CoreController(
                SCHEMA_DIR,
                agent_runner=runner,
                config=CoreRunConfig(max_parallel_module_checkers=1),
            ).run_core(
                spec,
                evaluation_case,
                evaluation_id="eval-preflight-repair",
                run_dir=Path(directory),
            )

        self.assertEqual(result["annotation"]["unmapped_ranges"], [])
        self.assertEqual(result["annotation"]["target_path_claim_ids"], ["C2", "C1"])
        self.assertEqual(result["decision"]["math_status"], fixture["expected_math_status"])
        self.assertEqual(result["execution"]["stop_reason"], fixture["expected_stop_reason"])
        self.assertEqual(result["issues"], [])
        self.assertEqual(
            [request.role for request in runner.requests],
            fixture["expected_roles"],
        )

    def test_unmapped_ranges_preflight_unresolved_stops_before_math_checks(self) -> None:
        unresolved = preflight_repair_report()
        unresolved.payload["outcome"] = "unresolved"
        unresolved.payload["operations"] = []
        unresolved.payload["scope"] = {
            "module_ids": [],
            "claim_ids": [],
            "requirement_ids": ["R1"],
            "locations": [UNMAPPED_LOCATION],
        }
        unresolved.payload["basis"] = "The unmapped range cannot be assigned to a module from local evidence."
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-preflight-pending", preflight_annotation())],
                "annotation_repair": [unresolved],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            spec, evaluation_case = task_spec_case(input_payload(), Path(directory))
            result = CoreController(
                SCHEMA_DIR,
                agent_runner=runner,
                config=CoreRunConfig(max_parallel_module_checkers=1),
            ).run_core(
                spec,
                evaluation_case,
                evaluation_id="eval-preflight-pending",
                run_dir=Path(directory),
            )

        self.assertEqual(result["decision"]["math_status"], "pending")
        self.assertEqual(result["decision"]["completion_status"], "pending")
        self.assertEqual(result["execution"]["stop_reason"], "pending_math")
        self.assertEqual([request.role for request in runner.requests], ["annotation", "annotation_repair"])

    def test_unresolved_repair_keeps_target_math_pending(self) -> None:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))["cases"][1]
        unresolved = annotation_repair_report()
        unresolved.payload["outcome"] = "unresolved"
        unresolved.payload["operations"] = []
        unresolved.payload["scope"]["claim_ids"] = ["C1"]
        unresolved.payload["basis"] = "The local text does not determine whether the missing claim belongs in this module."
        runner = ScriptedAgentRunner(
            {
                "annotation": [AgentResponse("ann-1", annotation())],
                "module_checker": [annotation_gap_report()],
                "annotation_repair": [unresolved],
                "completeness_checker": [completeness_report("comp-1", "R1", "met")],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            spec, evaluation_case = task_spec_case(input_payload(), Path(directory))
            result = CoreController(
                SCHEMA_DIR,
                agent_runner=runner,
                config=CoreRunConfig(max_parallel_module_checkers=1),
            ).run_core(
                spec,
                evaluation_case,
                evaluation_id="eval-targeted-repair-pending",
                run_dir=Path(directory),
            )

        self.assertEqual(result["decision"]["math_status"], fixture["expected_math_status"])
        self.assertEqual(result["decision"]["zero_eligible"], "pending")
        self.assertEqual(result["execution"]["stop_reason"], fixture["expected_stop_reason"])
        self.assertEqual(
            [request.role for request in runner.requests],
            fixture["expected_roles"],
        )

    def test_repair_cannot_modify_a_module_outside_scope(self) -> None:
        repair = deepcopy(annotation_repair_report().payload)
        repair["scope"]["module_ids"] = []
        with self.assertRaises(ContractViolation):
            validate_annotation_repair(input_payload(), annotation(), repair)


if __name__ == "__main__":
    unittest.main()
