from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.agent_runner import AgentRequest, UnavailableAgentRunner
from frontieropt_eval.controller import CoreController
from frontieropt_eval.task_spec import TaskSpecError

from test_core_controller import task_spec_case


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"


def input_payload() -> dict:
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "task_id": "task-test",
        "submission_id": "submission-test",
        "problem": {"material_id": "problem", "text": "Prove P."},
        "requirements": [
            {"id": "R1", "statement": "Prove P.", "mandatory": True}
        ],
        "candidate": {"material_id": "candidate", "text": "Proof."},
    }


def result_payload() -> dict:
    location = {"material_id": "candidate", "ranges": [[1, 1]]}
    annotation = {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "task_id": "task-test",
        "submission_id": "submission-test",
        "candidate_material_id": "candidate",
        "modules": [
            {
                "id": "M1",
                "role": "conclusion",
                "locations": [location],
                "claim_ids": ["C1"],
            }
        ],
        "claims": [
            {
                "id": "C1",
                "module_id": "M1",
                "role": "target",
                "statement": "P",
                "locations": [location],
            }
        ],
        "dependencies": [],
        "target_claim_id": "C1",
        "target_path_claim_ids": ["C1"],
        "requirements": [
            {
                "requirement_id": "R1",
                "statement": "Prove P.",
                "mandatory": True,
                "applicability": "always",
                "claim_ids": ["C1"],
            }
        ],
        "external_results": [],
        "covered_ranges": [location],
        "unmapped_ranges": [],
    }
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "artifact_type": "correctness_completeness",
        "evaluation_id": "eval-test",
        "artifact_version": 1,
        "supersedes": None,
        "task_id": "task-test",
        "submission_id": "submission-test",
        "annotation": annotation,
        "target_claim_id": "C1",
        "claim_reviews": [
            {
                "claim_id": "C1",
                "module_id": "M1",
                "status": "supported",
                "local_inference": "supported",
                "dependency_support": "supported",
                "conclusion_support": "supported",
                "basis": "supported",
                "evidence": [location],
                "issue_ids": [],
                "checked_by": ["local-1"],
            }
        ],
        "requirements": [
            {
                "requirement_id": "R1",
                "status": "met",
                "basis": "met",
                "evidence": [location],
                "support_claim_ids": ["C1"],
                "checked_by": ["completeness-1"],
            }
        ],
        "issues": [],
        "pending_reasons": [],
        "decision": {
            "math_status": "pass",
            "completion_status": "pass",
            "zero_eligible": "not_eligible",
            "zero_reasons": [],
            "basis": "all supported",
            "decisive_issue_ids": [],
            "zero_checks": [],
        },
        "execution": {
            "stop_reason": "completed",
            "checked_scope": {
                "module_ids": ["M1"],
                "claim_ids": ["C1"],
                "requirement_ids": ["R1"],
            },
            "cancelled_scope": {
                "module_ids": [],
                "claim_ids": [],
                "requirement_ids": [],
            },
            "report_ids": ["annotation-1", "local-1", "completeness-1"],
            "stages": {
                "annotation": "completed",
                "math": "completed",
                "interface": "not_needed",
                "completeness": "completed",
            },
        },
        "evidence_ledger": [
            {
                "id": "E1",
                "source_type": "candidate",
                "summary": "target evidence",
                "locations": [location],
            }
        ],
        "generated_at": "2026-11-13T00:00:00Z",
    }


class SkeletonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controller = CoreController(SCHEMA_DIR)

    def test_prepare_and_resume_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec, case = task_spec_case(input_payload(), Path(directory))
            state, checkpoint = self.controller.prepare(
                spec,
                case,
                evaluation_id="eval-1",
                run_dir=Path(directory),
            )
            self.assertEqual(state.phase, "input_validated")
            self.assertTrue(checkpoint.is_file())
            self.assertEqual(checkpoint.suffix, ".toml")

            resumed = self.controller.resume(checkpoint)
            self.assertEqual(resumed.evaluation_id, "eval-1")
            self.assertEqual(resumed.spec_sha256, state.spec_sha256)

    def test_invalid_input_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec, _ = task_spec_case(input_payload(), Path(directory))
            draft = spec.path.read_text(encoding="utf-8").replace(
                'status = "reviewed"', 'status = "draft"'
            )
            spec.path.write_text(draft, encoding="utf-8")
            with self.assertRaises(TaskSpecError):
                type(spec).load(spec.path)

    def test_result_snapshot_is_schema_validated_and_written(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.controller.write_result_snapshot(
                result_payload(), Path(directory) / "correctness_completeness.toml"
            )
            self.assertTrue(path.is_file())

    def test_agent_backend_is_explicitly_unconfigured(self) -> None:
        request = AgentRequest(
            role="annotation",
            view={},
            prompt="not run in Step 2",
            deadline_seconds=1,
            run_id="eval-1",
        )
        with self.assertRaisesRegex(RuntimeError, "No agent backend"):
            UnavailableAgentRunner().run(request)


if __name__ == "__main__":
    unittest.main()
