import copy
import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.contract_validation import (
    ContractViolation, MATH_POLICY, MATH_ZERO, validate_whole_submission,
)
from frontieropt_eval.controller import CoreController, CoreRunConfig
from frontieropt_eval.evaluation import run_evaluation
from frontieropt_eval.final_scoring import validate_final_snapshot
from frontieropt_eval.schema_validation import SchemaRegistry
from frontieropt_eval.storage import TomlStore
from test_evaluation import evaluation_fixture, evaluation_runner, SCHEMAS
from test_core_controller import decisive_report, pending_decisive_report, local_report


class WholeSubmissionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.spec, self.case = evaluation_fixture(self.root / "fixture")
        self.runner = evaluation_runner(self.spec)
        self.reports = self.runner._responses

    def evaluate(self, resume=False):
        result = run_evaluation(
            self.spec, self.case, evaluation_id="strict", run_dir=self.root / "run",
            schema_dir=SCHEMAS, agent_runner=self.runner, resume=resume,
        )
        validate_final_snapshot(result, SchemaRegistry(SCHEMAS))
        self.assertEqual(result["math_policy"], MATH_POLICY)
        return result

    def flag_late(self, role, verdict="confirmed", repeat=False, mapped=True):
        report = self.reports[role][0]
        clean = copy.deepcopy(report)
        request = {
            "id": "extra-cost", "claim_ids": ["C1"] if mapped else [],
            "basis": "The optional cost omits the initialization calls.",
            "evidence": [{"material_id": "candidate", "ranges": [[2, 2]]}],
        }
        if role == "strength_checker":
            request.update(affects_eligibility=True, affected_item_ids=[])
            self.reports["reproduction_checker"].append(copy.deepcopy(self.reports["reproduction_checker"][0]))
        report.payload["review_requests"] = [request]
        self.reports[role].append(copy.deepcopy(report) if repeat else clean)
        check = pending_decisive_report if verdict == "pending" else decisive_report
        decision = check("independent", report.report_id)
        assessment = decision.payload["decisive_assessment"]
        assessment["affected_requirement_ids"] = []
        if verdict == "refuted":
            assessment.update(verdict="refuted", substantive="no", basis="Initialization was included.")
        elif verdict == "confirmed":
            assessment["basis"] = "The claimed bound excludes the required initialization."
        self.reports["decisive_checker"].append(decision)

    def test_reproduction_can_trigger_whole_answer_zero(self):
        self.flag_late("reproduction_checker")
        result = self.evaluate()
        self.assertEqual(result["decision"]["score"], 0)
        self.assertEqual(result["gates"]["math_status"], "fail")
        self.assertFalse(any(r.role == "strength_checker" for r in self.runner.requests))

    def test_strength_can_trigger_zero_and_resume_without_rechecking(self):
        self.flag_late("strength_checker")
        result = self.evaluate()
        self.assertEqual(result["decision"]["score"], 0)
        self.assertEqual(result["gates"]["math_status"], "fail")
        self.assertTrue(any((self.root / "run/history").glob("core.*")))
        count = len(self.runner.requests)
        self.assertEqual(self.evaluate(resume=True), result)
        self.assertEqual(len(self.runner.requests), count)

    def test_refutation_allows_original_tiers(self):
        self.flag_late("strength_checker", verdict="refuted")
        result = self.evaluate()
        self.assertEqual(result["decision"]["score"], 2)
        self.assertEqual(sum(r.role == "module_checker" for r in self.runner.requests), 1)

    def test_repeated_request_does_not_recurse_or_score(self):
        self.flag_late("strength_checker", verdict="refuted", repeat=True)
        result = self.evaluate()
        self.assertEqual(result["decision"]["status"], "pending")
        self.assertNotIn("score", result["decision"])
        self.assertEqual(sum(r.role == "decisive_checker" for r in self.runner.requests), 1)

    def test_unresolved_review_cannot_score(self):
        self.flag_late("reproduction_checker", verdict="pending")
        result = self.evaluate()
        self.assertEqual(result["decision"]["status"], "pending")
        self.assertNotIn("score", result["decision"])

    def test_unmapped_passage_does_not_get_a_fabricated_claim(self):
        self.flag_late("reproduction_checker", mapped=False)
        result = self.evaluate()
        self.assertEqual(result["decision"]["status"], "pending")
        self.assertNotIn("score", result["decision"])
        self.assertFalse(any(r.role == "decisive_checker" for r in self.runner.requests))

    def test_early_stop_is_an_optimization_only(self):
        for early in (True, False):
            with self.subTest(early=early):
                runner = evaluation_runner(self.spec)
                report = local_report("local", error=True)
                report.payload["observations"][0]["affected_requirement_ids"] = []
                runner._responses["module_checker"][0] = report
                decision = decisive_report("independent", "local")
                decision.payload["decisive_assessment"]["affected_requirement_ids"] = []
                runner._responses["decisive_checker"].append(decision)
                core = CoreController(
                    SCHEMAS, agent_runner=runner, config=CoreRunConfig(early_stop_on_math_error=early)
                ).run_core(self.spec, self.case, evaluation_id="strict", run_dir=self.root / str(early))
                self.assertEqual(core["decision"]["zero_reasons"], [MATH_ZERO])
                self.assertEqual(core["decision"]["math_status"], "fail")
                validate_whole_submission(core)
                core["issues"][0]["confirmation_report_ids"] = ["local"]
                with self.assertRaises(ContractViolation):
                    validate_whole_submission(core)

    def test_cannot_relabel_an_incomplete_review_as_pass(self):
        self.evaluate()
        core = TomlStore().load(self.root / "run/stages/core/correctness_completeness.toml")
        core["claim_reviews"][0]["checked_by"] = []
        with self.assertRaises(ContractViolation):
            validate_whole_submission(core)

    def test_all_dimensions_unchecked_cannot_pass(self):
        observation = self.reports["module_checker"][0].payload["observations"][0]
        observation["dimensions"] = dict.fromkeys(observation["dimensions"], "not_assessed")
        result = self.evaluate()
        self.assertEqual(result["decision"]["status"], "pending")
        self.assertNotIn("score", result["decision"])

    def test_contradictory_rejection_is_not_a_clearance(self):
        self.flag_late("strength_checker", verdict="refuted")
        self.reports["decisive_checker"][0].payload["decisive_assessment"]["substantive"] = "yes"
        with self.assertRaisesRegex(ContractViolation, "refuted"):
            self.evaluate()

    def test_harmless_slip_is_logged_without_changing_tiers(self):
        self.flag_late("strength_checker")
        self.reports["decisive_checker"][0].payload["decisive_assessment"].update(
            substantive="no", basis="The previous equality gives the exact weak bound. Strictness is unused."
        )
        self.assertEqual(self.evaluate()["decision"]["score"], 2)

    def test_interrupted_late_review_resumes_from_archived_state(self):
        self.flag_late("strength_checker")
        ruling = self.reports["decisive_checker"].pop()
        with self.assertRaisesRegex(RuntimeError, "No scripted response"):
            self.evaluate()
        self.reports["decisive_checker"].append(ruling)
        self.assertEqual(self.evaluate(resume=True)["decision"]["score"], 0)
        self.assertEqual(len(list((self.root / "run/history").glob("core.*"))), 1)

    def test_policy_is_present_in_each_scoring_request(self):
        self.flag_late("strength_checker")
        self.evaluate()
        self.assertTrue(self.runner.requests)
        for request in self.runner.requests:
            self.assertIn(MATH_POLICY, request.prompt)
            self.assertIn("independently confirmed", request.prompt)

    def test_pre_policy_binding_cannot_resume_as_strict(self):
        self.evaluate()
        manifest = self.root / "run/evaluation_manifest.toml"
        binding = TomlStore().load(manifest)
        del binding["math_policy"]
        TomlStore().save(manifest, binding)
        with self.assertRaises(ContractViolation):
            self.evaluate(resume=True)
