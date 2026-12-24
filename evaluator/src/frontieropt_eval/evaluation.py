"""One complete evaluation with exact-input receipt caching and stage snapshots."""
from __future__ import annotations

import hashlib
import json
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from .agent_runner import AgentResponse, ScriptedAgentRunner
from .contract_validation import ContractViolation, MATH_POLICY
from .controller import CoreController, CoreRunConfig
from .final_scoring import STAGE_FILES, finalize_evaluation, load_scoring_policy
from .reproduction import ReproductionRunConfig
from .schema_validation import SchemaRegistry
from .storage import JsonStore, TomlStore
from .strength import StrengthRunConfig
from .task_spec import EvaluationCase, TaskSpec, sha256_file

ROLES = ("annotation", "annotation_repair", "module_checker", "decisive_checker",
         "completeness_checker", "reproduction_checker", "strength_checker")
REUSED_CORE_ROLES = {"annotation", "annotation_repair", "module_checker"}


def now():
    return datetime.now(timezone.utc).isoformat()


def _source_resume_status(run_dir: Path, web_search: str, resume: bool) -> tuple[bool, bool]:
    """Return whether to recheck core and whether this is a source recovery."""
    if not resume or web_search != "live":
        return False, False
    core_dir = run_dir / "stages" / "core"
    core_path = core_dir / "correctness_completeness.toml"
    state_path = core_dir / "run_state.toml"
    store = TomlStore()
    state = store.load(state_path) if state_path.is_file() else {}
    started_live = state.get("web_search") == "live"
    if core_path.is_file():
        recheck_core = store.load(core_path).get("external_source_required") is True
    else:
        recheck_core = state.get("external_source_required") is True or (
            started_live and any((core_dir / "history").glob("correctness_completeness.*.toml"))
        )
    return recheck_core, recheck_core or started_live


def _active_binding(run_dir: Path, store: TomlStore) -> dict:
    original = store.load(run_dir / "evaluation_manifest.toml")
    path = run_dir / "resume_manifest.toml"
    return store.load(path).get("binding", original) if path.is_file() else original


def _bind_resume(run_dir: Path, old: dict, new: dict, *, resume: bool,
                 recheck_core: bool, source_recovery: bool, store: TomlStore) -> None:
    if old == new:
        return
    before, after = [
        {key: value for key, value in binding.items() if key != "implementation_files"}
        for binding in (old, new)
    ]
    before["config"], after["config"] = dict(old["config"]), dict(new["config"])
    before["config"].setdefault("web_search", "disabled")
    if source_recovery:
        before["config"].pop("web_search")
        after["config"].pop("web_search")
        if recheck_core:
            # Other checker reports are regenerated or matched by their current contract hash.
            for binding in (before, after):
                binding["role_contracts"] = {
                    role: binding["role_contracts"][role] for role in sorted(REUSED_CORE_ROLES)
                }
    if not resume or before != after:
        raise ContractViolation("evaluation inputs/configuration changed; use a new run directory")
    store.save(run_dir / "resume_manifest.toml", {
        "evaluation_id": new["evaluation_id"],
        "reason": "external_source_required" if source_recovery else "implementation_resume",
        "previous_config": old["config"],
        "previous_role_contracts": old["role_contracts"],
        "resumed_from_implementation_files": old["implementation_files"],
        "implementation_files": new["implementation_files"],
        "binding": new,
    })


def _archive_path(path: Path, archive_root: Path) -> Path:
    """Move an old snapshot aside without overwriting it."""

    archive_root.mkdir(parents=True, exist_ok=True)
    digest = sha256_file(path)[:12]
    target = archive_root / f"{path.stem}.{digest}{path.suffix}"
    if target.exists():
        index = 2
        while (archive_root / f"{path.stem}.{digest}.{index}{path.suffix}").exists():
            index += 1
        target = archive_root / f"{path.stem}.{digest}.{index}{path.suffix}"
    path.replace(target)
    return target


def _archive_dependent_stages(run_dir: Path, state: dict) -> None:
    """Invalidate stages derived from a core source rerun, preserving history."""

    history = run_dir / "history"
    for name in ("reproduction", "strength"):
        directory = run_dir / "stages" / name
        if directory.is_dir():
            # Stage directories contain checkpoints and reports, so preserve the
            # entire directory rather than only the final TOML snapshot.
            digest_source = next(directory.glob("*.toml"), None)
            suffix = sha256_file(digest_source)[:12] if digest_source else "previous"
            target = history / f"{name}.{suffix}"
            if target.exists():
                index = 2
                while (history / f"{name}.{suffix}.{index}").exists():
                    index += 1
                target = history / f"{name}.{suffix}.{index}"
            target.parent.mkdir(parents=True, exist_ok=True)
            directory.replace(target)
        state.get("stages", {}).pop(name, None)
    final = run_dir / "evaluation_result.toml"
    if final.is_file():
        _archive_path(final, history / "evaluation")
    report = run_dir / "evaluation_report.md"
    if report.is_file():
        _archive_path(report, history / "evaluation")


@dataclass(frozen=True)
class EvaluationRunConfig:
    checker_seconds: int = 0
    module_workers: int = 1
    independent_review: bool = False
    web_search: str = "disabled"

    def __post_init__(self):
        if self.checker_seconds < 0 or self.module_workers <= 0:
            raise ValueError("timeout must be nonnegative and module parallelism positive")
        if self.web_search == "enabled":
            object.__setattr__(self, "web_search", "live")
        if self.web_search not in {"disabled", "live"}:
            raise ValueError("web_search must be disabled or live")


class RecordedAgentRunner:
    """Reuse identical schema-valid receipts; controller rechecks their semantics."""

    def __init__(self, delegate, run_dir: Path, schemas: SchemaRegistry):
        self.delegate, self.run_dir, self.schemas = delegate, run_dir, schemas
        self.config = getattr(delegate, "config", None)
        self.lock = threading.Lock()

    def log(self, event, request, **fields):
        with self.lock:
            with (self.run_dir / "call_events.jsonl").open("a") as handle:
                handle.write(json.dumps({"at": now(), "event": event, "role": request.role,
                                         "stage": request.stage or request.role, **fields}) + "\n")

    def run(self, request):
        role = self.schemas.schema_dir.parent / ".codex/agents" / f"{request.role}.toml"
        key_data = {"math_policy": MATH_POLICY, "request": asdict(request), "role_sha256": sha256_file(role),
                    "schema_sha256": sha256_file(self.schemas.schema_dir / request.schema_name),
                    "model": getattr(self.config, "model", "") or "",
                    "effort": getattr(self.config, "reasoning_effort", "") or "",
                    "web_search": getattr(self.config, "web_search", "disabled") or "disabled"}
        digest = hashlib.sha256(json.dumps(key_data, sort_keys=True).encode()).hexdigest()
        receipt = self.run_dir / "call_cache" / f"{digest}.json"
        cached, started = receipt.exists(), time.monotonic()
        self.log("call_started", request, cached=cached,
                 scripted=isinstance(self.delegate, ScriptedAgentRunner))
        try:
            if cached:
                record = JsonStore().load(receipt)
                response = AgentResponse(record["report_id"], record["payload"], {**record["metadata"], "cached": True})
            else:
                response = self.delegate.run(request)
            self.schemas.validate(request.schema_name, dict(response.payload))
            if not cached:
                JsonStore().save(receipt, {"report_id": response.report_id, "payload": dict(response.payload),
                                           "metadata": dict(response.metadata)})
        except Exception as exc:
            self.log("call_failed", request, cached=cached, elapsed_seconds=time.monotonic()-started,
                     error_type=type(exc).__name__, basis=str(exc))
            raise
        self.log("call_finished", request, cached=cached, elapsed_seconds=time.monotonic()-started,
                 report_id=response.report_id)
        return response


def _finalize_saved_stages(spec: TaskSpec, case: EvaluationCase, *, run_dir: Path,
                           schemas: SchemaRegistry, binding: dict, state: dict, started: float) -> dict:
    store = TomlStore()
    stage_paths = {name: run_dir / "stages" / name / f"{artifact}.toml"
                   for name, artifact in STAGE_FILES.items()}
    evaluation_id = binding["evaluation_id"]
    for name, path in stage_paths.items():
        if not path.is_file():
            raise ContractViolation(f"missing {name} snapshot for finalization: {path}")
        entry = state["stages"].get(name, {})
        digest = sha256_file(path)
        if entry and entry["sha256"] != digest:
            raise ContractViolation(f"frozen {name} snapshot changed")
        snapshot = store.load(path)
        expected_id = evaluation_id if name == "core" else f"{evaluation_id}-{name}"
        if snapshot["evaluation_id"] != expected_id:
            raise ContractViolation(f"{name} snapshot belongs to a different evaluation")
        entry.update(path=str(path), sha256=digest)
        elapsed = snapshot["execution"].get("elapsed_seconds")
        if elapsed is not None:
            entry.setdefault("elapsed_seconds", elapsed)
        state["stages"][name] = entry
    event_path = run_dir / "call_events.jsonl"
    events = [json.loads(line) for line in event_path.read_text().splitlines()] if event_path.exists() else []
    standalone_calls = sum(
        1 for path in stage_paths.values()
        for _ in (path.parent / "agent_artifacts").glob("*/request.json")
    )
    execution = {
        "attempt_elapsed_seconds": time.monotonic() - started,
        "model_calls": standalone_calls + sum(
            e["event"] == "call_started" and not e["cached"] and not e.get("scripted", False)
            for e in events
        ),
        "cached_calls": sum(e["event"] == "call_started" and e["cached"] for e in events),
        "stage_seconds": {name: entry["elapsed_seconds"] for name, entry in state["stages"].items()
                          if "elapsed_seconds" in entry},
        "total_elapsed_seconds": (datetime.now(timezone.utc) - datetime.fromisoformat(state["started_at"])).total_seconds(),
    }
    config = binding["config"]
    core_checkpoint = stage_paths["core"].parent / "run_state.toml"
    web_search = config.get("web_search", "disabled")
    if core_checkpoint.is_file():
        web_search = store.load(core_checkpoint).get("web_search", web_search)
    result = finalize_evaluation(
        spec, case, evaluation_id=evaluation_id, stage_paths=stage_paths,
        run_dir=run_dir, schemas=schemas, execution=execution,
        provenance={"model": binding["model"], "reasoning_effort": binding["reasoning_effort"],
                    "independent_review": config["independent_review"], "draft_spec": spec.status == "draft",
                    "web_search": web_search},
    )
    state.update(status=result["decision"]["status"], current_stage="finalized", updated_at=now())
    state.pop("error_type", None)
    state.pop("basis", None)
    store.save(run_dir / "pipeline_state.toml", state)
    if web_search == "live":
        from .batch import publish_batch_recovery
        publish_batch_recovery(run_dir, schemas)
    return result


def finalize_checkpoint(spec: TaskSpec, case: EvaluationCase, *, run_dir: Path, schema_dir: Path) -> dict:
    """Finalize three saved stages without constructing a model runner."""
    started = time.monotonic()
    store, run_dir = TomlStore(), run_dir.resolve()
    binding = _active_binding(run_dir, store)
    policy_path, _ = load_scoring_policy(spec)
    for key, expected in (("task_id", spec.task_id), ("submission_id", case.submission_id),
                          ("spec_sha256", spec.sha256), ("case_sha256", sha256_file(case.path)),
                          ("candidate_sha256", sha256_file(case.candidate_path)),
                          ("scoring_policy_sha256", sha256_file(policy_path))):
        if binding[key] != expected:
            raise ContractViolation(f"evaluation manifest {key} does not match current case")
    state_path = run_dir / "pipeline_state.toml"
    state = store.load(state_path) if state_path.is_file() else {"started_at": now(), "stages": {}}
    return _finalize_saved_stages(spec, case, run_dir=run_dir, schemas=SchemaRegistry(schema_dir),
                                  binding=binding, state=state, started=started)


def _queue_late_math(name: str, snapshot: dict, state: dict, spec: TaskSpec) -> bool:
    """One bounded return per downstream stage. Repeated concerns stay pending."""
    if name not in {"reproduction", "strength"} or snapshot["decision"]["zero_eligible"] == "eligible":
        return False
    known = state.get("math_followups", [])
    if any(entry["stage"] == name for entry in known):
        return False
    seen = {entry["key"] for entry in known}
    additions = []
    for request in snapshot.get("review_requests", []):
        if not request.get("affects_eligibility", True):
            continue
        candidate = [e for e in request["evidence"] if e["material_id"] == "candidate"]
        key = hashlib.sha256(json.dumps([candidate, request["basis"]], sort_keys=True).encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        refs = {r["id"] for r in spec.references}
        used = {e["material_id"] for e in request["evidence"]} & refs
        if request.get("reference_id") in refs:
            used.add(request["reference_id"])
        additions.append({**request, "stage": name, "key": key,
                          "source_ids": sorted(used)})
    if additions:
        state["math_followups"] = known + additions
    return bool(additions)


def run_evaluation(spec: TaskSpec, case: EvaluationCase, *, evaluation_id: str,
                   run_dir: Path, schema_dir: Path, agent_runner,
                   config: EvaluationRunConfig | None = None,
                   resume: bool = False) -> dict:
    config = config or EvaluationRunConfig()
    started = time.monotonic()
    run_dir = run_dir.resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    schemas, store = SchemaRegistry(schema_dir), TomlStore()
    spec.validate(allow_draft=spec.status == "draft")
    spec.runtime_payload(case, "frontieropt-correctness-completeness/v1")
    policy_path, policy = load_scoring_policy(spec)
    native_config = getattr(agent_runner, "config", None)
    binding = {"math_policy": MATH_POLICY, "evaluation_id": evaluation_id, "task_id": spec.task_id, "submission_id": case.submission_id,
               "spec_sha256": spec.sha256, "case_sha256": sha256_file(case.path),
               "candidate_sha256": sha256_file(case.candidate_path), "scoring_policy_sha256": sha256_file(policy_path),
               "config": asdict(config), "model": getattr(native_config, "model", "") or "",
               "reasoning_effort": getattr(native_config, "reasoning_effort", "") or "",
               "role_contracts": {r: sha256_file(schemas.schema_dir.parent/".codex/agents"/f"{r}.toml") for r in ROLES},
               "implementation_files": {p.name: sha256_file(p) for p in Path(__file__).parent.glob("*.py")},
               "schemas": {p.name: sha256_file(p) for p in schemas.schema_dir.glob("*.json")},
               "references": {r["id"]: r.get("sha256", "") for r in spec.references}}
    recheck_core, source_recovery = _source_resume_status(run_dir, config.web_search, resume)
    manifest = run_dir / "evaluation_manifest.toml"
    if manifest.exists():
        _bind_resume(run_dir, _active_binding(run_dir, store), binding, resume=resume,
                     recheck_core=recheck_core, source_recovery=source_recovery, store=store)
    else:
        if any((run_dir / "stages").glob("*/reports/*")):
            raise ContractViolation("existing stage reports have no full evaluation binding")
        store.save(manifest, binding)
    state_path = run_dir / "pipeline_state.toml"
    state = store.load(state_path) if state_path.exists() else {"started_at": now(), "stages": {}}
    if state.pop("restart_for_math", False):
        _archive_dependent_stages(run_dir, state)
        history = run_dir / "history" / ("core." + state["math_followups"][-1]["key"])
        if (run_dir / "stages" / "core").exists():
            (run_dir / "stages" / "core").replace(history)
        state["stages"].pop("core", None)
        store.save(state_path, state)
        recheck_core = False
    if recheck_core:
        _archive_dependent_stages(run_dir, state)
        state["stages"].pop("core", None)
    runner = RecordedAgentRunner(agent_runner, run_dir, schemas)
    controller = CoreController(schema_dir, agent_runner=runner, config=CoreRunConfig(
        annotation_seconds=config.checker_seconds, annotation_repair_seconds=config.checker_seconds,
        math_seconds=config.checker_seconds, completeness_seconds=config.checker_seconds,
        hard_timeout_seconds=0, max_parallel_module_checkers=config.module_workers,
        web_search=config.web_search))
    stages = {}
    try:
        for name, artifact in STAGE_FILES.items():
            stage_started = time.monotonic()
            state.update(status="running", current_stage=name, updated_at=now())
            state.pop("error_type", None)
            state.pop("basis", None)
            store.save(state_path, state)
            path = run_dir / "stages" / name / f"{artifact}.toml"
            if name in state["stages"] and path.exists() and sha256_file(path) != state["stages"][name]["sha256"]:
                raise ContractViolation(f"frozen {name} snapshot changed")
            reuse_snapshot = path.is_file() and not (name == "core" and recheck_core)
            if reuse_snapshot:
                schemas.validate(f"{artifact}.schema.json", store.load(path))
            elif name == "core":
                controller.run_core(
                    spec,
                    case,
                    evaluation_id=evaluation_id,
                    run_dir=path.parent,
                    resume=resume and (path.parent / "run_state.toml").exists(),
                    followups=tuple(
                        {**r, "references": [spec.reference_material(k) for k in r["source_ids"]]}
                        for r in state.get("math_followups", [])
                    ),
                )
            elif name == "reproduction":
                controller.run_reproduction(spec, case, core_result_path=stages["core"],
                    evaluation_id=evaluation_id+"-reproduction", run_dir=path.parent,
                    config=ReproductionRunConfig(checker_seconds=config.checker_seconds,
                        max_parallel_references=1, gate_id=policy["reproduction_gate_id"]))
            else:
                controller.run_strength(spec, case, core_result_path=stages["core"],
                    reproduction_result_path=stages["reproduction"], evaluation_id=evaluation_id+"-strength",
                    run_dir=path.parent, config=StrengthRunConfig(checker_seconds=config.checker_seconds,
                                                               independent_review=config.independent_review))
            stages[name] = path
            entry = state["stages"].get(name, {}) if reuse_snapshot else {
                "elapsed_seconds": time.monotonic() - stage_started,
            }
            state["stages"][name] = {**entry, "path": str(path), "sha256": sha256_file(path)}
            store.save(state_path, state)
            if _queue_late_math(name, store.load(path), state, spec):
                # Persist the return before archiving. A resumed run completes the same move.
                state["restart_for_math"] = True
                store.save(state_path, state)
                return run_evaluation(spec, case, evaluation_id=evaluation_id, run_dir=run_dir,
                                      schema_dir=schema_dir, agent_runner=agent_runner,
                                      config=config, resume=True)
        return _finalize_saved_stages(spec, case, run_dir=run_dir, schemas=schemas,
                                      binding=binding, state=state, started=started)
    except Exception as exc:
        # A nested review may have advanced the checkpoint before it failed.
        # Do not restore the parent's obsolete archive flag or stage hashes.
        if state.get("restart_for_math"):
            state = store.load(state_path)
        state.update(status="failed", updated_at=now(), error_type=type(exc).__name__, basis=str(exc))
        store.save(state_path, state)
        raise
