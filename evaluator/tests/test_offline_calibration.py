from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.agent_runner import AgentRequest, AgentResponse, AgentTimeout, ScriptedAgentRunner
from frontieropt_eval.controller import CoreController, CoreRunConfig

from test_core_controller import (
    LOCATION,
    annotation,
    compact_annotation,
    completeness_report,
    input_payload,
    local_report,
    task_spec_case,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"
FIXTURE_PATH = PROJECT_ROOT / "tests" / "fixtures" / "core_calibration_cases.json"


def decisive_for(
    report_id: str,
    *,
    module_id: str,
    claim_id: str,
    discovery_report_id: str,
    verdict: str,
    substantive: str,
    basis: str = "offline calibration decisive basis",
) -> AgentResponse:
    return AgentResponse(
        report_id,
        {
            "protocol_version": "frontieropt-correctness-completeness/v1",
            "report_id": report_id,
            "checker_kind": "decisive",
            "scope": {
                "module_ids": [module_id],
                "claim_ids": [claim_id],
                "locations": [LOCATION],
            },
            "observations": [],
            "independent_of_report_ids": [discovery_report_id],
            "decisive_assessment": {
                "verdict": verdict,
                "substantive": substantive,
                "affected_requirement_ids": ["R1"],
                "basis": basis,
                "evidence": [LOCATION],
            },
        },
    )


class ModuleTimeoutRunner:
    def __init__(self, annotation_response: AgentResponse) -> None:
        self.annotation_response = annotation_response
        self.requests: list[AgentRequest] = []

    def run(self, request: AgentRequest) -> AgentResponse:
        self.requests.append(request)
        if request.role == "annotation":
            return self.annotation_response
        raise AgentTimeout("offline calibration timeout")


def make_case(scenario: str):
    if scenario == "complete":
        return (
            input_payload(),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation())],
                    "module_checker": [local_report("math-1")],
                    "completeness_checker": [completeness_report("comp-1", "R1", "met")],
                }
            ),
            ["annotation", "module_checker", "completeness_checker"],
        )
    if scenario == "target_math_error" or scenario == "target_resource_error":
        local = local_report("math-1", error=True)
        if scenario == "target_resource_error":
            local.payload["observations"][0]["issue_type"] = "resource_count"
        return (
            input_payload(),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                    "module_checker": [local],
                    "decisive_checker": [
                        decisive_for(
                            "decisive-1",
                            module_id="M1",
                            claim_id="C1",
                            discovery_report_id="math-1",
                            verdict="confirmed",
                            substantive="yes",
                        )
                    ],
                }
            ),
            ["annotation", "module_checker", "decisive_checker"],
        )
    if scenario in {"non_target_math_error", "non_target_resource_error"}:
        local = local_report("math-2", "M2", ["C2"], error=True)
        if scenario == "non_target_resource_error":
            local.payload["observations"][0]["issue_type"] = "resource_count"
        return (
            input_payload(),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                    "module_checker": [local_report("math-1"), local],
                    "decisive_checker": [
                        decisive_for(
                            "decisive-2",
                            module_id="M2",
                            claim_id="C2",
                            discovery_report_id="math-2",
                            verdict="confirmed",
                            substantive="yes",
                        )
                    ],
                    "completeness_checker": [completeness_report("comp-1", "R1", "met")],
                }
            ),
            ["annotation", "module_checker", "module_checker", "decisive_checker"],
        )
    if scenario == "non_target_ambiguity":
        local = local_report("math-2", "M2", ["C2"])
        local.payload["observations"][0]["status"] = "uncertain"
        local.payload["observations"][0]["issue_type"] = "ambiguity"
        local.payload["observations"][0]["dimensions"] = {
            "local_inference": "uncertain",
            "dependency_support": "supported",
            "conclusion_support": "supported",
        }
        local.payload["observations"][0]["affected_requirement_ids"] = []
        return (
            input_payload(),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation(two_modules=True))],
                    "module_checker": [local_report("math-1"), local],
                    "decisive_checker": [decisive_for(
                        "decisive-2", module_id="M2", claim_id="C2", discovery_report_id="math-2",
                        verdict="pending", substantive="pending",
                    )],
                    "completeness_checker": [completeness_report("comp-1", "R1", "met")],
                }
            ),
            ["annotation", "module_checker", "module_checker", "decisive_checker", "completeness_checker"],
        )
    if scenario == "target_pending":
        local = local_report("math-1")
        local.payload["observations"][0]["status"] = "uncertain"
        local.payload["observations"][0]["issue_type"] = "quantifier"
        local.payload["observations"][0]["dimensions"] = {
            "local_inference": "uncertain",
            "dependency_support": "supported",
            "conclusion_support": "uncertain",
        }
        local.payload["observations"][0]["affected_requirement_ids"] = ["R1"]
        return (
            input_payload(),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation())],
                    "module_checker": [local],
                    "decisive_checker": [
                        decisive_for(
                            "decisive-1",
                            module_id="M1",
                            claim_id="C1",
                            discovery_report_id="math-1",
                            verdict="pending",
                            substantive="pending",
                        )
                    ],
                    "completeness_checker": [completeness_report("comp-1", "R1", "met")],
                }
            ),
            ["annotation", "module_checker", "decisive_checker", "completeness_checker"],
        )
    if scenario == "mandatory_missing":
        return (
            input_payload(requirement_count=2),
            ScriptedAgentRunner(
                {
                    "annotation": [AgentResponse("ann-1", annotation(requirement_count=2))],
                    "module_checker": [local_report("math-1")],
                    "completeness_checker": [completeness_report("comp-1", "R1", "not_met")],
                }
            ),
            ["annotation", "module_checker", "completeness_checker"],
        )
    if scenario == "module_timeout":
        return (
            input_payload(),
            ModuleTimeoutRunner(AgentResponse("ann-1", annotation())),
            ["annotation", "module_checker"],
        )
    raise AssertionError(f"unknown calibration scenario: {scenario}")


def make_boundary_case(case: dict):
    boundary = case["boundary"]
    payload = input_payload()
    payload["problem"]["text"] = boundary["requirement"]
    payload["requirements"][0]["statement"] = boundary["requirement"]
    payload["candidate"]["text"] = boundary["candidate"]
    layout = compact_annotation()
    layout["claims"][0].update(
        statement=boundary["candidate"].splitlines()[-1],
        evidence_ranges=[[1, 2]],
    )
    evidence = {"material_id": "candidate", "ranges": [[1, 2]]}
    local = local_report("math-1", error=True)
    observation = local.payload["observations"][0]
    observation.update(issue_type=boundary["issue_type"], basis=boundary["concern"], evidence=[evidence])
    if boundary["assessment"]["verdict"] == "pending":
        observation["status"] = "uncertain"
        observation["dimensions"] = dict.fromkeys(observation["dimensions"], "uncertain")
    decisive = decisive_for(
        "decisive-1", module_id="M1", claim_id="C1", discovery_report_id="math-1",
        **boundary["assessment"],
    )
    decisive.payload["decisive_assessment"]["evidence"] = [evidence]
    runner = ScriptedAgentRunner({
        "annotation": [AgentResponse("ann-1", layout)],
        "module_checker": [local],
        "decisive_checker": [decisive],
        "completeness_checker": [completeness_report("comp-1", "R1", "met")],
    })
    roles = ["annotation", "module_checker", "decisive_checker"]
    if case["expected"]["completion_status"] == "pass":
        roles.append("completeness_checker")
    return payload, runner, roles


class OfflineCalibrationTests(unittest.TestCase):
    def test_all_fixed_calibration_cases(self) -> None:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(fixture["protocol_version"], "frontieropt-correctness-completeness/v1")
        self.assertEqual(len(fixture["cases"]), 14)
        for case in fixture["cases"]:
            with self.subTest(case=case["id"]):
                if "boundary" in case:
                    payload, runner, expected_roles = make_boundary_case(case)
                else:
                    payload, runner, expected_roles = make_case(case["scenario"])
                with tempfile.TemporaryDirectory() as directory:
                    spec, evaluation_case = task_spec_case(payload, Path(directory))
                    result = CoreController(
                        SCHEMA_DIR,
                        agent_runner=runner,
                        config=CoreRunConfig(max_parallel_module_checkers=1),
                    ).run_core(
                        spec,
                        evaluation_case,
                        evaluation_id=f"calibration-{case['id']}",
                        run_dir=Path(directory),
                    )
                expected = case["expected"]
                self.assertEqual(result["decision"]["math_status"], expected["math_status"])
                self.assertEqual(result["decision"]["completion_status"], expected["completion_status"])
                self.assertEqual(result["decision"]["zero_eligible"], expected["zero_eligible"])
                self.assertEqual(result["execution"]["stop_reason"], expected["stop_reason"])
                if "math_stage" in expected:
                    self.assertEqual(result["execution"]["stages"]["math"], expected["math_stage"])
                if "completeness_stage" in expected:
                    self.assertEqual(
                        result["execution"]["stages"]["completeness"],
                        expected["completeness_stage"],
                    )
                if "issue_disposition" in expected:
                    self.assertTrue(result["issues"])
                    self.assertEqual(result["issues"][0]["disposition"], expected["issue_disposition"])
                if "cut_test" in expected:
                    self.assertEqual(result["decision"]["zero_checks"][0]["cut_test"], expected["cut_test"])
                if "remaining_requirement_status" in expected:
                    self.assertEqual(result["requirements"][1]["status"], expected["remaining_requirement_status"])
                self.assertEqual([request.role for request in runner.requests], expected_roles)


if __name__ == "__main__":
    unittest.main()
