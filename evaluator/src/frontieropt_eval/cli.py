"""CLI for case preparation, stage execution and snapshot validation."""

from __future__ import annotations

import argparse
from pathlib import Path

from .agent_runner import AgentBackendError, AgentTimeout, CodexAgentRunner, CodexAgentRunnerConfig
from .controller import CoreController
from .reproduction import ReproductionRunConfig
from .strength import StrengthRunConfig
from .evaluation import EvaluationRunConfig, finalize_checkpoint, run_evaluation
from .batch import refresh_batch, run_batch
from .final_scoring import report_from_snapshot, validate_final_snapshot
from .storage import dump_toml
from .task_spec import TaskSpecError, load_evaluation_case, load_task_spec


def _asset_root() -> Path:
    """Locate the same contracts in an installed wheel or source checkout."""
    package = Path(__file__).resolve().parent
    bundle = package / "_bundle"
    return bundle if bundle.is_dir() else package.parents[1]


def _controller(schema_dir: str | None) -> CoreController:
    return CoreController(Path(schema_dir) if schema_dir else _asset_root() / "schemas")


def _demo(args: argparse.Namespace) -> int:
    from .demo import run_demo

    directory = Path(args.run_dir)
    result = run_demo(_asset_root(), directory)
    print("Offline example using scripted reports. No model calls.")
    print(f"Score {result['decision']['score']:g}/{result['max_score']:g}")
    print(directory / "evaluation_report.md")
    return 0


def _prepare(args: argparse.Namespace) -> int:
    controller = _controller(args.schema_dir)
    case = load_evaluation_case(Path(args.case))
    spec = load_task_spec(case.spec_path, allow_draft=args.allow_draft)
    _, checkpoint = controller.prepare(
        spec,
        case,
        evaluation_id=args.evaluation_id,
        run_dir=Path(args.run_dir),
    )
    print(checkpoint)
    return 0


def _validate_result(args: argparse.Namespace) -> int:
    controller = _controller(args.schema_dir)
    payload = controller.load_toml(Path(args.result))
    schema = {
        "pure_reproduction": "pure_reproduction.schema.json",
        "conclusion_strength": "conclusion_strength.schema.json",
        "evaluation_result": "evaluation_result.schema.json",
    }.get(payload.get("artifact_type"), "correctness_completeness.schema.json")
    controller.schemas.validate(schema, payload)
    if payload.get("artifact_type") == "evaluation_result":
        validate_final_snapshot(payload, controller.schemas)
    print(f"valid: {args.result}")
    return 0


def _resume(args: argparse.Namespace) -> int:
    controller = _controller(args.schema_dir)
    state = controller.resume(Path(args.checkpoint))
    print(dump_toml(state.to_dict()), end="")
    return 0


def _report(args: argparse.Namespace) -> int:
    print(report_from_snapshot(Path(args.result), _controller(args.schema_dir).schemas), end="")
    return 0


def _stage_runner(args: argparse.Namespace, controller: CoreController, run_dir: Path):
    return CodexAgentRunner(CodexAgentRunnerConfig(
        schema_dir=controller.schemas.schema_dir,
        artifact_dir=run_dir / "agent_artifacts",
        codex_binary=(args.codex_binary,),
        model=args.model,
        reasoning_effort=args.reasoning_effort,
        cwd=run_dir,
        codex_home=run_dir / "codex_home",
        ignore_user_config=True,
        ignore_rules=True,
        web_search=args.web_search,
        extra_config=(
            'approval_policy="never"',
            'features.code_mode.enabled=false',
            'features.code_mode_host=true',
            'features.skip_host_skill_discovery=true',
            'features.remote_plugin=false',
            'features.plugins=false',
            'features.apps=false',
            'features.browser_use=false',
            'features.computer_use=false',
            'features.skill_mcp_dependency_install=false',
            'features.skill_search=false',
            'features.tool_suggest=false',
            'features.sleep_tool=false',
            'features.hooks=false',
            'features.memories=false',
            'features.goals=false',
            'features.multi_agent=false',
            'features.multi_agent_v2=false',
            'check_for_update_on_startup=false',
        ),
    ))


def _reproduce(args: argparse.Namespace) -> int:
    case = load_evaluation_case(Path(args.case))
    spec = load_task_spec(case.spec_path, allow_draft=args.allow_draft)
    run_dir = Path(args.run_dir).resolve()
    controller = _controller(args.schema_dir)
    controller.agent_runner = _stage_runner(args, controller, run_dir)
    controller.run_reproduction(
        spec, case,
        core_result_path=Path(args.core_result),
        evaluation_id=args.evaluation_id,
        run_dir=run_dir,
        config=ReproductionRunConfig(
            checker_seconds=args.checker_seconds,
            max_parallel_references=args.max_parallel_references,
            gate_id=args.gate_id,
        ),
    )
    print(run_dir / "pure_reproduction.toml")
    return 0


def _strength(args: argparse.Namespace) -> int:
    case = load_evaluation_case(Path(args.case))
    spec = load_task_spec(case.spec_path, allow_draft=args.allow_draft)
    run_dir = Path(args.run_dir).resolve()
    controller = _controller(args.schema_dir)
    controller.agent_runner = _stage_runner(args, controller, run_dir)
    controller.run_strength(
        spec, case, core_result_path=Path(args.core_result),
        reproduction_result_path=Path(args.reproduction_result),
        evaluation_id=args.evaluation_id, run_dir=run_dir,
        config=StrengthRunConfig(checker_seconds=args.checker_seconds,
                                 independent_review=args.independent_review),
    )
    print(run_dir / "conclusion_strength.toml")
    return 0


def _evaluate(args: argparse.Namespace) -> int:
    case = load_evaluation_case(Path(args.case))
    spec = load_task_spec(case.spec_path, allow_draft=args.allow_draft)
    run_dir = Path(args.run_dir).resolve()
    controller = _controller(args.schema_dir)
    run_evaluation(spec, case, evaluation_id=args.evaluation_id, run_dir=run_dir,
                   schema_dir=controller.schemas.schema_dir, agent_runner=_stage_runner(args, controller, run_dir),
                   config=EvaluationRunConfig(checker_seconds=args.checker_seconds,
                       module_workers=args.module_workers, independent_review=args.independent_review,
                       web_search=args.web_search),
                   resume=args.resume)
    print(run_dir / "evaluation_result.toml")
    return 0


def _batch(args: argparse.Namespace) -> int:
    controller = _controller(args.schema_dir)
    run_batch(Path(args.manifest).resolve(), run_dir=Path(args.run_dir).resolve(),
              schema_dir=controller.schemas.schema_dir,
              runner_factory=lambda root: _stage_runner(args, controller, root),
              model=args.model, reasoning_effort=args.reasoning_effort,
              max_parallel_cases=args.max_parallel_cases, allow_draft=args.allow_draft,
              config=EvaluationRunConfig(checker_seconds=args.checker_seconds,
                                        module_workers=args.module_workers,
                                        web_search=args.web_search))
    print(Path(args.run_dir).resolve() / "batch_report.md")
    return 0


def _finalize(args: argparse.Namespace) -> int:
    case = load_evaluation_case(Path(args.case))
    spec = load_task_spec(case.spec_path, allow_draft=args.allow_draft)
    run_dir = Path(args.run_dir).resolve()
    finalize_checkpoint(spec, case, run_dir=run_dir, schema_dir=_controller(args.schema_dir).schemas.schema_dir)
    print(run_dir / "evaluation_result.toml")
    return 0


def _batch_refresh(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir).resolve()
    refresh_batch(Path(args.manifest).resolve(), run_dir=run_dir,
                  schema_dir=_controller(args.schema_dir).schemas.schema_dir)
    print(run_dir / "batch_report.md")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="frontieropt-eval",
        description="Evaluate mathematical proofs under the whole-submission policy.",
        epilog="Start with 'demo --run-dir runs/demo' for an offline example. "
               "Live evaluation sends materials to a configured Codex judge and may incur fees.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser("demo", help="Replay a fixed example offline")
    demo.add_argument("--run-dir", required=True, help="New or empty output directory")
    demo.set_defaults(handler=_demo)

    prepare = subparsers.add_parser("prepare", help="Check case inputs and create a checkpoint")
    prepare.add_argument("--case", required=True)
    prepare.add_argument("--run-dir", required=True)
    prepare.add_argument("--evaluation-id", required=True)
    prepare.add_argument("--allow-draft", action="store_true")
    prepare.add_argument("--schema-dir")
    prepare.set_defaults(handler=_prepare)

    validate = subparsers.add_parser("validate-result", help="Validate a result against its schema and bound sources")
    validate.add_argument("result")
    validate.add_argument("--schema-dir")
    validate.set_defaults(handler=_validate_result)

    resume = subparsers.add_parser("resume", help="Inspect a core checkpoint offline")
    resume.add_argument("checkpoint")
    resume.add_argument("--schema-dir")
    resume.set_defaults(handler=_resume)

    descriptions = {
        "reproduce": "Check designated references against an existing core",
        "strength": "Assess rubric items using prior stage snapshots",
        "evaluate": "Evaluate one proof with a live judge",
        "batch": "Evaluate a batch after verifying the smoke case",
    }
    for name, handler in (("reproduce", _reproduce), ("strength", _strength)):
        stage = subparsers.add_parser(
            name, help=descriptions[name], formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        )
        stage.add_argument("--case", required=True)
        stage.add_argument("--core-result", required=True)
        stage.add_argument("--run-dir", required=True)
        stage.add_argument("--evaluation-id", required=True)
        stage.add_argument("--allow-draft", action="store_true")
        stage.add_argument("--schema-dir", help="Override the schema directory and sibling .codex/agents")
        stage.add_argument("--codex-binary", default="codex")
        stage.add_argument("--model", default="gpt-6-astra", help="Codex judge model")
        stage.add_argument("--reasoning-effort", default="max", help="Judge reasoning effort")
        stage.add_argument("--checker-seconds", type=int, default=0,
                           help="Per-call timeout in seconds; 0 means no timeout.")
        stage.add_argument("--web-search", choices=("disabled", "live"), default="disabled",
                           help="Default is disabled; use live only for source-required reruns.")
        if name == "reproduce":
            stage.add_argument("--max-parallel-references", type=int, default=4)
            stage.add_argument("--gate-id", default="G3")
        else:
            stage.add_argument("--reproduction-result", required=True)
            stage.add_argument("--independent-review", action="store_true", help="Add a second strength assessment")
        stage.set_defaults(handler=handler)

    for name, handler in (("evaluate", _evaluate), ("batch", _batch)):
        stage = subparsers.add_parser(
            name, help=descriptions[name], formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        )
        stage.add_argument("--case" if name == "evaluate" else "--manifest", required=True)
        stage.add_argument("--run-dir", required=True)
        stage.add_argument("--schema-dir", help="Override the schema directory and sibling .codex/agents")
        stage.add_argument("--allow-draft", action="store_true")
        stage.add_argument("--model", default="gpt-6-astra", help="Codex judge model")
        stage.add_argument("--reasoning-effort", default="max", help="Judge reasoning effort")
        stage.add_argument("--codex-binary", default="codex")
        stage.add_argument("--checker-seconds", type=int, default=0)
        stage.add_argument("--module-workers", type=int, default=1, help="Concurrent module judges per case")
        stage.add_argument("--web-search", choices=("disabled", "live"), default="disabled",
                           help="Default is disabled; use live only for source-required reruns.")
        if name == "evaluate":
            stage.add_argument("--evaluation-id", required=True)
            stage.add_argument("--independent-review", action="store_true", help="Add a second strength assessment")
            stage.add_argument("--resume", action="store_true", help="Continue a matching run")
        else:
            stage.add_argument("--max-parallel-cases", type=int, default=4)
        stage.set_defaults(handler=handler)

    finalize = subparsers.add_parser("finalize", help="Score three saved stage snapshots without model calls")
    finalize.add_argument("--case", required=True)
    finalize.add_argument("--run-dir", required=True)
    finalize.add_argument("--schema-dir")
    finalize.add_argument("--allow-draft", action="store_true")
    finalize.set_defaults(handler=_finalize)

    report = subparsers.add_parser("report", help="Print the verified score, comparison scopes and source evidence")
    report.add_argument("--result", required=True)
    report.add_argument("--schema-dir")
    report.set_defaults(handler=_report)

    refresh = subparsers.add_parser("batch-refresh", help="Refresh reports for an ended batch from saved results")
    refresh.add_argument("--manifest", required=True)
    refresh.add_argument("--run-dir", required=True)
    refresh.add_argument("--schema-dir")
    refresh.set_defaults(handler=_batch_refresh)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except (OSError, TaskSpecError, ValueError, AgentBackendError, AgentTimeout) as exc:
        raise SystemExit(f"error: {exc}") from exc
