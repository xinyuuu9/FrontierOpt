from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from frontieropt_eval.agent_runner import (
    AgentBackendError, AgentRequest, AgentResponse, AgentTimeout,
    CodexAgentRunner, CodexAgentRunnerConfig, ScriptedAgentRunner,
)
from frontieropt_eval.cli import main
from frontieropt_eval.contract_validation import (
    ContractViolation, validate_reproduction_result,
)
from frontieropt_eval.controller import CoreController
from frontieropt_eval.reproduction import (
    CHECK_PROTOCOL, ReproductionRunConfig, derive_reproduction_decision, derive_target_status,
)
from frontieropt_eval.schema_validation import SchemaRegistry, SchemaValidationError
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.task_spec import EvaluationCase, TaskSpec, TaskSpecError, sha256_file

from test_core_controller import (
    compact_annotation, completeness_report, decisive_report, input_payload, local_report, task_spec_case,
)
from test_codex_agent_runner import write_fake_codex


PROJECT = Path(__file__).resolve().parents[1]
SCHEMAS = PROJECT / "schemas"
FIXTURES = json.loads((PROJECT / "tests/fixtures/reproduction_cases.json").read_text())


def demo_case(root: Path, *, reference_count: int = 1, conditional: bool = False):
    spec, case = task_spec_case(input_payload(), root)
    data = copy.deepcopy(spec.raw)
    data["gates"] = [{"id": "G3", "name": "Pure reproduction", "failure_consequence": "0 points"}]
    data["references"] = []
    data["reproduction_targets"] = []
    for index in range(1, reference_count + 1):
        reference_path = spec.path.parent / f"reference-{index}.md"
        reference_path.write_text("Assume Q.\nTheorem P.\nProof of P.\n", encoding="utf-8")
        data["references"].append({
            "id": f"REF_{index}", "path": reference_path.name,
            "sha256": sha256_file(reference_path), "roles": ["reproduction"],
            "public_at_freeze": True, "public_sources": ["Synthetic public test fixture"],
        })
        for suffix in ("A", "B"):
            target = {
                "id": f"REPRO_{index}{suffix}", "reference_id": f"REF_{index}",
                "target": "Theorem P", "location": "lines 2-3",
            }
            if conditional:
                target.update(applicability="conditional", applicability_condition="The candidate uses branch X.")
            data["reproduction_targets"].append(target)
    TomlStore().save(spec.path, data)
    spec = TaskSpec.load(spec.path)
    case_data = TomlStore().load(case.path)
    case_data["spec_sha256"] = spec.sha256
    TomlStore().save(case.path, case_data)
    case = EvaluationCase.load(case.path)
    core_runner = ScriptedAgentRunner({
        "annotation": [AgentResponse("annotation", compact_annotation())],
        "module_checker": [local_report("local")],
        "completeness_checker": [completeness_report("completion", "R1", "met")],
    })
    CoreController(SCHEMAS, agent_runner=core_runner).run_core(
        spec, case, evaluation_id="offline-core", run_dir=root / "core",
    )
    return spec, case, root / "core/correctness_completeness.toml"


def report_for(spec: TaskSpec, reference_id: str = "REF_1") -> AgentResponse:
    targets = []
    for target in spec.reproduction_targets:
        if target["reference_id"] != reference_id:
            continue
        observation = copy.deepcopy(FIXTURES["base_observation"])
        observation["target_id"] = target["id"]
        observation["reference_evidence"][0]["reference_id"] = reference_id
        targets.append(observation)
    report_id = f"report-{reference_id}"
    return AgentResponse(report_id, {
        "protocol_version": CHECK_PROTOCOL, "artifact_type": "reproduction_check",
        "report_id": report_id, "reference_id": reference_id, "targets": targets,
        "additional_contribution": {
            "status": "none", "candidate_claim_ids": [], "candidate_evidence": [],
            "basis": "The full candidate contains no other substantive result.",
        },
    })


class ReproductionTests(unittest.TestCase):
    def run_stage(self, spec, case, core, root, runner, *, name="reproduction"):
        return CoreController(SCHEMAS, agent_runner=runner).run_reproduction(
            spec, case, core_result_path=core, evaluation_id="offline-reproduction",
            run_dir=root / name, config=ReproductionRunConfig(max_parallel_references=1),
        )

    def test_reject_private_undesignated_or_unverified_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            ref = spec.raw["references"][0]
            good = dict(ref)
            for change in ({"public_at_freeze": False}, {"public_at_freeze": "true"},
                           {"roles": ["strength"]}, {"public_sources": []},
                           {"public_sources": [" "]}, {"source_kind": "internal-manuscript"},
                           {"sha256": ""}, {"sha256": "z" * 64}):
                ref.clear()
                ref.update(good, **change)
                with self.subTest(change=change), self.assertRaisesRegex(TaskSpecError, "public"):
                    spec.validate(allow_draft=True)
            ref.clear()
            ref.update(good)
            del ref["public_at_freeze"]
            runner = ScriptedAgentRunner({})
            with self.assertRaisesRegex(TaskSpecError, "public"):
                self.run_stage(spec, case, core, root, runner)
            self.assertFalse(runner.requests)

    def test_strength_only_material_never_enters_reproduction_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            spec.raw["references"].append({"id": "HIDDEN", "roles": ["strength"],
                                          "public_at_freeze": False, "title": "for comparison only"})
            runner = ScriptedAgentRunner({"reproduction_checker": [report_for(spec)]})
            result = self.run_stage(spec, case, core, root, runner)
            view = runner.requests[0].view
            self.assertNotIn("rubric", view)
            self.assertNotIn("HIDDEN", json.dumps(view))
            self.assertEqual([r["id"] for r in view["references"]], ["REF_1"])
            self.assertEqual(result["execution"]["reference_ids"], ["REF_1"])
            result["references"].append({"reference_id": "HIDDEN", "sha256": "0"*64})
            with self.assertRaisesRegex(ContractViolation, "scope"):
                validate_reproduction_result(result, spec.reproduction_targets)

    def test_empty_scope_rejects_a_fabricated_checker_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, reference_count=0)
            runner = ScriptedAgentRunner({})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertFalse(runner.requests)
            result["execution"]["stage"] = "completed"
            with self.assertRaisesRegex(ContractViolation, "not_needed"):
                validate_reproduction_result(result, [])

    def test_fixed_comparison_cases(self) -> None:
        schemas = SchemaRegistry(SCHEMAS)
        for case in FIXTURES["cases"]:
            with self.subTest(case=case["id"]):
                observation = copy.deepcopy(FIXTURES["base_observation"])
                updates = copy.deepcopy(case["patch"])
                observation["dimensions"].update(updates.pop("dimensions", {}))
                observation.update(updates)
                status = derive_target_status(observation)
                decision = derive_reproduction_decision(
                    [{**observation, "status": status}],
                    [{"status": case.get("extra_status", "none")}], gate_id="G3",
                )
                actual = [status, decision["pure_reproduction"], decision["gate_status"], decision["zero_eligible"]]
                self.assertEqual(actual, case["expected"])
                payload = {
                    "protocol_version": CHECK_PROTOCOL, "artifact_type": "reproduction_check",
                    "report_id": "fixture-report", "reference_id": "REF_1",
                    "targets": [observation],
                    "additional_contribution": {
                        "status": "none", "candidate_claim_ids": [], "candidate_evidence": [],
                        "basis": "No additional result.",
                    },
                }
                schemas.validate("reproduction_check.schema.json", payload)

    def test_observation_schema_rejects_agent_decisions(self) -> None:
        schemas = SchemaRegistry(SCHEMAS)
        base = {
            "protocol_version": CHECK_PROTOCOL, "artifact_type": "reproduction_check",
            "report_id": "schema-boundary", "reference_id": "REF_1",
            "targets": [copy.deepcopy(FIXTURES["base_observation"])],
            "additional_contribution": {
                "status": "none", "candidate_claim_ids": [], "candidate_evidence": [],
                "basis": "No extra results.",
            },
        }
        for field in ("pure_reproduction", "gate_status", "zero_eligible", "final_score"):
            with self.subTest(field=field):
                payload = copy.deepcopy(base)
                payload[field] = "eligible"
                with self.assertRaises(SchemaValidationError):
                    schemas.validate("reproduction_check.schema.json", payload)
        payload = copy.deepcopy(base)
        payload["targets"][0]["status"] = "matched"
        with self.assertRaises(SchemaValidationError):
            schemas.validate("reproduction_check.schema.json", payload)

    def test_unchecked_work_cannot_support_a_zero_decision(self) -> None:
        for targets, extras in (([{"status": "not_run"}], [{"status": "none"}]),
                                ([{"status": "matched"}], [])):
            decision = derive_reproduction_decision(targets, extras, gate_id="G3")
            self.assertEqual(decision["pure_reproduction"], "pending")
            self.assertEqual(decision["zero_eligible"], "pending")

    def test_stage_writes_toml_without_changing_core_or_case(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            before = {path: path.read_bytes() for path in (core, case.path, spec.path, case.candidate_path)}
            runner = ScriptedAgentRunner({"reproduction_checker": [report_for(spec)]})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertEqual(result["decision"]["pure_reproduction"], "yes")
            self.assertEqual(result["decision"]["zero_eligible"], "eligible")
            self.assertEqual(result["core_result_sha256"], sha256_file(core))
            self.assertEqual(len(runner.requests), 1)  # Two targets, one reference call.
            request = runner.requests[0]
            self.assertEqual(request.role, "reproduction_checker")
            self.assertEqual(request.schema_name, "reproduction_check.schema.json")
            self.assertEqual(request.view["candidate"]["text"], "1: Assume Q.\n2: Therefore P.")
            self.assertIn("3: Proof of P.", request.view["references"][0]["text"])
            saved = TomlStore().load(root / "reproduction/pure_reproduction.toml")
            self.assertEqual(result, saved)
            SchemaRegistry(SCHEMAS).validate("pure_reproduction.schema.json", saved)
            for path, content in before.items():
                self.assertEqual(path.read_bytes(), content)
            with self.assertRaisesRegex(ContractViolation, "already exists"):
                self.run_stage(spec, case, core, root, runner)
            self.assertEqual(len(runner.requests), 1)

    def test_candidate_wide_additional_result_prevents_pure_reproduction(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            report = report_for(spec)
            report.payload["additional_contribution"] = {
                "status": "substantive", "candidate_claim_ids": ["C1"],
                "candidate_evidence": [{"material_id": "candidate", "ranges": [[2, 2]]}],
                "basis": "A separate candidate theorem is outside the designated set.",
            }
            runner = ScriptedAgentRunner({"reproduction_checker": [report]})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertTrue(all(item["status"] == "matched" for item in result["targets"]))
            self.assertEqual(result["decision"]["pure_reproduction"], "no")
            tampered = copy.deepcopy(result)
            tampered["decision"]["zero_eligible"] = "eligible"
            with self.assertRaisesRegex(ContractViolation, "deterministic aggregation"):
                validate_reproduction_result(tampered, spec.reproduction_targets)

    def test_core_fail_or_pending_skips_all_agent_calls(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            for index, (key, status) in enumerate((("math_status", "fail"), ("completion_status", "pending"))):
                data = TomlStore().load(core)
                if status == "fail":
                    data = CoreController(SCHEMAS, agent_runner=ScriptedAgentRunner({
                        "annotation": [AgentResponse("ann-zero", compact_annotation())],
                        "module_checker": [local_report("math-1", error=True)],
                        "decisive_checker": [decisive_report("confirmed")],
                    })).run_core(spec, case, evaluation_id="genuine-zero", run_dir=root/"genuine-zero")
                else:
                    data["decision"][key] = status
                    data["decision"]["zero_eligible"] = "pending"
                path = root / f"core-{index}.toml"
                TomlStore().save(path, data)
                runner = ScriptedAgentRunner({})
                result = self.run_stage(spec, case, path, root, runner, name=f"skipped-{index}")
                self.assertEqual(result["execution"]["stage"], "not_run")
                self.assertEqual(result["decision"]["gate_status"], "not_run")
                self.assertTrue(all(item["status"] == "not_run" for item in result["targets"]))
                self.assertFalse(runner.requests)

    def test_timeout_and_backend_failure_remain_pending(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            for index, error in enumerate((AgentTimeout("timeout"), AgentBackendError("backend unavailable"))):
                with self.subTest(error=type(error).__name__):
                    class FailingRunner:
                        def run(self, request):
                            raise error
                    result = self.run_stage(spec, case, core, root, FailingRunner(), name=f"failure-{index}")
                    self.assertEqual(result["decision"]["zero_eligible"], "pending")
                    self.assertEqual(result["execution"]["stop_reason"], "pending_technical")
                    self.assertFalse(result["execution"]["report_ids"])
                    self.assertTrue(all(item["status"] == "pending" for item in result["targets"]))

    def test_host_rejects_bad_target_claim_and_evidence_scope(self) -> None:
        def missing_target(report):
            report["targets"].pop()
        def unknown_target(report):
            report["targets"][0]["target_id"] = "unknown"
        def duplicate_target(report):
            report["targets"].append(copy.deepcopy(report["targets"][0]))
        def unknown_claim(report):
            report["targets"][0]["candidate_claim_ids"] = ["unknown"]
        def candidate_overflow(report):
            report["targets"][0]["candidate_evidence"][0]["ranges"] = [[2, 999]]
        def reference_overflow(report):
            report["targets"][0]["reference_evidence"][0]["ranges"] = [[3, 99]]
        def backwards_range(report):
            report["targets"][0]["reference_evidence"][0]["ranges"] = [[3, 2]]
        def unjustified_inapplicable(report):
            report["targets"][0]["applicability"] = "not_applicable"
        def invented_extra(report):
            report["additional_contribution"]["status"] = "substantive"
        def missing_candidate_evidence(report):
            report["targets"][0]["candidate_evidence"] = []
        def missing_reference_evidence(report):
            report["targets"][0]["reference_evidence"] = []
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            for index, mutate in enumerate((missing_target, unknown_target, duplicate_target, unknown_claim,
                                           candidate_overflow, reference_overflow, backwards_range,
                                           unjustified_inapplicable, invented_extra,
                                           missing_candidate_evidence, missing_reference_evidence)):
                with self.subTest(mutation=mutate.__name__):
                    report = report_for(spec)
                    mutate(report.payload)
                    runner = ScriptedAgentRunner({"reproduction_checker": [report]})
                    with self.assertRaises(ContractViolation):
                        self.run_stage(spec, case, core, root, runner, name=f"bad-{index}")
                    self.assertFalse((root / f"bad-{index}/pure_reproduction.toml").exists())

    def test_no_designated_targets_needs_no_agent_and_cannot_fail_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, reference_count=0)
            runner = ScriptedAgentRunner({})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertEqual(result["decision"]["pure_reproduction"], "not_applicable")
            self.assertEqual(result["decision"]["zero_eligible"], "not_eligible")
            self.assertEqual(result["execution"]["stage"], "not_needed")
            self.assertFalse(runner.requests)

    def test_conditional_target_can_be_inapplicable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, conditional=True)
            report = report_for(spec)
            for item in report.payload["targets"]:
                item.update(applicability="not_applicable", candidate_presence="absent",
                            candidate_claim_ids=[], candidate_evidence=[],
                            basis="The explicit branch condition is false in the candidate.")
            runner = ScriptedAgentRunner({"reproduction_checker": [report]})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertEqual(result["decision"]["pure_reproduction"], "not_applicable")
            self.assertEqual(result["decision"]["zero_eligible"], "not_eligible")

    def test_omitting_optional_branch_does_not_excuse_reproduction(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, conditional=True)
            report = report_for(spec)
            report.payload["targets"][1].update(
                applicability="not_applicable", candidate_presence="absent",
                candidate_claim_ids=[], candidate_evidence=[],
                basis="The submission contains only the first branch.",
            )
            runner = ScriptedAgentRunner({"reproduction_checker": [report]})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertIn("mark the target not_applicable", runner.requests[0].prompt)
            self.assertEqual(result["decision"]["pure_reproduction"], "yes")
            self.assertEqual(result["decision"]["zero_eligible"], "eligible")

    def test_successful_reference_reports_are_reused_after_interruption(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, reference_count=2)
            class InterruptedRunner:
                def run(self, request):
                    if request.view["reference"]["id"] == "REF_2":
                        raise RuntimeError("simulated process interruption")
                    return report_for(spec, "REF_1")
            with self.assertRaisesRegex(RuntimeError, "simulated"):
                self.run_stage(spec, case, core, root, InterruptedRunner())
            runner = ScriptedAgentRunner({"reproduction_checker": [report_for(spec, "REF_2")]})
            result = self.run_stage(spec, case, core, root, runner)
            self.assertEqual(result["decision"]["pure_reproduction"], "yes")
            self.assertEqual(len(runner.requests), 1)
            self.assertEqual(runner.requests[0].view["reference"]["id"], "REF_2")
            self.assertEqual(len(result["execution"]["report_ids"]), 2)
            self.assertEqual(len(result["targets"]), 4)

    def test_distinct_references_are_checked_in_parallel(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root, reference_count=2)
            barrier = threading.Barrier(2, timeout=5)
            class ParallelRunner:
                def run(self, request):
                    barrier.wait()
                    return report_for(spec, request.view["reference"]["id"])
            result = CoreController(SCHEMAS, agent_runner=ParallelRunner()).run_reproduction(
                spec, case, core_result_path=core, evaluation_id="parallel-offline",
                run_dir=root / "parallel", config=ReproductionRunConfig(max_parallel_references=2),
            )
            self.assertEqual(result["decision"]["pure_reproduction"], "yes")
            self.assertEqual(result["execution"]["checked_reference_ids"], ["REF_1", "REF_2"])

    def test_task_spec_rejects_invalid_reference_and_target_bindings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            original = copy.deepcopy(spec.raw)
            variants = []
            duplicate_reference = copy.deepcopy(original)
            duplicate_reference["references"].append(duplicate_reference["references"][0])
            variants.append(duplicate_reference)
            duplicate_target = copy.deepcopy(original)
            duplicate_target["reproduction_targets"].append(duplicate_target["reproduction_targets"][0])
            variants.append(duplicate_target)
            unknown_reference = copy.deepcopy(original)
            unknown_reference["reproduction_targets"][0]["reference_id"] = "unknown"
            variants.append(unknown_reference)
            missing_condition = copy.deepcopy(original)
            missing_condition["reproduction_targets"][0]["applicability"] = "conditional"
            variants.append(missing_condition)
            for index, data in enumerate(variants):
                with self.subTest(variant=index):
                    TomlStore().save(spec.path, data)
                    with self.assertRaises(TaskSpecError):
                        TaskSpec.load(spec.path)
            TomlStore().save(spec.path, original)
            reference_path = spec.path.parent / spec.references[0]["path"]
            reference_path.write_text("Reference changed after spec load.\n", encoding="utf-8")
            runner = ScriptedAgentRunner({})
            with self.assertRaisesRegex(TaskSpecError, "reference hash mismatch"):
                self.run_stage(spec, case, core, root, runner)
            self.assertFalse(runner.requests)

    def test_hash_mismatch_blocks_reuse_and_agent_calls(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            class InterruptedRunner:
                def run(self, request):
                    raise RuntimeError("interrupt")
            with self.assertRaises(RuntimeError):
                self.run_stage(spec, case, core, root, InterruptedRunner())
            runner = ScriptedAgentRunner({})
            data = TomlStore().load(core)
            data["decision"]["basis"] = "Another core revision with identical statuses."
            TomlStore().save(core, data)
            with self.assertRaisesRegex(ContractViolation, "different inputs"):
                self.run_stage(spec, case, core, root, runner)
            case.candidate_path.write_text("Changed candidate\n", encoding="utf-8")
            with self.assertRaisesRegex(ContractViolation, "candidate_sha256"):
                self.run_stage(spec, case, core, root, runner, name="changed-candidate")
            self.assertFalse(runner.requests)

    def test_cli_reproduce_and_validate_use_the_same_stage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            runner = ScriptedAgentRunner({"reproduction_checker": [report_for(spec)]})
            output = io.StringIO()
            with patch("frontieropt_eval.cli.CodexAgentRunner", return_value=runner) as constructor:
                with contextlib.redirect_stdout(output):
                    self.assertEqual(main([
                        "reproduce", "--case", str(case.path), "--core-result", str(core),
                        "--run-dir", str(root / "cli"), "--evaluation-id", "cli-reproduction",
                    ]), 0)
            self.assertIn("pure_reproduction.toml", output.getvalue())
            config = constructor.call_args.args[0]
            self.assertEqual(config.web_search, "disabled")
            self.assertIn("features.plugins=false", config.extra_config)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["validate-result", str(root / "cli/pure_reproduction.toml")]), 0)

    def test_codex_provider_contract_with_fake_process(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case, core = demo_case(root)
            script = write_fake_codex(root)
            runner = CodexAgentRunner(CodexAgentRunnerConfig(
                schema_dir=SCHEMAS, artifact_dir=root / "artifacts",
                codex_binary=(sys.executable, str(script)),
            ))
            with patch.dict(os.environ, {"FAKE_CODEX_PAYLOAD": json.dumps(report_for(spec).payload)}):
                result = self.run_stage(spec, case, core, root, runner)
            self.assertEqual(result["decision"]["pure_reproduction"], "yes")
            self.assertEqual(len(list((root / "artifacts").glob("*"))), 1)
            artifact = next((root / "artifacts").glob("*"))
            prompt = (artifact / "prompt.txt").read_text()
            self.assertIn("strict_substantive_match", prompt)
            self.assertIn("Whole-candidate scan", prompt)
            provider = json.loads((artifact / "output_schema.json").read_text())
            def strict_objects(value):
                if isinstance(value, dict):
                    if value.get("type") == "object":
                        self.assertFalse(value["additionalProperties"])
                        self.assertEqual(set(value["properties"]), set(value["required"]))
                    for item in value.values():
                        strict_objects(item)
                elif isinstance(value, list):
                    for item in value:
                        strict_objects(item)
            strict_objects(provider)
            self.assertNotIn("pure_reproduction", provider["properties"])
            with self.assertRaisesRegex(AgentBackendError, "requires reproduction_check"):
                runner.run(AgentRequest("reproduction_checker", {}, "test", 5, "bad-schema"))

    def test_example_reference_index_and_registered_target_bindings(self) -> None:
        path = PROJECT / "examples/quadratic/evaluation_spec.toml"
        before = path.read_bytes()
        spec = TaskSpec.load(path, allow_draft=True)
        self.assertEqual(len(spec.reproduction_targets), 1)
        material = spec.reference_material(spec.reproduction_targets[0]["reference_id"])
        self.assertEqual(material["line_count"], 3)
        self.assertEqual(material["sha256"], spec.references[0]["sha256"])
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
