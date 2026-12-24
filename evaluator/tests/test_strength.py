from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from frontieropt_eval.agent_runner import (
    AgentBackendError, AgentRequest, AgentResponse, AgentTimeout,
    CodexAgentRunner, CodexAgentRunnerConfig, ScriptedAgentRunner,
)
from frontieropt_eval.cli import main
from frontieropt_eval.contract_validation import ContractViolation, validate_strength_report
from frontieropt_eval.controller import CoreController
from frontieropt_eval.schema_validation import SchemaRegistry
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.strength import CHECK_PROTOCOL, StrengthRunConfig, combine_assessments
from frontieropt_eval.task_spec import EvaluationCase, TaskSpec, sha256_file
from test_reproduction import demo_case, report_for
from test_codex_agent_runner import write_fake_codex

PROJECT = Path(__file__).resolve().parents[1]
SCHEMAS = PROJECT / "schemas"
FIXTURES = json.loads((PROJECT / "tests/fixtures/strength_cases.json").read_text())


def strength_case(root: Path, *, reproduced: bool = False):
    spec, case, core = demo_case(root)
    data = copy.deepcopy(spec.raw)
    data["gates"].append({"id": "VALIDITY_42", "name": "Task validity", "failure_consequence": "zero"})
    data["strength_levels"] = {"scores": [0, 0.5, 1]}
    data["strength_items"] = [{"id": "scope", "criterion": "Compare assumptions"},
                              {"id": "bounds", "criterion": "Compare full resource bounds"}]
    data["references"][0]["roles"].append("strength")
    TomlStore().save(spec.path, data)
    spec = TaskSpec.load(spec.path)
    case_data = TomlStore().load(case.path)
    case_data["spec_sha256"] = spec.sha256
    TomlStore().save(case.path, case_data)
    case = EvaluationCase.load(case.path)
    # Synthetic fixtures keep their task binding consistent before either new stage.
    core_data = TomlStore().load(core)
    core_data["spec_sha256"] = spec.sha256
    TomlStore().save(core, core_data)
    receipt = report_for(spec)
    if not reproduced:
        receipt.payload["targets"][0]["dimensions"]["conclusion"] = "different"
    reproduction = root / "reproduction/pure_reproduction.toml"
    CoreController(SCHEMAS, agent_runner=ScriptedAgentRunner({"reproduction_checker": [receipt]})).run_reproduction(
        spec, case, core_result_path=core, evaluation_id="offline-reproduction", run_dir=reproduction.parent,
    )
    return spec, case, core, reproduction


def assessment(spec, kind="primary", score=0.5, validity="pass"):
    evidence = [{"material_id": "candidate", "ranges": [[1, 1]]},
                {"material_id": "rubric", "ranges": [[1, 1]]},
                {"material_id": "REF_1", "ranges": [[2, 3]]}]
    items = [] if validity in {"fail", "pending"} else [
        {"item_id": item["id"], "status": "pending" if score is None else "scored", "score": score,
         "claim_ids": ["C1"], "issue_ids": [], "comparison_scope": "Same problem, guarantee and resource budget",
         "basis": "The supplied candidate and baseline support this tier.", "evidence": copy.deepcopy(evidence)}
        for item in spec.strength_view()
    ]
    return {"protocol_version": CHECK_PROTOCOL, "artifact_type": "strength_check", "report_id": f"report-{kind}",
            "assessment_kind": kind,
            "task_validity": {"status": validity, "source_gate_ids": ["VALIDITY_42"],
                              "basis": "Applicable task-validity clause checked with original evidence.",
                              "evidence": evidence[:2]}, "items": items, "review_requests": []}


class StrengthTests(unittest.TestCase):
    def run_stage(self, spec, case, core, reproduction, root, runner, *, independent=True, name="strength"):
        return CoreController(SCHEMAS, agent_runner=runner).run_strength(
            spec, case, core_result_path=core, reproduction_result_path=reproduction,
            evaluation_id="offline-strength", run_dir=root / name,
            config=StrengthRunConfig(independent_review=independent),
        )

    def test_fixed_score_and_validity_consensus_cases(self):
        with tempfile.TemporaryDirectory() as directory:
            spec, _, _, _ = strength_case(Path(directory))
            for case in FIXTURES:
                with self.subTest(case=case["id"]):
                    validities = case.get("validity", ["pass", "pass"])
                    reports = [assessment(spec, kind, score, validity)
                               for kind, score, validity in zip(["primary", "independent"], case["scores"], validities)]
                    for report in reports:
                        SchemaRegistry(SCHEMAS).validate("strength_check.schema.json", report)
                    result = combine_assessments(spec.strength_view(), reports, ["primary", "independent"], upstream_passed=True)
                    self.assertEqual(result["items"][0]["status"], case["expected_status"])
                    self.assertEqual(result["decision"]["zero_eligible"], case["expected_zero"])
                    for item in result["items"]:
                        self.assertEqual("score" in item, item["status"] == "scored")

    def test_two_blind_assessments_preserve_sources_and_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            hashes = [sha256_file(p) for p in (spec.path, case.candidate_path, core, reproduction)]
            runner = ScriptedAgentRunner({"strength_checker": [AgentResponse(f"report-{k}", assessment(spec, k))
                                                               for k in ("primary", "independent")]})
            result = self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertEqual(result["decision"]["strength_status"], "completed")
            self.assertEqual(result["execution"]["checker_calls"], 2)
            self.assertNotIn("report-primary", json.dumps(runner.requests[1].view))
            self.assertEqual([sha256_file(p) for p in (spec.path, case.candidate_path, core, reproduction)], hashes)
            restored = TomlStore().load(root / "strength/conclusion_strength.toml")
            self.assertEqual(restored, result)
            self.assertEqual([item["score"] for item in restored["items"]], [0.5, 0.5])
            with self.assertRaisesRegex(ContractViolation, "already exists"):
                self.run_stage(spec, case, core, reproduction, root, runner)

    def test_disagreement_and_pending_are_not_fake_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            p, i = assessment(spec), assessment(spec, "independent")
            p["items"][0]["score"] = 0
            i["items"][1].update(status="pending", score=None)
            runner = ScriptedAgentRunner({"strength_checker": [AgentResponse("report-primary", p), AgentResponse("report-independent", i)]})
            result = self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertEqual(result["decision"]["strength_status"], "pending")
            self.assertTrue(all(item["status"] == "pending" and "score" not in item for item in result["items"]))
            self.assertEqual(result["items"][0]["proposals"][0]["score"], 0)
            self.assertNotIn("score", result["items"][1]["proposals"][1])

    def test_new_math_concern_blocks_only_affected_items_and_preserves_core(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            report = assessment(spec)
            report["review_requests"] = [{"id": "review-1", "claim_ids": ["C1"], "affected_item_ids": ["bounds"],
                                          "affects_eligibility": True, "basis": "A target-relevant supporting inequality needs review.",
                                          "evidence": [{"material_id": "candidate", "ranges": [[1, 1]]}]}]
            before = core.read_bytes()
            runner = ScriptedAgentRunner({"strength_checker": [AgentResponse("report-primary", report)]})
            result = self.run_stage(spec, case, core, reproduction, root, runner, independent=False)
            self.assertEqual([i["status"] for i in result["items"]], ["scored", "pending"])
            self.assertEqual(result["decision"]["strength_status"], "pending")
            self.assertEqual(core.read_bytes(), before)
            self.assertEqual(len(runner.requests), 1)

    def test_grade_critical_review_blocks_only_named_item_despite_matching_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            primary, independent = assessment(spec), assessment(spec, "independent")
            independent["review_requests"] = [{
                "id": "review-bounds", "claim_ids": ["C1"], "affected_item_ids": ["bounds"],
                "affects_eligibility": False,
                "basis": "A missing uniformity hypothesis could make the bounds tier 0 rather than 0.5.",
                "evidence": [{"material_id": "candidate", "ranges": [[1, 1]]}],
            }]
            runner = ScriptedAgentRunner({"strength_checker": [
                AgentResponse("report-primary", primary), AgentResponse("report-independent", independent),
            ]})
            result = self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertEqual([i["status"] for i in result["items"]], ["scored", "pending"])
            self.assertEqual(result["items"][0]["score"], 0.5)
            self.assertNotIn("score", result["items"][1])
            self.assertEqual(result["decision"]["zero_eligible"], "not_eligible")
            self.assertEqual(len(runner.requests), 2)

    def test_illegal_report_values_ids_ranges_and_scores_are_technical_pending(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            mutations = [
                lambda p: p["items"][0].update(score=0.25),
                lambda p: p["items"][0].update(claim_ids=["unknown"]),
                lambda p: p["items"][0].update(issue_ids=["unknown"]),
                lambda p: p["items"].pop(),
                lambda p: p["items"][0]["evidence"][0].update(ranges=[[1, 900000]]),
                lambda p: p["task_validity"].update(source_gate_ids=["G1"]),
                lambda p: p["items"][0].update(status="pending", score=0),
            ]
            for index, mutate in enumerate(mutations):
                with self.subTest(index=index):
                    report = assessment(spec)
                    mutate(report)
                    runner = ScriptedAgentRunner({"strength_checker": [AgentResponse("report-primary", report)]})
                    result = self.run_stage(spec, case, core, reproduction, root, runner, independent=False, name=f"invalid-{index}")
                    self.assertEqual(result["decision"]["zero_eligible"], "pending")
                    self.assertEqual(result["assessments"][0]["status"], "pending_technical")
                    self.assertFalse(list((root / f"invalid-{index}/reports/strength").glob("*.json")))

    def test_timeout_does_not_turn_into_zero_or_trigger_a_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            class TimeoutRunner:
                def __init__(self): self.calls = 0
                def run(self, request):
                    self.calls += 1
                    raise AgentTimeout("timeout")
            runner = TimeoutRunner()
            result = self.run_stage(spec, case, core, reproduction, root, runner, independent=False)
            self.assertEqual(runner.calls, 1)
            self.assertEqual(result["decision"]["zero_eligible"], "pending")
            self.assertEqual(result["decision"]["strength_status"], "pending")

    def test_upstream_reproduction_failure_skips_strength(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root, reproduced=True)
            runner = ScriptedAgentRunner({})
            result = self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertEqual(result["execution"]["stage"], "not_run")
            self.assertFalse(runner.requests)

    def test_resume_reuses_one_report_without_reexposing_it_to_reviewer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            class Interrupted:
                def run(self, request):
                    if request.view["assessment_kind"] == "independent": raise RuntimeError("interrupted")
                    return AgentResponse("report-primary", assessment(spec))
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                self.run_stage(spec, case, core, reproduction, root, Interrupted())
            runner = ScriptedAgentRunner({"strength_checker": [AgentResponse("report-independent", assessment(spec, "independent"))]})
            result = self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertEqual(result["execution"]["checker_calls"], 1)
            self.assertEqual(result["execution"]["reused_reports"], 1)
            self.assertNotIn("report-primary", json.dumps(runner.requests[0].view))

    def test_revised_contract_cannot_resume_cached_assessment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            class Interrupted:
                def run(self, request):
                    if request.view["assessment_kind"] == "independent":
                        raise RuntimeError("interrupted")
                    return AgentResponse("report-primary", assessment(spec))
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                self.run_stage(spec, case, core, reproduction, root, Interrupted())
            cached = root / "strength/reports/strength/primary.json"
            before = cached.read_bytes()
            role_path = PROJECT / ".codex/agents/strength_checker.toml"
            runner = ScriptedAgentRunner({})
            def revised_hash(path):
                return "revised-contract-hash" if path == role_path else sha256_file(path)
            with patch("frontieropt_eval.controller.sha256_file", side_effect=revised_hash):
                with self.assertRaisesRegex(ContractViolation, "different inputs or configuration"):
                    self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertFalse(runner.requests)
            self.assertEqual(cached.read_bytes(), before)

    def test_modified_core_or_candidate_cannot_reuse_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            data = TomlStore().load(core)
            data["decision"]["basis"] = "revised core"
            TomlStore().save(core, data)
            runner = ScriptedAgentRunner({})
            with self.assertRaisesRegex(ContractViolation, "different core"):
                self.run_stage(spec, case, core, reproduction, root, runner)
            self.assertFalse(runner.requests)

    def test_per_item_tiers_and_unresolved_metadata_are_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            spec, _, _, _ = strength_case(Path(directory))
            before = spec.path.read_bytes()
            raw = copy.deepcopy(spec.raw)
            raw["strength_items"] = [{"id": "one", "scores": [0, 1.5, 3]}, {"id": "two"}, {"id": "bonus"}]
            raw["strength_levels"]["scores"] = {"two": [0, 0.75, 1.5], "semantic_label": 1}
            changed = TaskSpec(spec.path, raw, spec.sha256)
            self.assertEqual([i["allowed_scores"] for i in changed.strength_view()], [[0, 1.5, 3], [0, 0.75, 1.5], []])
            self.assertEqual(spec.path.read_bytes(), before)

    def test_restarted_codex_runner_keeps_existing_receipts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, _, _, _ = strength_case(root)
            fake = write_fake_codex(root)
            config = CodexAgentRunnerConfig(schema_dir=SCHEMAS, artifact_dir=root / "artifacts",
                                           codex_binary=(sys.executable, str(fake)))
            request = AgentRequest("strength_checker", {}, "test", 5, "same-run", "strength", "strength_check.schema.json")
            with patch.dict(os.environ, {"FAKE_CODEX_PAYLOAD": json.dumps(assessment(spec))}):
                first = CodexAgentRunner(config).run(request)
                original = Path(first.metadata["artifact_dir"]) / "last_message.json"
                before = original.read_bytes()
                second = CodexAgentRunner(config).run(request)
            self.assertNotEqual(first.metadata["artifact_dir"], second.metadata["artifact_dir"])
            self.assertEqual(original.read_bytes(), before)

    def test_revised_role_reaches_primary_and_independent_prompts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, _, _, _ = strength_case(root)
            fake = write_fake_codex(root)
            runner = CodexAgentRunner(CodexAgentRunnerConfig(
                schema_dir=SCHEMAS, artifact_dir=root / "artifacts",
                codex_binary=(sys.executable, str(fake)),
            ))
            contract = tomllib.loads((PROJECT / ".codex/agents/strength_checker.toml").read_text())
            for kind in ("primary", "independent"):
                with self.subTest(kind=kind):
                    request = AgentRequest("strength_checker", {"assessment_kind": kind},
                                           "Assess strength from original materials.", 0, "prompt-test",
                                           "strength", "strength_check.schema.json")
                    with patch.dict(os.environ, {"FAKE_CODEX_PAYLOAD": json.dumps(assessment(spec, kind))}):
                        response = runner.run(request)
                    prompt = Path(response.metadata["prompt_path"]).read_text()
                    self.assertIn(contract["developer_instructions"].strip(), prompt)
                    self.assertIn(f'"assessment_kind": "{kind}"', prompt)
                    self.assertNotIn("report-primary", prompt)
                    self.assertNotIn("report-independent", prompt)

    def test_strength_timeout_is_optional(self):
        self.assertEqual(StrengthRunConfig().checker_seconds, 0)
        self.assertEqual(StrengthRunConfig(checker_seconds=60).checker_seconds, 60)
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            StrengthRunConfig(checker_seconds=-1)

    def test_cli_and_fake_codex_provider_accept_nullable_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core, reproduction = strength_case(root)
            report = assessment(spec, score=None)
            fake = write_fake_codex(root)
            runner = CodexAgentRunner(CodexAgentRunnerConfig(schema_dir=SCHEMAS, artifact_dir=root / "artifacts",
                                                            codex_binary=(sys.executable, str(fake))))
            with patch.dict(os.environ, {"FAKE_CODEX_PAYLOAD": json.dumps(report)}):
                result = self.run_stage(spec, case, core, reproduction, root, runner, independent=False)
            self.assertEqual(result["decision"]["strength_status"], "pending")
            artifact = next((root / "artifacts").glob("*"))
            self.assertIn("First assess task_validity", (artifact / "prompt.txt").read_text())
            provider = json.loads((artifact / "output_schema.json").read_text())
            self.assertEqual(provider["$defs"]["item"]["properties"]["score"]["type"], ["number", "null"])
            self.assertEqual(set(provider["properties"]), set(provider["required"]))
            provider_range = provider["$defs"]["range"]
            self.assertNotIn("prefixItems", provider_range)
            self.assertEqual(provider_range["items"], {"type": "integer", "minimum": 1})
            self.assertEqual([provider_range["minItems"], provider_range["maxItems"]], [2, 2])
            malformed = copy.deepcopy(report)
            malformed["items"][0]["evidence"][0]["ranges"][0].append(1)
            with self.assertRaises(ValueError):
                SchemaRegistry(SCHEMAS).validate("strength_check.schema.json", malformed)
            with self.assertRaisesRegex(AgentBackendError, "requires strength_check"):
                runner.run(AgentRequest("strength_checker", {}, "bad", 5, "bad"))
            scripted = ScriptedAgentRunner({"strength_checker": [AgentResponse("report-primary", assessment(spec))]})
            with patch("frontieropt_eval.cli.CodexAgentRunner", return_value=scripted) as constructor:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["strength", "--case", str(case.path), "--core-result", str(core),
                                           "--reproduction-result", str(reproduction), "--run-dir", str(root / "cli"),
                                           "--evaluation-id", "cli-strength"]), 0)
            self.assertEqual(scripted.requests[0].deadline_seconds, 0)
            self.assertEqual(constructor.call_args.args[0].reasoning_effort, "max")
            self.assertIn("features.plugins=false", constructor.call_args.args[0].extra_config)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["validate-result", str(root / "cli/conclusion_strength.toml")]), 0)


if __name__ == "__main__":
    unittest.main()
