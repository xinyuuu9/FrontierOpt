from __future__ import annotations

import json
import tempfile
import tomllib
import unittest
from pathlib import Path

from frontieropt_eval.spec_compiler import (
    SpecCompilationError,
    compile_spec,
    validate_spec_file,
)


class SpecCompilerTests(unittest.TestCase):
    def test_compiles_author_draft_with_nested_levels_and_target_ids(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "problem.md").write_text("# Problem\n", encoding="utf-8")
            (root / "rubric.md").write_text("# Rubric\n", encoding="utf-8")
            (root / "reference.tex").write_text("% frozen reference\n", encoding="utf-8")
            manifest_path = root / "sources.toml"
            manifest_path.write_text(
                """
task_id = "demo"
problem_path = "problem.md"
rubric_path = "rubric.md"
status = "draft"

[[references]]
id = "REF_1"
path = "reference.tex"
roles = ["reproduction"]
public_at_freeze = true
public_sources = ["Synthetic public test fixture"]
""".lstrip(),
                encoding="utf-8",
            )
            draft_path = root / "draft.json"
            draft_path.write_text(
                json.dumps(
                    {
                        "spec_id": "demo-draft",
                        "task_id": "demo",
                        "requirements": [
                            {
                                "id": "REQ_1",
                                "level": "mandatory",
                                "applicability": "all",
                                "statement": "State the model.",
                            },
                            {
                                "id": "REQ_2",
                                "level": "mandatory",
                                "applicability": "conditional",
                                "applicability_condition": "When an optimality claim is made.",
                                "statement": "Align the comparison scope.",
                            },
                        ],
                        "references": [{"id": "REF_1"}],
                        "reproduction_targets": [
                            {
                                "reference_id": "REF_1",
                                "target": "The reference theorem.",
                                "location": "Theorem 1",
                            }
                        ],
                        "strength_items": [{"id": "A1", "criterion": "Scope"}],
                        "strength_levels": {
                            "scores": [0, 0.5, 1],
                            "rules": {
                                "0": "Worse",
                                "0.5": "Equivalent",
                                "1": "Improved",
                            },
                        },
                        "pending": ["Human review of source anchors."],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            spec_path = compile_spec(manifest_path, draft_path, root)
            validate_spec_file(spec_path)
            spec = tomllib.loads(spec_path.read_text(encoding="utf-8"))

            self.assertEqual(spec["status"], "draft")
            self.assertEqual(spec["sources"]["problem"]["path"], "problem.md")
            self.assertEqual(spec["references"][0]["roles"], ["reproduction"])
            self.assertEqual(spec["reproduction_targets"][0]["id"], "REPRO_1")
            self.assertIs(spec["references"][0]["public_at_freeze"], True)
            bad = json.loads(draft_path.read_text())
            bad["references"][0].update(public_at_freeze=True, public_sources=["forged"],
                                        roles=["reproduction"])
            original = manifest_path.read_text()
            for change in [
                original.replace('roles = ["reproduction"]', ''),
                original.replace('roles = ["reproduction"]', 'roles = ["strength"]'),
                original.replace('path = "reference.tex"', 'path = 1'),
                original + 'source_kind = "private"\n',
                original + 'sha256 = "wrong"\n',
                original + '[[references]]\nid = "REF_1"\n',
            ]:
                with self.subTest(change=change):
                    manifest_path.write_text(change)
                    draft_path.write_text(json.dumps(bad))
                    with self.assertRaises(SpecCompilationError):
                        compile_spec(manifest_path, draft_path, root)
            manifest_path.write_text(original)
            draft_path.write_text(json.dumps(bad))
            manifest_path.write_text(manifest_path.read_text().replace(
                "public_at_freeze = true", "public_at_freeze = false"))
            with self.assertRaisesRegex(SpecCompilationError, "Unverified"):
                compile_spec(manifest_path, draft_path, root)
            self.assertEqual(spec["strength_levels"]["rules"]["0.5"], "Equivalent")
            self.assertEqual(spec["pending"][0]["id"], "PENDING_1")

    def test_rejects_conditional_requirement_without_condition(self) -> None:
        with self.assertRaises(SpecCompilationError):
            from frontieropt_eval.spec_compiler import _validate_draft

            _validate_draft(
                {
                    "task_id": "demo",
                    "requirements": [
                        {
                            "id": "REQ_1",
                            "level": "mandatory",
                            "applicability": "conditional",
                            "statement": "Needs a condition.",
                        }
                    ],
                }
            )


if __name__ == "__main__":
    unittest.main()
