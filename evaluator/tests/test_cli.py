from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from frontieropt_eval.cli import main

from test_core_controller import input_payload, task_spec_case


class CliTests(unittest.TestCase):
    def test_prepare_and_resume_use_toml_case_and_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, case = task_spec_case(input_payload(), root)
            run_dir = root / "run"
            prepare_output = io.StringIO()
            with contextlib.redirect_stdout(prepare_output):
                self.assertEqual(
                    main(
                        [
                            "prepare",
                            "--case",
                            str(case.path),
                            "--run-dir",
                            str(run_dir),
                            "--evaluation-id",
                            "cli-test",
                        ]
                    ),
                    0,
                )
            checkpoint = run_dir / "run_state.toml"
            self.assertTrue(checkpoint.is_file())
            self.assertIn("run_state.toml", prepare_output.getvalue())

            resume_output = io.StringIO()
            with contextlib.redirect_stdout(resume_output):
                self.assertEqual(main(["resume", str(checkpoint)]), 0)
            self.assertIn('evaluation_id = "cli-test"', resume_output.getvalue())


if __name__ == "__main__":
    unittest.main()
