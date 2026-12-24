from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

from frontieropt_eval.agent_runner import (
    AgentBackendError,
    AgentCapacityError,
    AgentProtocolError,
    AgentRequest,
    AgentResponse,
    AgentTimeout,
    CodexAgentRunner,
    CodexAgentRunnerConfig,
)
from frontieropt_eval.evaluation import RecordedAgentRunner
from frontieropt_eval.schema_validation import SchemaRegistry


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = PROJECT_ROOT / "schemas"


def annotation_payload() -> dict:
    location = {"material_id": "candidate", "ranges": [[1, 1]]}
    return {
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


def math_payload() -> dict:
    location = {"material_id": "candidate", "ranges": [[1, 1]]}
    return {
        "protocol_version": "frontieropt-correctness-completeness/v1",
        "report_id": "math-report-1",
        "checker_kind": "local",
        "scope": {
            "module_ids": ["M1"],
            "claim_ids": ["C1"],
            "locations": [location],
        },
        "observations": [
            {
                "id": "O1",
                "claim_id": "C1",
                "status": "supported",
                "issue_type": "other",
                "basis": "The claim follows from the stated assumptions.",
                "evidence": [location],
                "affected_requirement_ids": [],
                "dimensions": {
                    "local_inference": "supported",
                    "dependency_support": "supported",
                    "conclusion_support": "supported",
                },
            }
        ],
    }


def write_fake_codex(directory: Path) -> Path:
    script = directory / "fake_codex.py"
    script.write_text(
        textwrap.dedent(
            """
            import json
            import os
            import sys
            import time
            from pathlib import Path

            args = sys.argv[1:]
            mode = os.environ.get("FAKE_CODEX_MODE", "success")
            if mode in {"capacity_once", "capacity_always", "capacity_then_failure"}:
                marker = Path(os.environ["FAKE_CODEX_MARKER"])
                if mode == "capacity_always" or not marker.exists():
                    marker.write_text("seen", encoding="utf-8")
                    print(json.dumps({"type": "turn.failed", "error": {
                        "message": "Selected model is at capacity. Please try a different model."
                    }}), flush=True)
                    raise SystemExit(1)
                if mode == "capacity_then_failure":
                    print("backend failed", file=sys.stderr)
                    raise SystemExit(7)
            if mode == "timeout":
                print(json.dumps({"type": "turn.started"}), flush=True)
                time.sleep(2)
            if mode == "stream":
                print(json.dumps({"type": "turn.started"}), flush=True)
                time.sleep(0.8)
            if mode == "failure":
                print("backend failed", file=sys.stderr)
                raise SystemExit(7)
            output_path = Path(args[args.index("--output-last-message") + 1])
            payload = json.loads(os.environ["FAKE_CODEX_PAYLOAD"])
            output_path.write_text(json.dumps(payload), encoding="utf-8")
            print(json.dumps({"type": "turn.completed"}))
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return script


class CodexAgentRunnerTests(unittest.TestCase):
    def test_recorded_receipts_are_separated_by_web_search_mode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = annotation_payload()

            class Delegate:
                def __init__(self, web_search: str):
                    self.config = SimpleNamespace(
                        model="gpt-6-astra", reasoning_effort="max", web_search=web_search
                    )
                    self.calls = 0

                def run(self, request):
                    self.calls += 1
                    return AgentResponse(f"report-{self.calls}", payload, {})

            request = AgentRequest(
                "annotation", {}, "test", 0, "eval", "annotation", "annotation.schema.json"
            )
            disabled = Delegate("disabled")
            live = Delegate("live")
            RecordedAgentRunner(disabled, root, SchemaRegistry(SCHEMA_DIR)).run(request)
            RecordedAgentRunner(disabled, root, SchemaRegistry(SCHEMA_DIR)).run(request)
            RecordedAgentRunner(live, root, SchemaRegistry(SCHEMA_DIR)).run(request)
            self.assertEqual(disabled.calls, 1)
            self.assertEqual(live.calls, 1)
            self.assertEqual(len(list((root / "call_cache").glob("*.json"))), 2)

    def test_subprocess_events_are_saved_before_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);script=write_fake_codex(root)
            runner=CodexAgentRunner(CodexAgentRunnerConfig(schema_dir=SCHEMA_DIR,artifact_dir=root/"artifacts",
                                                         codex_binary=(sys.executable,str(script))))
            old_mode=os.environ.get("FAKE_CODEX_MODE");old_payload=os.environ.get("FAKE_CODEX_PAYLOAD")
            os.environ["FAKE_CODEX_MODE"]="stream";os.environ["FAKE_CODEX_PAYLOAD"]=json.dumps(annotation_payload())
            try:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    future=pool.submit(runner.run,AgentRequest("annotation",{},"test",5,"stream","annotation","annotation.schema.json"))
                    end=time.monotonic()+3
                    while time.monotonic()<end:
                        paths=list((root/"artifacts").glob("*/stdout.jsonl"))
                        if paths and "turn.started" in paths[0].read_text():break
                        time.sleep(0.01)
                    self.assertTrue(paths)
                    self.assertIn("turn.started",paths[0].read_text())
                    self.assertFalse(future.done())
                    future.result()
            finally:
                for key,value in (("FAKE_CODEX_MODE",old_mode),("FAKE_CODEX_PAYLOAD",old_payload)):
                    if value is None:os.environ.pop(key,None)
                    else:os.environ[key]=value

    def test_provider_schemas_are_self_contained_and_strict_for_every_role(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runner = CodexAgentRunner(CodexAgentRunnerConfig(schema_dir=SCHEMA_DIR,artifact_dir=root))
            roles={"annotation":"annotation.schema.json","annotation_repair":"annotation_repair.schema.json",
                   "module_checker":"math_check.schema.json","decisive_checker":"math_check.schema.json",
                   "completeness_checker":"completeness_check.schema.json",
                   "reproduction_checker":"reproduction_check.schema.json","strength_checker":"strength_check.schema.json"}
            for role,name in roles.items():
                with self.subTest(role=role):
                    folder=root/role;folder.mkdir()
                    path=runner._prepare_provider_schema(AgentRequest(role,{},"test",0,"test",role,name),folder)
                    schema=json.loads(path.read_text())
                    def check(value):
                        if isinstance(value,dict):
                            if "$ref" in value:
                                self.assertTrue(value["$ref"].startswith("#/$defs/"))
                                self.assertIn(value["$ref"].split("/")[2],schema["$defs"])
                            if value.get("type")=="object":
                                self.assertEqual(set(value.get("properties",{})),set(value.get("required",[])))
                            if value.get("type")=="array":self.assertIsInstance(value["items"],dict)
                            if "enum" in value:self.assertIn("type",value)
                            self.assertNotIn("const",value)
                            self.assertNotIn("oneOf",value)
                            self.assertNotIn("prefixItems",value)
                            for child in value.values():check(child)
                        elif isinstance(value,list):
                            for child in value:check(child)
                    check(schema)
                    self.assertEqual(schema["properties"]["protocol_version"]["type"],"string")
                    self.assertEqual(len(schema["properties"]["protocol_version"]["enum"]),1)

    def test_reproduction_prompt_separates_target_extensions_from_whole_candidate_scan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            runner = CodexAgentRunner(
                CodexAgentRunnerConfig(
                    schema_dir=SCHEMA_DIR,
                    artifact_dir=Path(directory),
                )
            )
            prompt = runner._build_prompt(
                AgentRequest(
                    role="reproduction_checker",
                    view={},
                    prompt="Compare the assigned targets.",
                    deadline_seconds=0,
                    run_id="reproduction-prompt",
                    stage="reproduction",
                    schema_name="reproduction_check.schema.json",
                )
            )
            self.assertIn("If candidate_presence=absent", prompt)
            self.assertIn("target-local extension dimension", prompt)
            self.assertIn("top-level additional_contribution", prompt)

    def test_process_error_keeps_structured_failure_over_later_warnings(self) -> None:
        request = AgentRequest("strength_checker", {}, "test", 0, "test")
        stdout = "\n".join(json.dumps(event) for event in (
            {"type": "turn.failed", "error": {"message": "Invalid schema: array schema items is not an object."}},
            {"type": "error", "message": "Selected model is at capacity"},
        ))
        message = CodexAgentRunner._format_process_error(request, 1, "analytics warning", stdout)
        self.assertIn("Invalid schema", message)
        self.assertNotIn("analytics warning", message)

    def test_runs_codex_and_persists_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            auth_source = root / "auth.json"
            auth_source.write_text("{}", encoding="utf-8")
            os.environ["FAKE_CODEX_PAYLOAD"] = json.dumps(annotation_payload())
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                        model="gpt-6-astra",
                        reasoning_effort="max",
                        max_output_tokens=65536,
                        codex_home=root / "codex_home",
                        auth_source=auth_source,
                        cwd=root,
                        ignore_user_config=True,
                        ignore_rules=True,
                    )
                )
                response = runner.run(
                    AgentRequest(
                        role="annotation",
                        view={"input": {"task_id": "task-test"}},
                        prompt="Return the annotation.",
                        deadline_seconds=5,
                        run_id="eval-1",
                        stage="annotation",
                        schema_name="annotation.schema.json",
                    )
                )
            finally:
                os.environ.pop("FAKE_CODEX_PAYLOAD", None)

            self.assertEqual(response.payload["target_claim_id"], "C1")
            self.assertEqual(response.metadata["backend"], "codex_exec")
            artifact_dir = Path(response.metadata["artifact_dir"])
            self.assertTrue((artifact_dir / "prompt.txt").is_file())
            self.assertTrue((artifact_dir / "command.json").is_file())
            self.assertTrue((artifact_dir / "metadata.json").is_file())
            prompt = (artifact_dir / "prompt.txt").read_text(encoding="utf-8")
            self.assertIn("fully contained in that claim's module range", prompt)
            self.assertIn("Only target_claim_id may use role=target", prompt)
            self.assertIn("do not create one module per line", prompt)
            self.assertIn("compact set of coherent proof blocks", prompt)
            provider_schema = json.loads(
                (artifact_dir / "output_schema.json").read_text(encoding="utf-8")
            )
            self.assertNotIn("uniqueItems", json.dumps(provider_schema))
            self.assertNotIn("maxItems", provider_schema["properties"]["modules"])
            self.assertNotIn("dependencies", provider_schema["properties"])
            self.assertNotIn("locations", provider_schema["$defs"]["module"]["properties"])
            self.assertIn("range", provider_schema["$defs"]["module"]["required"])
            self.assertIn("evidence_ranges", provider_schema["$defs"]["claim"]["required"])
            self.assertTrue((root / "codex_home" / "auth.json").is_symlink())
            command = json.loads((artifact_dir / "command.json").read_text())
            self.assertIn("--output-schema", command)
            self.assertIn("--json", command)
            self.assertIn("--ignore-user-config", command)
            self.assertIn("--ignore-rules", command)
            self.assertIn("model_max_output_tokens=65536", command)

    def test_nonzero_exit_is_backend_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            os.environ["FAKE_CODEX_MODE"] = "failure"
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                    )
                )
                with self.assertRaisesRegex(AgentBackendError, "exited with code 7"):
                    runner.run(
                        AgentRequest(
                            role="annotation",
                            view={},
                            prompt="Return JSON.",
                            deadline_seconds=5,
                            run_id="eval-1",
                        )
                    )
            finally:
                os.environ.pop("FAKE_CODEX_MODE", None)

    def test_capacity_error_is_retried(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            marker = root / "capacity.once"
            os.environ["FAKE_CODEX_MODE"] = "capacity_once"
            os.environ["FAKE_CODEX_MARKER"] = str(marker)
            os.environ["FAKE_CODEX_PAYLOAD"] = json.dumps(annotation_payload())
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                        max_transport_retries=1,
                        transport_retry_backoff_seconds=0,
                    )
                )
                response = runner.run(
                    AgentRequest(
                        role="annotation",
                        view={},
                        prompt="Return the annotation.",
                        deadline_seconds=5,
                        run_id="capacity-retry",
                        stage="annotation",
                        schema_name="annotation.schema.json",
                    )
                )
            finally:
                for key in ("FAKE_CODEX_MODE", "FAKE_CODEX_MARKER", "FAKE_CODEX_PAYLOAD"):
                    os.environ.pop(key, None)
            self.assertEqual(response.payload["target_claim_id"], "C1")
            self.assertEqual(response.metadata["transport_attempts"], 2)

    def test_exhausted_capacity_uses_the_last_attempt_error(self) -> None:
        for mode, error, message in (
            ("capacity_always", AgentCapacityError, "Selected model is at capacity"),
            ("capacity_then_failure", AgentBackendError, "backend failed"),
        ):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                script = write_fake_codex(root)
                runner = CodexAgentRunner(CodexAgentRunnerConfig(
                    schema_dir=SCHEMA_DIR, artifact_dir=root / "artifacts",
                    codex_binary=(sys.executable, str(script)), transport_retry_backoff_seconds=0,
                ))
                with patch.dict(os.environ, {
                    "FAKE_CODEX_MODE": mode, "FAKE_CODEX_MARKER": str(root / "capacity.marker"),
                }):
                    with self.assertRaisesRegex(error, message) as caught:
                        runner.run(AgentRequest("annotation", {}, "Return JSON.", 5, mode))
                self.assertIs(type(caught.exception), error)
                artifact = next((root / "artifacts").iterdir())
                attempts = json.loads((artifact / "metadata.json").read_text())["transport_attempts"]
                self.assertEqual(attempts, 3 if mode == "capacity_always" else 2)
                self.assertIn("Selected model is at capacity", (artifact / "stdout.jsonl").read_text())

    def test_math_provider_schema_and_payload_report_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            os.environ["FAKE_CODEX_PAYLOAD"] = json.dumps(math_payload())
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                    )
                )
                response = runner.run(
                    AgentRequest(
                        role="module_checker",
                        view={},
                        prompt="Return a local math report.",
                        deadline_seconds=5,
                        run_id="eval-1",
                        stage="math",
                        schema_name="math_check.schema.json",
                    )
                )
            finally:
                os.environ.pop("FAKE_CODEX_PAYLOAD", None)

            self.assertEqual(response.report_id, "math-report-1")
            provider_schema = json.loads(
                (Path(response.metadata["artifact_dir"]) / "output_schema.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertNotIn("allOf", provider_schema)
            self.assertNotIn("independent_of_report_ids", provider_schema["properties"])
            self.assertNotIn("decisive_assessment", provider_schema["properties"])
            self.assertEqual(
                set(provider_schema["required"]), set(provider_schema["properties"])
            )

    def test_timeout_maps_to_agent_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            os.environ["FAKE_CODEX_MODE"] = "timeout"
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                    )
                )
                with self.assertRaises(AgentTimeout):
                    runner.run(
                        AgentRequest(
                            role="annotation",
                            view={},
                            prompt="Return JSON.",
                            deadline_seconds=1,
                            run_id="eval-1",
                        )
                    )
            finally:
                os.environ.pop("FAKE_CODEX_MODE", None)

    def test_invalid_final_message_is_protocol_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = write_fake_codex(root)
            os.environ["FAKE_CODEX_PAYLOAD"] = json.dumps(["not", "an", "object"])
            try:
                runner = CodexAgentRunner(
                    CodexAgentRunnerConfig(
                        schema_dir=SCHEMA_DIR,
                        artifact_dir=root / "artifacts",
                        codex_binary=(sys.executable, str(script)),
                    )
                )
                with self.assertRaises(AgentProtocolError):
                    runner.run(
                        AgentRequest(
                            role="annotation",
                            view={},
                            prompt="Return JSON.",
                            deadline_seconds=5,
                            run_id="eval-1",
                        )
                    )
            finally:
                os.environ.pop("FAKE_CODEX_PAYLOAD", None)


if __name__ == "__main__":
    unittest.main()
