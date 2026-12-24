"""Offline demonstration using fixed example inputs and scripted role reports."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from types import SimpleNamespace

from .agent_runner import AgentResponse, ScriptedAgentRunner
from .evaluation import run_evaluation
from .final_scoring import validate_final_snapshot
from .schema_validation import SchemaRegistry
from .task_spec import EvaluationCase, TaskSpec, sha256_file


def run_demo(assets: Path, run_dir: Path) -> dict:
    """Replay one fixed synthetic proof. Never score a user submission from these reports."""
    sample = assets / "examples" / "quadratic"
    fixture = json.loads((sample / "offline_reports.json").read_text(encoding="utf-8"))
    run_dir = run_dir.resolve()
    if run_dir.exists() and any(run_dir.iterdir()):
        raise ValueError("Use a new or empty directory for the offline example")
    inputs = run_dir / "inputs"
    inputs.mkdir(parents=True)
    for name in ("problem.md", "rubric.md", "reference.md", "candidate.md",
                 "evaluation_spec.toml", "scoring_policy.toml", "evaluation_case.toml"):
        shutil.copyfile(sample / name, inputs / name)
        if sha256_file(inputs / name) != fixture["sha256"][name]:
            raise ValueError(f"Offline fixture no longer matches {name}")
    case = EvaluationCase.load(inputs / "evaluation_case.toml")
    spec = TaskSpec.load(case.spec_path)
    runner = ScriptedAgentRunner({
        role: [AgentResponse(report.get("report_id", "annotation"), report,
                             {"backend": "offline-example"})]
        for role, report in fixture["reports"].items()
    })
    runner.config = SimpleNamespace(model="offline-example", reasoning_effort="none")
    schemas = assets / "schemas"
    result = run_evaluation(spec, case, evaluation_id="offline-example", run_dir=run_dir,
                            schema_dir=schemas, agent_runner=runner)
    validate_final_snapshot(result, SchemaRegistry(schemas))
    return result
