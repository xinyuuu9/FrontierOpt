from __future__ import annotations

import copy
import contextlib
import io
import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from frontieropt_eval.agent_runner import AgentBackendError, AgentCapacityError, AgentResponse, ScriptedAgentRunner
from frontieropt_eval.batch import run_batch, write_batch_reports
from frontieropt_eval.cli import main
from frontieropt_eval.contract_validation import ContractViolation
from frontieropt_eval.controller import CoreController
from frontieropt_eval.evaluation import EvaluationRunConfig, run_evaluation
from frontieropt_eval.final_scoring import derive_final_decision, finalize_evaluation, load_scoring_policy, validate_final_snapshot
from frontieropt_eval.schema_validation import SchemaRegistry
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.task_spec import EvaluationCase, TaskSpec, TaskSpecError, sha256_file
from test_core_controller import annotation, compact_annotation, completeness_report, local_report, pending_decisive_report
from test_reproduction import report_for
from test_strength import assessment, strength_case

PROJECT = Path(__file__).resolve().parents[1]
SCHEMAS = PROJECT / "schemas"


def evaluation_fixture(root):
    spec, case, _, _ = strength_case(root)
    TomlStore().save(spec.path.parent/"scoring_policy.toml", {
        "schema_version":"frontieropt-scoring-policy/v1", "task_id":spec.task_id,
        "rubric_sha256":sha256_file(spec.source_path("rubric")), "base_points":1,
        "max_points":3, "item_ids":[i["id"] for i in spec.strength_items],
        "reproduction_gate_id":"G3", "source_anchor":"Synthetic test rubric"})
    return spec, case


def evaluation_runner(spec, *, missing=False, score=0.5):
    reproduction = report_for(spec)
    reproduction.payload["targets"][0]["dimensions"]["conclusion"] = "different"
    runner = ScriptedAgentRunner({
        "annotation":[AgentResponse("annotation",compact_annotation())],
        "module_checker":[local_report("local")],
        "completeness_checker":[completeness_report("completion","R1","not_met" if missing else "met")],
        "reproduction_checker":[reproduction],
        "strength_checker":[AgentResponse("report-primary",assessment(spec,score=score))],
    })
    runner.config = SimpleNamespace(model="gpt-6-astra",reasoning_effort="max")
    return runner


def batch_fixture(root, case_ids):
    fixtures, rows = {}, []
    for case_id in case_ids:
        spec, case = evaluation_fixture(root / case_id)
        fixtures[case_id] = (spec, case)
        rows.append({"case_id": case_id, "question": "q01", "source_model": "fixture",
                     "case_path": str(case.path), "candidate_sha256": sha256_file(case.candidate_path)})
    manifest = root / "batch_manifest.toml"
    TomlStore().save(manifest, {
        "schema_version": "frontieropt-evaluation-batch/v1", "model": "gpt-6-astra",
        "reasoning_effort": "max", "smoke_case_id": "pilot", "cases": rows,
    })
    return fixtures, manifest


class EvaluationTests(unittest.TestCase):
    def run_case(self,spec,case,root,runner,*,evaluation_id="evaluation-test"):
        return run_evaluation(spec,case,evaluation_id=evaluation_id,run_dir=root,
                              schema_dir=SCHEMAS,agent_runner=runner)

    def test_full_chain_score_and_exact_resume_without_model_calls(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            runner=evaluation_runner(spec)
            result=self.run_case(spec,case,root/"run",runner)
            self.assertEqual(result["decision"]["score"],2)
            self.assertTrue(all(r.deadline_seconds==0 for r in runner.requests))
            self.assertEqual({r.role for r in runner.requests},{"annotation","module_checker","completeness_checker","reproduction_checker","strength_checker"})
            files={str(p):sha256_file(p) for p in (root/"run/stages").glob("*/*.toml")}
            empty=ScriptedAgentRunner({});empty.config=runner.config
            restored=self.run_case(spec,case,root/"run",empty)
            self.assertEqual(restored,result)
            self.assertFalse(empty.requests)
            self.assertEqual(files,{str(p):sha256_file(p) for p in (root/"run/stages").glob("*/*.toml")})

    def test_confirmed_missing_requirement_yields_zero_without_later_model_calls(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            runner=evaluation_runner(spec,missing=True)
            result=self.run_case(spec,case,root/"run",runner)
            self.assertEqual(result["decision"]["score"],0)
            self.assertEqual(result["gates"]["reproduction_status"],"not_run")
            self.assertFalse(any(r.role in {"reproduction_checker","strength_checker"} for r in runner.requests))

    def test_zero_dimension_scores_retain_base_point_and_pending_has_no_total(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            for value,expected in ((0,1),(None,None)):
                with self.subTest(score=value):
                    result=self.run_case(spec,case,root/f"run-{value}",evaluation_runner(spec,score=value))
                    self.assertEqual(result["decision"].get("score"),expected)
                    self.assertEqual(result["decision"]["status"],"pending" if value is None else "scored")
                    self.assertEqual("score" in result["decision"],value is not None)

    def test_interrupted_core_reuses_annotation_and_changed_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            original=evaluation_runner(spec)
            class Interrupted:
                config=original.config
                def run(self,request):
                    if request.role=="module_checker":raise RuntimeError("host interrupted")
                    return original.run(request)
            with self.assertRaisesRegex(RuntimeError,"host interrupted"):
                self.run_case(spec,case,root/"run",Interrupted())
            report_path=root/"run/stages/core/reports/annotation.json"
            original_report=json.loads(report_path.read_text())
            changed=copy.deepcopy(original_report)
            changed["claims"][0]["statement"]="Changed report"
            report_path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ContractViolation,"existing report differs"):
                self.run_case(spec,case,root/"run",evaluation_runner(spec))
            report_path.write_text(json.dumps(original_report))
            runner=evaluation_runner(spec)
            result=self.run_case(spec,case,root/"run",runner)
            self.assertEqual(result["decision"]["status"],"scored")
            self.assertFalse(any(r.role=="annotation" for r in runner.requests))
            self.assertGreater(result["execution"]["cached_calls"],0)
            case.candidate_path.write_text("Changed proof")
            empty=ScriptedAgentRunner({});empty.config=runner.config
            with self.assertRaisesRegex(ContractViolation,"inputs/configuration changed"):
                self.run_case(spec,case,root/"run",empty)
            self.assertFalse(empty.requests)

    def test_full_evaluation_live_resume_rebuilds_only_source_dependent_stages(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case = evaluation_fixture(root / "fixture")
            schemas = root / "contracts" / "schemas"
            roles = schemas.parent / ".codex" / "agents"
            shutil.copytree(SCHEMAS, schemas)
            shutil.copytree(PROJECT / ".codex" / "agents", roles)
            batch = root / "batch"
            run = batch / "runs" / "source-evaluation"
            store = TomlStore()

            first = ScriptedAgentRunner({
                "annotation": [AgentResponse("annotation-source", annotation(two_modules=True))],
                "module_checker:M1": [local_report("local-source", external_source=True)],
                "module_checker:M2": [local_report("local-premise", "M2", ["C2"])],
                "decisive_checker": [pending_decisive_report("decisive-source", "local-source")],
                "completeness_checker": [completeness_report("completion-source", "R1", "met")],
            })
            first.config = SimpleNamespace(
                model="gpt-6-astra", reasoning_effort="max", web_search="disabled"
            )
            first_result = run_evaluation(
                spec, case, evaluation_id="source-evaluation", run_dir=run,
                schema_dir=schemas, agent_runner=first,
            )
            self.assertEqual(first_result["decision"]["status"], "pending")
            self.assertTrue(first_result["external_source_required"])

            manifest = root / "recovery-batch.toml"
            store.save(manifest, {"cases": [{"case_id": run.name, "case_path": str(case.path),
                                              "candidate_sha256": sha256_file(case.candidate_path)}]})
            pending_row = {"case_id": run.name, "source_model": "fixture", "status": "pending", "elapsed_seconds": 0}
            other_row = {"case_id": "other", "source_model": "fixture", "status": "running", "elapsed_seconds": 0}
            scheduler = {"manifest_path": str(manifest), "batch_manifest_sha256": sha256_file(manifest),
                         "status": "running", "model": "gpt-6-astra", "reasoning_effort": "max",
                         "max_parallel_cases": 2, "cases": [pending_row, other_row], "updated_at": "original"}
            write_batch_reports(batch, scheduler)

            original_manifest = (run / "evaluation_manifest.toml").read_bytes()
            original_core = run / "stages/core/correctness_completeness.toml"
            original_core_hash = sha256_file(original_core)
            original_roles = store.load(run / "evaluation_manifest.toml")["role_contracts"]
            flags = dict(evaluation_id="source-evaluation", run_dir=run, schema_dir=schemas,
                         config=EvaluationRunConfig(web_search="live"), resume=True)

            class CapacityFailure:
                def __init__(self, delegate, failing_role):
                    self.delegate = delegate
                    self.config = delegate.config
                    self.config.web_search = "live"
                    self.failing_role = failing_role
                    self.calls = []

                def run(self, request):
                    self.calls.append(request)
                    if request.role == self.failing_role:
                        raise AgentCapacityError("Selected model is at capacity")
                    return self.delegate.run(request)

            interruption = CapacityFailure(evaluation_runner(spec), "module_checker")
            module_contract = roles / "module_checker.toml"
            original_contract = module_contract.read_bytes()
            module_contract.write_bytes(original_contract + b"\n# changed\n")
            with self.assertRaisesRegex(ContractViolation, "inputs/configuration changed"):
                run_evaluation(spec, case, agent_runner=interruption, **flags)
            self.assertFalse(interruption.calls)
            self.assertEqual(sha256_file(original_core), original_core_hash)
            module_contract.write_bytes(original_contract)
            for role in ("decisive_checker", "reproduction_checker"):
                contract = roles / f"{role}.toml"
                contract.write_bytes(contract.read_bytes() + b"\n# new role version\n")

            # The old snapshot may have been archived before the web mode was saved.
            with patch.object(CoreController, "save_state", side_effect=InterruptedError("checkpoint write")):
                with self.assertRaisesRegex(InterruptedError, "checkpoint write"):
                    run_evaluation(spec, case, agent_runner=interruption, **flags)
            self.assertFalse(interruption.calls)
            self.assertFalse(original_core.exists())
            state_path = run / "stages/core/run_state.toml"
            self.assertEqual(store.load(state_path)["web_search"], "disabled")

            with self.assertRaises(AgentCapacityError):
                run_evaluation(spec, case, agent_runner=interruption, **flags)
            self.assertEqual([request.role for request in interruption.calls], ["module_checker"])
            self.assertEqual(interruption.calls[0].view["assigned_module_id"], "M1")
            self.assertFalse(original_core.exists())
            audit = store.load(run / "resume_manifest.toml")
            self.assertEqual(audit["reason"], "external_source_required")
            self.assertEqual(audit["previous_role_contracts"], original_roles)
            self.assertEqual(audit["binding"]["config"]["web_search"], "live")
            self.assertEqual(audit["binding"]["role_contracts"]["reproduction_checker"],
                             sha256_file(roles / "reproduction_checker.toml"))
            self.assertEqual((run / "evaluation_manifest.toml").read_bytes(), original_manifest)

            strength_interruption = CapacityFailure(evaluation_runner(spec), "strength_checker")
            with self.assertRaises(AgentCapacityError):
                run_evaluation(spec, case, agent_runner=strength_interruption, **flags)
            self.assertEqual([request.role for request in strength_interruption.calls], [
                "module_checker", "completeness_checker", "reproduction_checker", "strength_checker",
            ])
            self.assertEqual(strength_interruption.calls[0].view["assigned_module_id"], "M1")
            core = store.load(original_core)
            self.assertEqual(core["artifact_version"], 2)
            self.assertEqual(sha256_file(Path(core["supersedes"])), original_core_hash)

            final_runner = CapacityFailure(evaluation_runner(spec), None)
            result = run_evaluation(spec, case, agent_runner=final_runner, **flags)
            self.assertEqual([request.role for request in final_runner.calls], ["strength_checker"])
            self.assertEqual(result["decision"]["status"], "scored")
            self.assertFalse(result["external_source_required"])
            self.assertTrue(list((run / "history").glob("evaluation/*")))
            current = store.load(batch / "batch_state.toml")
            self.assertEqual(current["status"], "running")
            self.assertEqual(current["cases"][0]["score"], result["decision"]["score"])
            self.assertEqual(current["cases"][1], other_row)
            write_batch_reports(batch, scheduler)
            self.assertEqual(store.load(batch / "batch_state.toml")["cases"], current["cases"])
            self.assertIn("| source-evaluation | fixture | scored |", (batch / "batch_report.md").read_text())

    def test_finalization_rejects_mixed_snapshot_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            self.run_case(spec,case,root/"run",evaluation_runner(spec))
            paths={name:root/f"run/stages/{name}/{file}.toml" for name,file in
                   (("core","correctness_completeness"),("reproduction","pure_reproduction"),("strength","conclusion_strength"))}
            stage=TomlStore().load(paths["reproduction"])
            stage["core_result_sha256"]="a"*64
            TomlStore().save(paths["reproduction"],stage)
            with self.assertRaisesRegex(ContractViolation,"different/missing core"):
                finalize_evaluation(spec,case,evaluation_id="test",stage_paths=paths,
                                    run_dir=root/"new-final",schemas=SchemaRegistry(SCHEMAS))

    def test_explicit_policy_cannot_bind_a_different_rubric(self):
        with tempfile.TemporaryDirectory() as directory:
            spec,_=evaluation_fixture(Path(directory))
            path=spec.path.parent/"scoring_policy.toml"
            policy=TomlStore().load(path);policy["rubric_sha256"]="a"*64
            TomlStore().save(path,policy)
            with self.assertRaisesRegex(TaskSpecError,"rubric hash mismatch"):
                load_scoring_policy(spec)

    def test_final_validation_recomputes_points_and_rejects_pending_scores(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            result=self.run_case(spec,case,root/"run",evaluation_runner(spec))
            forged=copy.deepcopy(result);forged["decision"]["score"]=2.25
            with self.assertRaisesRegex(ContractViolation,"decision differs"):
                validate_final_snapshot(forged,SchemaRegistry(SCHEMAS))
            malformed=copy.deepcopy(result);malformed["decision"]["status"]="pending"
            with self.assertRaises(ValueError):
                SchemaRegistry(SCHEMAS).validate("evaluation_result.schema.json",malformed)

    def test_completion_rejects_invented_absence_ids_and_omitted_mandatory_items(self):
        with tempfile.TemporaryDirectory() as directory:
            spec,_=evaluation_fixture(Path(directory))
            raw=copy.deepcopy(spec.raw);raw["completion"]["any_of_groups"]=[["NO_PROOF_REQUIRED"]]
            with self.assertRaisesRegex(TaskSpecError,"unknown requirements"):
                TaskSpec(spec.path,raw,spec.sha256).validate(allow_draft=True)
            raw=copy.deepcopy(spec.raw);raw["completion"]["all_of"]=[]
            with self.assertRaisesRegex(TaskSpecError,"omits mandatory"):
                TaskSpec(spec.path,raw,spec.sha256).validate(allow_draft=True)

    def test_confirmed_zero_dominates_unrelated_pending(self):
        policy={"base_points":1,"max_points":10,"item_ids":[]}
        core={"decision":{"zero_eligible":"eligible"}}
        self.assertEqual(derive_final_decision(core,None,None,policy)["score"],0)

    def test_base_confirmation_while_an_overhead_or_bonus_score_is_pending(self):
        policy = {"base_points": 1, "max_points": 10, "item_ids": ["C", "bonus"],
                  "confirm_base_after_eligibility": True}
        core = {"decision": {"math_status": "pass", "completion_status": "pass", "zero_eligible": "not_eligible"}}
        reproduction = {"decision": {"gate_status": "pass", "zero_eligible": "not_eligible"}}
        strength = {"decision": {"strength_status": "pending", "zero_eligible": "not_eligible"},
                    "task_validity": {"status": "pass"}, "review_requests": [],
                    "items": [{"item_id": "C", "status": "scored", "score": 1.25}, {"item_id": "bonus", "status": "pending"}]}
        def pending_base(expected, **changes):
            inputs = dict(core=core, reproduction=reproduction, strength=strength, policy=policy)
            decision = derive_final_decision(**(inputs | changes))
            self.assertEqual(decision["status"], "pending")
            self.assertNotIn("score", decision)
            self.assertEqual("Confirmed base points: 1." in decision["basis"], expected)

        pending_base(True)
        pending_base(True, strength=strength | {"task_validity": {"status": "not_applicable"}})
        pending_base(False, strength=strength | {"task_validity": {"status": "pending"}})
        pending_base(False, strength=strength | {"review_requests": [{"affects_eligibility": True}]})
        pending_base(False, core=None)
        pending_base(False, reproduction=None)
        pending_base(False, policy=policy | {"confirm_base_after_eligibility": False})
        for stage in (core, reproduction, strength):
            with patch.dict(stage["decision"], zero_eligible="eligible"):
                self.assertEqual(derive_final_decision(core, reproduction, strength, policy)["score"], 0)
        strength["decision"]["strength_status"] = "completed"
        strength["items"][1].update(status="scored", score=1.5)
        self.assertEqual(derive_final_decision(core, reproduction, strength, policy)["score"], 3.75)

    def test_cli_evaluate_uses_astra_max_without_time_limit_and_validates_final(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);spec,case=evaluation_fixture(root/"fixture")
            runner=evaluation_runner(spec)
            with patch("frontieropt_eval.cli.CodexAgentRunner",return_value=runner) as constructor:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["evaluate","--case",str(case.path),"--run-dir",str(root/"run"),
                                           "--evaluation-id","cli-evaluation"]),0)
            self.assertEqual(constructor.call_args.args[0].model,"gpt-6-astra")
            self.assertEqual(constructor.call_args.args[0].reasoning_effort,"max")
            self.assertEqual(constructor.call_args.args[0].web_search,"disabled")
            self.assertIsNone(constructor.call_args.args[0].max_output_tokens)
            self.assertTrue(all(r.deadline_seconds==0 for r in runner.requests))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["validate-result",str(root/"run/evaluation_result.toml")]),0)

    def test_cli_finalize_scores_saved_stages_without_a_runner(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, case = evaluation_fixture(root / "fixture")
            spec.raw["references"].append({"id": "CITATION_ONLY", "roles": ["strength"]})
            TomlStore().save(spec.path, spec.raw)
            spec = TaskSpec.load(spec.path)
            TomlStore().save(case.path, {**TomlStore().load(case.path), "spec_sha256": spec.sha256})
            case = EvaluationCase.load(case.path)
            run = root / "run"
            original = self.run_case(spec, case, run, evaluation_runner(spec))
            final = run / "evaluation_result.toml"
            final.unlink()
            strength = run / "stages/strength/conclusion_strength.toml"
            content = strength.read_bytes()
            strength.unlink()
            args = ["finalize", "--case", str(case.path), "--run-dir", str(run)]
            with patch("frontieropt_eval.cli.CodexAgentRunner") as constructor:
                with self.assertRaisesRegex(SystemExit, "missing strength snapshot"):
                    main(args)
                self.assertFalse(final.exists())
                strength.write_bytes(content)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(args), 0)
                digest = sha256_file(final)
                with contextlib.redirect_stdout(io.StringIO()) as rendered:
                    self.assertEqual(main(["report", "--result", str(final)]), 0)
                self.assertEqual(rendered.getvalue(), (run / "evaluation_report.md").read_text())
                self.assertIn("Same problem, guarantee and resource budget", rendered.getvalue())
                self.assertIn(f"{case.candidate_path}:1", rendered.getvalue())
                self.assertIn("REF_1 [2–3]", rendered.getvalue())
                self.assertEqual(sha256_file(final), digest)
                constructor.assert_not_called()
            restored = TomlStore().load(final)
            self.assertEqual(restored["decision"], original["decision"])
            self.assertEqual(restored["sources"], original["sources"])
            self.assertEqual(restored["execution"]["model_calls"], original["execution"]["model_calls"])
            validate_final_snapshot(restored, SchemaRegistry(SCHEMAS))

    def test_public_example_matches_the_scoring_policy_and_frozen_references(self):
        spec = TaskSpec.load(PROJECT / "examples/quadratic/evaluation_spec.toml")
        _, policy = load_scoring_policy(spec)
        self.assertFalse(spec.completion["any_of_groups"])
        self.assertEqual(policy["base_points"] + sum(
            max(item["allowed_scores"]) for item in spec.strength_view()
        ), policy["max_points"])
        self.assertEqual(policy["max_points"], 3)
        for reference in spec.references:
            material = spec.reference_material(reference["id"])
            self.assertEqual(material["sha256"], reference["sha256"])

    def test_batch_refuses_without_smoke_then_isolates_failure_and_runs_concurrently(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            fixtures, manifest = batch_fixture(root, ("pilot", "good", "bad"))
            factory_calls=[]
            def empty_factory(path):factory_calls.append(path);return ScriptedAgentRunner({})
            with self.assertRaisesRegex(ContractViolation,"smoke result is required"):
                run_batch(manifest,run_dir=root/"batch",schema_dir=SCHEMAS,runner_factory=empty_factory,allow_draft=True)
            self.assertFalse(factory_calls)
            spec,case=fixtures["pilot"]
            self.run_case(spec,case,root/"batch/runs/pilot",evaluation_runner(spec),evaluation_id="pilot")
            barrier=threading.Barrier(2);seen=[];lock=threading.Lock()
            def factory(path):
                spec,_=fixtures[path.name];delegate=evaluation_runner(spec)
                class Waiting:
                    config=delegate.config
                    def run(self,request):
                        if request.role=="annotation":
                            with lock:seen.append(path.name)
                            barrier.wait(timeout=5)
                            if path.name=="bad":raise AgentBackendError("synthetic transport failure")
                        return delegate.run(request)
                return Waiting()
            result=run_batch(manifest,run_dir=root/"batch",schema_dir=SCHEMAS,runner_factory=factory,
                             allow_draft=True,max_parallel_cases=2)
            statuses={r["case_id"]:r["status"] for r in result["cases"]}
            self.assertEqual(statuses,{"pilot":"scored","good":"scored","bad":"failed"})
            self.assertEqual(set(seen),{"good","bad"})
            self.assertTrue((root/"batch/batch_summary.csv").exists())

    def test_capacity_requeues_the_case_and_refresh_reads_the_final_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cases, manifest = batch_fixture(root, ("pilot", "recoverable", "other", "exhausted"))
            batch = root / "batch"
            spec, case = cases["pilot"]
            self.run_case(spec, case, batch / "runs/pilot", evaluation_runner(spec), evaluation_id="pilot")
            attempts, order, calls = {}, [], {}

            def factory(path):
                case_id = path.name
                attempt = attempts[case_id] = attempts.get(case_id, 0) + 1
                order.append(case_id)
                calls[case_id, attempt] = seen = []
                delegate = evaluation_runner(cases[case_id][0])

                class Runner:
                    config = delegate.config

                    def run(self, request):
                        seen.append(request.role)
                        if (case_id == "exhausted" or
                            (case_id == "recoverable" and
                             ((attempt == 1 and request.role == "annotation") or
                              (attempt == 2 and request.role == "reproduction_checker")))):
                            raise AgentCapacityError("Selected model is at capacity")
                        return delegate.run(request)

                return Runner()

            with patch("frontieropt_eval.batch.CAPACITY_RETRY_DELAYS", (0.04, 0.06)):
                result = run_batch(manifest, run_dir=batch, schema_dir=SCHEMAS,
                                   runner_factory=factory, max_parallel_cases=1)
            rows = {row["case_id"]: row for row in result["cases"]}
            self.assertLess(order.index("other"), order.index("recoverable", order.index("recoverable") + 1))
            self.assertEqual(calls["recoverable", 3], ["reproduction_checker", "strength_checker"])
            self.assertEqual(rows["recoverable"]["score"], 2)
            self.assertEqual(rows["recoverable"]["capacity_retries"], 2)
            self.assertEqual(rows["exhausted"]["capacity_retries"], result["capacity_retry_limit"])
            self.assertEqual(rows["exhausted"]["status"], "failed")
            self.assertNotIn("score", rows["exhausted"])

            rows["recoverable"]["status"] = "pending"
            rows["recoverable"].pop("score")
            TomlStore().save(batch / "batch_state.toml", result)
            with patch("frontieropt_eval.cli.CodexAgentRunner") as constructor:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["batch-refresh", "--manifest", str(manifest),
                                           "--run-dir", str(batch)]), 0)
                constructor.assert_not_called()
            refreshed = TomlStore().load(batch / "batch_state.toml")
            rows = {row["case_id"]: row for row in refreshed["cases"]}
            self.assertEqual(rows["recoverable"]["score"], 2)
            self.assertEqual(rows["recoverable"]["status"], "scored")
            self.assertEqual(rows["exhausted"]["status"], "failed")
            self.assertNotIn("score", rows["exhausted"])


if __name__=="__main__":unittest.main()
