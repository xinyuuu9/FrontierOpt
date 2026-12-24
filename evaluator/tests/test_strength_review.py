from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.agent_runner import AgentResponse, ScriptedAgentRunner
from frontieropt_eval.contract_validation import ContractViolation, validate_human_strength_review
from frontieropt_eval.controller import CoreController
from frontieropt_eval.final_scoring import finalize_evaluation, validate_final_snapshot
from frontieropt_eval.schema_validation import SchemaRegistry
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.strength import StrengthRunConfig, apply_human_review
from frontieropt_eval.task_spec import sha256_file
from test_evaluation import evaluation_fixture
from test_strength import assessment

PROJECT = Path(__file__).resolve().parents[1]
SCHEMAS = PROJECT / "schemas"
REVIEW = json.loads((PROJECT / "tests/fixtures/strength_human_review.json").read_text())


class HumanStrengthReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.spec, self.case = evaluation_fixture(self.root / "fixture")
        primary, independent = assessment(self.spec), assessment(self.spec, "independent")
        primary["items"][1]["score"] = 0
        self.runner = ScriptedAgentRunner({"strength_checker": [
            AgentResponse("report-primary", primary), AgentResponse("report-independent", independent)]})
        self.paths = {"core": self.root / "fixture/core/correctness_completeness.toml",
                      "reproduction": self.root / "fixture/reproduction/pure_reproduction.toml",
                      "strength": self.root / "original/conclusion_strength.toml"}
        self.schemas = SchemaRegistry(SCHEMAS)
        self.source = CoreController(SCHEMAS, agent_runner=self.runner).run_strength(
            self.spec, self.case, core_result_path=self.paths["core"],
            reproduction_result_path=self.paths["reproduction"], evaluation_id="original-strength",
            run_dir=self.paths["strength"].parent, config=StrengthRunConfig(independent_review=True))
        self.review = {**copy.deepcopy(REVIEW), "source_path": str(self.paths["strength"]),
                       "source_sha256": sha256_file(self.paths["strength"])}

    def reviewed(self, source=None, review=None):
        return apply_human_review(source or self.source, review or self.review, self.spec.strength_view())

    def test_review_preserves_originals_and_only_resolves_the_named_disagreement(self):
        before = {p: sha256_file(p) for p in self.paths.values()}
        result = self.reviewed()
        self.schemas.validate("conclusion_strength.schema.json", result)
        validate_human_strength_review(result, self.spec.strength_view(), self.schemas)
        self.assertEqual(result["decision"]["strength_status"], "completed")
        self.assertEqual([i["score"] for i in result["items"]], [0.5, 0])
        self.assertEqual(result["items"][0], self.source["items"][0])
        self.assertEqual(result["items"][1]["proposals"], self.source["items"][1]["proposals"])
        self.assertEqual(result["assessments"], self.source["assessments"])
        self.assertEqual(result["execution"]["checker_calls"], 0)
        self.assertEqual(result["execution"]["reused_reports"], 2)
        self.assertEqual(result["artifact_version"], 2)
        self.assertEqual(before, {p: sha256_file(p) for p in self.paths.values()})
        self.assertEqual(len(self.runner.requests), 2)

    def test_illegal_decisions_do_not_clear_pending(self):
        mutations = [lambda r: r["decisions"][0].update(score=0.25),
                     lambda r: r["decisions"][0].update(score=False),
                     lambda r: r["decisions"][0].update(item_id="unknown"),
                     lambda r: r["decisions"][0].update(item_id="scope"),
                     lambda r: r["decisions"].append(copy.deepcopy(r["decisions"][0])),
                     lambda r: r.update(authorization=" ")]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                review = copy.deepcopy(self.review)
                mutate(review)
                with self.assertRaises(ValueError):
                    self.reviewed(review=review)
        self.assertEqual(self.source["items"][1]["status"], "pending")

    def test_review_cannot_clear_math_technical_eligibility_or_missing_evidence(self):
        mutations = [lambda s: s["review_requests"].append({"id": "math"}),
                     lambda s: s["task_validity"].update(status="pending"),
                     lambda s: s["assessments"][1].update(status="pending_technical"),
                     lambda s: s["pending_reasons"].append({"code": "pending_technical"}),
                     lambda s: s["items"][1]["proposals"][1].update(status="pending")]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                source = copy.deepcopy(self.source)
                mutate(source)
                with self.assertRaises(ValueError):
                    self.reviewed(source=source)

    def test_partial_review_keeps_other_disagreements_pending(self):
        source = copy.deepcopy(self.source)
        source["items"][0].update(status="pending", basis="scores disagree")
        source["items"][0].pop("score")
        source["items"][0]["proposals"][0]["score"] = 0
        source["pending_reasons"].append({"code": "pending_item", "item_ids": ["scope"], "basis": "scores disagree"})
        result = self.reviewed(source=source)
        self.assertEqual(result["decision"]["strength_status"], "pending")
        self.assertNotIn("score", result["items"][0])
        self.assertEqual(result["items"][1]["score"], 0)
        self.assertEqual(result["pending_reasons"][0]["item_ids"], ["scope"])

    def test_final_score_replays_review_and_detects_changes_to_source_and_undeclared_items(self):
        original = finalize_evaluation(self.spec, self.case, evaluation_id="original", stage_paths=self.paths,
                                       run_dir=self.root / "original", schemas=self.schemas)
        self.assertEqual(original["decision"]["status"], "pending")
        path = self.root / "reviewed/conclusion_strength.toml"
        reviewed = self.reviewed()
        TomlStore().save(path, reviewed)
        paths = {**self.paths, "strength": path}
        result = finalize_evaluation(self.spec, self.case, evaluation_id="reviewed", stage_paths=paths,
                                     run_dir=path.parent, schemas=self.schemas)
        self.assertEqual(result["decision"]["score"], 1.5)
        validate_final_snapshot(result, self.schemas)
        self.assertEqual(TomlStore().load(self.root / "original/evaluation_result.toml"), original)
        forged = copy.deepcopy(reviewed)
        forged["items"][0]["score"] = 1
        TomlStore().save(path, forged)
        with self.assertRaisesRegex(ContractViolation, "differs from its declared source"):
            finalize_evaluation(self.spec, self.case, evaluation_id="forged", stage_paths=paths,
                                run_dir=self.root / "forged", schemas=self.schemas)
        TomlStore().save(path, reviewed)
        self.paths["strength"].write_text(self.paths["strength"].read_text() + "\n")
        with self.assertRaisesRegex(ContractViolation, "human review source hash"):
            validate_final_snapshot(result, self.schemas)


if __name__ == "__main__":
    unittest.main()
