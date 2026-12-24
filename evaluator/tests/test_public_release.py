"""Offline checks for the release bundle and the whole-submission rule."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from frontieropt_eval.agent_runner import (
    AgentBackendError, AgentResponse, CodexAgentRunner, CodexAgentRunnerConfig,
    ScriptedAgentRunner,
)
from frontieropt_eval.cli import _asset_root
from frontieropt_eval.contract_validation import MATH_POLICY, MATH_ZERO
from frontieropt_eval.controller import CoreController
from frontieropt_eval.demo import run_demo
from frontieropt_eval.evaluation import ROLES
from frontieropt_eval.final_scoring import report_from_snapshot
from frontieropt_eval.schema_validation import SchemaRegistry
from test_core_controller import (
    compact_annotation, completeness_report, decisive_report, input_payload, local_report,
    task_spec_case,
)


class PublicReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.assets = _asset_root()
        self.runner = CodexAgentRunner(CodexAgentRunnerConfig(
            schema_dir=self.assets / "schemas", artifact_dir=self.root / "artifacts",
        ))

    def test_demo_is_offline_and_verifiable(self):
        run = self.root / "offline run"
        with patch("subprocess.run", side_effect=AssertionError("unexpected external process")):
            result = run_demo(self.assets, run)
        self.assertEqual(result["decision"]["score"], 3)
        self.assertEqual(result["math_policy"], MATH_POLICY)
        self.assertEqual(result["provenance"]["model"], "offline-example")
        self.assertEqual(result["execution"]["model_calls"], 0)
        self.assertFalse((run / "codex_home").exists())
        text = report_from_snapshot(run / "evaluation_result.toml", SchemaRegistry(self.assets / "schemas"))
        self.assertIn("3/3", text)
        with self.assertRaisesRegex(ValueError, "empty directory"):
            run_demo(self.assets, run)

    def test_offline_reports_cannot_be_applied_to_a_different_proof(self):
        copy = self.root / "assets"
        shutil.copytree(self.assets / "examples", copy / "examples")
        (copy / "examples/quadratic/candidate.md").write_text("Different proof.\n")
        with self.assertRaisesRegex(ValueError, "candidate.md"):
            run_demo(copy, self.root / "run")

    def test_role_files_cover_both_evidence_rules(self):
        for role in ROLES:
            self.assertTrue(self.runner._role_contract(role))
        local = self.runner._role_contract("module_checker")
        self.assertIn("set aside any repair you supplied", local)
        self.assertIn("Allow routine", local)
        self.assertIn("every reviewer-supplied", self.runner._role_contract("decisive_checker"))

    def test_missing_or_empty_contract_cannot_silently_change_judging(self):
        for body in (None, 'developer_instructions = ""'):
            with self.subTest(body=body):
                folder = self.root / ".codex/agents"
                folder.mkdir(parents=True, exist_ok=True)
                if body is not None:
                    (folder / "module_checker.toml").write_text(body)
                runner = CodexAgentRunner(CodexAgentRunnerConfig(
                    schema_dir=self.root / "schemas", artifact_dir=self.root / "output",
                ))
                with self.assertRaises(AgentBackendError):
                    runner._role_contract("module_checker")

    def _review_optional_example(self, example, verdict, justification):
        # These reports test routing and aggregation, never model accuracy.
        data = input_payload()
        data["problem"]["text"] = "Show that a square is nonnegative."
        data["requirements"][0]["statement"] = data["problem"]["text"]
        data["candidate"]["text"] = "For real x, x*x is nonnegative by the sign rule.\n" + example
        spec, case = task_spec_case(data, self.root)
        annotation = compact_annotation()
        annotation["modules"][0]["claim_ids"].append("C2")
        annotation["claims"][0].update(statement="A square is nonnegative.", evidence_ranges=[[1, 1]])
        annotation["claims"].append({"id": "C2", "module_id": "M1", "role": "other",
                                     "statement": example, "evidence_ranges": [[2, 2]]})
        first = {"material_id": "candidate", "ranges": [[1, 1]]}
        local = local_report("local", claim_ids=["C1", "C2"])
        local.payload["scope"]["locations"] = [{"material_id": "candidate", "ranges": [[1, 2]]}]
        primary, extra = local.payload["observations"]
        primary.update(evidence=[first], affected_requirement_ids=["R1"])
        extra.update(status="error_candidate", issue_type="assumption",
                     basis="Check the use of the example on its stated domain.")
        extra["dimensions"]["conclusion_support"] = "error_candidate"
        decision = decisive_report("review", "local", claim="C2")
        decision.payload["decisive_assessment"].update(
            verdict=verdict, substantive="yes" if verdict == "confirmed" else "no",
            basis=justification, affected_requirement_ids=[],
        )
        completion = completeness_report("completion", "R1", "met")
        completion.payload["observations"][0]["evidence"] = [first]
        scripted = ScriptedAgentRunner({
            "annotation": [AgentResponse("annotation", annotation)],
            "module_checker": [local],
            "decisive_checker": [decision],
            "completeness_checker": [completion],
        })
        core = CoreController(self.assets / "schemas", agent_runner=scripted).run_core(
            spec, case, evaluation_id="auxiliary", run_dir=self.root / "run",
        )
        checks = [req for req in scripted.requests if req.role == "decisive_checker"]
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0].view["affected_requirement_ids"], [])
        self.assertEqual(checks[0].view["concern"]["claim_id"], "C2")
        self.assertEqual(checks[0].view["candidate"]["text"], data["candidate"]["text"])
        return core["decision"]

    def test_unreachable_witness_can_fail_off_path(self):
        result = self._review_optional_example(
            "Projected gradient on [0,1] for x^2 with unit step takes 0 to 1.",
            "confirmed", "The derivative at zero is zero, so projection leaves zero fixed.",
        )
        self.assertEqual(result["zero_reasons"], [MATH_ZERO])

    def test_segment_restriction_can_be_cleared_without_changing_route(self):
        result = self._review_optional_example(
            "For Lipschitz f, integrate the a.e. derivative of t -> f(a+t(b-a)) on [0,1].",
            "refuted", "The restricted function is Lipschitz and absolutely continuous.",
        )
        self.assertEqual(result["math_status"], "pass")
        self.assertFalse(result["zero_reasons"])
