from __future__ import annotations

import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.final_scoring import load_scoring_policy
from frontieropt_eval.storage import TomlStore
from frontieropt_eval.task_spec import TaskSpecError, load_evaluation_case, load_task_spec


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = PROJECT_ROOT / "examples" / "quadratic"


class TaskSpecTests(unittest.TestCase):
    def test_item_tiers_use_explicit_scores_and_reject_invalid_levels(self) -> None:
        spec = load_task_spec(EXAMPLE / "evaluation_spec.toml")
        self.assertEqual([i["allowed_scores"] for i in spec.strength_view()], [[0, 1], [0, 1]])
        spec.raw["strength_items"][0]["scores"] = [0, 0.5, 1, 0.5]
        self.assertEqual(spec.strength_view()[0]["allowed_scores"], [0, 0.5, 1])
        spec.raw["strength_items"][1]["scores"] = [-1, 1]
        with self.assertRaises(TaskSpecError):
            load_scoring_policy(spec)

    def test_optional_work_does_not_expand_the_mandatory_scope(self) -> None:
        spec = load_task_spec(EXAMPLE / "evaluation_spec.toml")
        self.assertEqual([r["id"] for r in spec.core_requirements()], ["R1"])
        self.assertEqual([r["id"] for r in spec.requirements if r["level"] == "optional"], ["R2"])
        spec.raw["requirements"].append({
            "id": "R3", "level": "mandatory", "applicability": "conditional",
            "applicability_condition": "If the proof uses a derivative",
            "statement": "Verify differentiability.",
        })
        items = {r["id"]: r for r in spec.core_requirements()}
        self.assertEqual(set(items), {"R1", "R3"})
        self.assertEqual(items["R3"]["applicability"], "conditional")

    def test_example_sources_and_completion_binding(self) -> None:
        case = load_evaluation_case(EXAMPLE / "evaluation_case.toml")
        spec = load_task_spec(case.spec_path)
        self.assertEqual(case.spec_sha256, spec.sha256)
        self.assertEqual(spec.status, "reviewed")
        self.assertEqual(spec.task_id, case.task_id)
        self.assertEqual(spec.completion, {"all_of": ["R1"], "any_of_groups": []})
        self.assertEqual(spec.references[0]["roles"], ["reproduction", "strength"])

    def test_draft_spec_requires_explicit_allowance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "example"
            shutil.copytree(EXAMPLE, copy)
            path = copy / "evaluation_spec.toml"
            data = TomlStore().load(path)
            TomlStore().save(path, {**data, "status": "draft"})
            with self.assertRaises(TaskSpecError):
                load_task_spec(path)
            self.assertEqual(load_task_spec(path, allow_draft=True).status, "draft")

    def test_task_spec_and_case_bind_by_hash(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "problem.md").write_text("Problem\n", encoding="utf-8")
            (root / "rubric.md").write_text("Rubric\n", encoding="utf-8")
            problem_hash = hashlib.sha256((root / "problem.md").read_bytes()).hexdigest()
            rubric_hash = hashlib.sha256((root / "rubric.md").read_bytes()).hexdigest()
            spec_path = root / "evaluation_spec.toml"
            spec_path.write_text(
                f'''schema_version = "frontieropt-evaluation-spec/v1"
spec_id = "demo-spec"
task_id = "demo"
status = "reviewed"

[sources.problem]
path = "problem.md"
sha256 = "{problem_hash}"

[sources.rubric]
path = "rubric.md"
sha256 = "{rubric_hash}"

[completion]
all_of = ["REQ_1"]
any_of_groups = []

[[requirements]]
id = "REQ_1"
level = "mandatory"
applicability = "all"
statement = "State the result."
''',
                encoding="utf-8",
            )
            spec = load_task_spec(spec_path)
            candidate_path = root / "candidate.md"
            candidate_path.write_text("Candidate\n", encoding="utf-8")
            case_path = root / "evaluation_case.toml"
            case_path.write_text(
                f'''task_id = "demo"
submission_id = "submission-1"
spec_path = "evaluation_spec.toml"
candidate_path = "candidate.md"
spec_sha256 = "{spec.sha256}"
''',
                encoding="utf-8",
            )
            case = load_evaluation_case(case_path)
            runtime = spec.runtime_payload(case, "frontieropt-correctness-completeness/v1")
            self.assertEqual(runtime["requirements"][0]["id"], "REQ_1")
            self.assertEqual(runtime["candidate"]["text"], "Candidate\n")

    def test_toml_store_roundtrips_nested_evaluation_payload(self) -> None:
        payload = {
            "task_id": "demo",
            "decision": {"math_status": "pass", "zero_eligible": "not_eligible"},
            "requirements": [
                {"requirement_id": "REQ_1", "status": "met", "evidence": []}
            ],
            "supersedes": None,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = TomlStore().save(Path(directory) / "result.toml", payload)
            loaded = TomlStore().load(path)
        self.assertEqual(loaded["task_id"], "demo")
        self.assertEqual(loaded["decision"]["math_status"], "pass")
        self.assertEqual(loaded["requirements"][0]["requirement_id"], "REQ_1")
        self.assertEqual(loaded["supersedes"], "")


if __name__ == "__main__":
    unittest.main()
