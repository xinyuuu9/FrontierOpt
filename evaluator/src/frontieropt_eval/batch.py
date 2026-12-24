"""Bounded case parallelism, failure isolation and continuously written reports."""
from __future__ import annotations

import csv
import fcntl
import io
import re
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from heapq import heappop, heappush
from pathlib import Path

from .agent_runner import AgentCapacityError
from .contract_validation import ContractViolation
from .evaluation import EvaluationRunConfig, now, run_evaluation
from .final_scoring import load_scoring_policy, validate_final_snapshot
from .schema_validation import SchemaRegistry
from .storage import TomlStore
from .task_spec import EvaluationCase, TaskSpec, sha256_file


CAPACITY_RETRY_DELAYS = (30, 120, 300)


def preflight_batch(manifest_path: Path, *, allow_draft: bool, model: str, reasoning_effort: str) -> dict:
    manifest = TomlStore().load(manifest_path)
    if manifest.get("schema_version") != "frontieropt-evaluation-batch/v1":
        raise ContractViolation("unsupported evaluation batch manifest")
    if manifest.get("model") != model or manifest.get("reasoning_effort") != reasoning_effort:
        raise ContractViolation("batch model/reasoning differs from its frozen manifest")
    ids = set()
    if not manifest.get("cases"):
        raise ContractViolation("batch has no cases")
    for item in manifest["cases"]:
        case_id = item["case_id"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", case_id) or case_id in ids or case_id in {".", ".."}:
            raise ContractViolation("batch case IDs must be unique safe directory names")
        ids.add(case_id)
        path = Path(item["case_path"])
        if not path.is_absolute():
            path = manifest_path.parent / path
        case = EvaluationCase.load(path)
        spec = TaskSpec.load(case.spec_path, allow_draft=allow_draft)
        spec.runtime_payload(case, "frontieropt-correctness-completeness/v1")
        load_scoring_policy(spec)
        if sha256_file(case.candidate_path) != item["candidate_sha256"]:
            raise ContractViolation(f"batch candidate hash mismatch: {case_id}")
        if spec.completion.get("any_of_groups"):
            raise ContractViolation("batch contains unsupported completion alternatives")
        if not all(i["allowed_scores"] for i in spec.strength_view()):
            raise ContractViolation(f"batch has ambiguous rubric tiers: {case_id}")
        for ref in spec.references:
            spec.reference_material(ref["id"])
        item["case_path"] = str(path.resolve())
    if manifest.get("smoke_case_id") not in ids:
        raise ContractViolation("batch must name an included smoke case")
    return manifest


@contextmanager
def _report_lock(root: Path):
    with (root / ".batch_reports.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def write_batch_reports(root: Path, state: dict) -> None:
    """Publish scheduler progress while retaining recoveries finalized by another process."""
    with _report_lock(root):
        path = root / "batch_state.toml"
        if path.is_file():
            previous = TomlStore().load(path)
            if previous["batch_manifest_sha256"] != state["batch_manifest_sha256"]:
                raise ContractViolation("batch report belongs to another manifest")
            recovered = {row["case_id"]: row for row in previous["cases"] if row.get("recovered_result_sha256")}
            for row in state["cases"]:
                published = recovered.get(row["case_id"])
                if published:
                    row.clear()
                    row.update(published)
        _write_batch_reports(root, state)


def _write_batch_reports(root: Path, state: dict) -> None:
    TomlStore().save(root / "batch_state.toml", state)
    columns = ("case_id", "question", "source_model", "status", "current_stage", "score",
               "elapsed_seconds", "basis", "result_path", "web_search", "capacity_retries",
               "retry_delay_seconds", "next_retry_at", "last_capacity_error")
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(state["cases"])
    text = "# Evaluation batch\n\n" + f"Updated: {state['updated_at']}\n\n"
    text += f"Evaluator: {state['model']} / {state['reasoning_effort']}; parallel cases: {state['max_parallel_cases']}\n\n"
    text += "Finalized rows show wall time since the first start, including gaps between runs.\n\n"
    text += "| Case | Source | Status | Stage | Score | Recorded seconds | Web search | Next retry (UTC) |\n"
    text += "|---|---|---|---|---:|---:|---|---|\n"
    for row in state["cases"]:
        text += (f"| {row['case_id']} | {row['source_model']} | {row['status']} | "
                 f"{row.get('current_stage', '')} | {row.get('score', '')} | "
                 f"{row.get('elapsed_seconds', 0):.1f} | {row.get('web_search', '')} | "
                 f"{row.get('next_retry_at', '')} |\n")
    for name, content in (("batch_summary.csv", output.getvalue()), ("batch_report.md", text)):
        temporary = root / ("." + name + ".tmp")
        temporary.write_text(content)
        temporary.replace(root / name)


def _record_result(row: dict, result: dict, path: Path) -> None:
    decision = result["decision"]
    row.update(status=decision["status"], basis=decision["basis"], current_stage="finalized",
               result_path=str(path), web_search=result["provenance"].get("web_search", "disabled"),
               elapsed_seconds=result["execution"].get("total_elapsed_seconds", row["elapsed_seconds"]))
    row.pop("score", None)
    row.pop("next_retry_at", None)
    if "score" in decision:
        row["score"] = decision["score"]


def _validated_case_result(path: Path, row: dict, item: dict, state: dict, schemas: SchemaRegistry) -> dict:
    result = TomlStore().load(path)
    validate_final_snapshot(result, schemas)
    case_path = next(source["path"] for source in result["sources"] if source["name"] == "case")
    if (result["evaluation_id"] != row["case_id"] or result["candidate_sha256"] != item["candidate_sha256"]
            or case_path != item["case_path"]
            or any(result["provenance"].get(key) != state[key] for key in ("model", "reasoning_effort"))):
        raise ContractViolation(f"final result does not belong to the batch case: {row['case_id']}")
    return result


def publish_batch_recovery(run_dir: Path, schemas: SchemaRegistry) -> None:
    """Publish just the recovered case once its bound result is durable."""
    root = run_dir.parent.parent
    state_path = root / "batch_state.toml"
    if run_dir.parent.name != "runs" or not state_path.is_file():
        return
    store = TomlStore()
    with _report_lock(root):
        state = store.load(state_path)
        manifest_path = Path(state.get("manifest_path", root / "batch_manifest.toml"))
        if sha256_file(manifest_path) != state["batch_manifest_sha256"]:
            raise ContractViolation("manifest does not belong to this batch")
        manifest = store.load(manifest_path)
        item = next((i for i in manifest["cases"] if i["case_id"] == run_dir.name), None)
        row = next((r for r in state["cases"] if r["case_id"] == run_dir.name), None)
        if not item or not row:
            raise ContractViolation("recovered case is absent from its batch")
        item["case_path"] = str((manifest_path.parent / item["case_path"]).resolve())
        path = run_dir / "evaluation_result.toml"
        result = _validated_case_result(path, row, item, state, schemas)
        if result["provenance"].get("web_search") != "live":
            raise ContractViolation("source recovery does not have a live final snapshot")
        _record_result(row, result, path)
        row["recovered_result_sha256"] = sha256_file(path)
        state["updated_at"] = now()
        _write_batch_reports(root, state)


def refresh_batch(manifest_path: Path, *, run_dir: Path, schema_dir: Path) -> dict:
    """Synchronize an ended batch with its current case snapshots."""
    with _report_lock(run_dir):
        return _refresh_batch(manifest_path, run_dir=run_dir, schema_dir=schema_dir)


def _refresh_batch(manifest_path: Path, *, run_dir: Path, schema_dir: Path) -> dict:
    store, run_dir = TomlStore(), run_dir.resolve()
    state = store.load(run_dir / "batch_state.toml")
    if state["status"] != "completed":
        raise ContractViolation("batch refresh requires a completed batch")
    if state["batch_manifest_sha256"] != sha256_file(manifest_path):
        raise ContractViolation("manifest does not belong to this batch")
    manifest = preflight_batch(manifest_path, allow_draft=True, model=state["model"],
                               reasoning_effort=state["reasoning_effort"])
    items = {item["case_id"]: item for item in manifest["cases"]}
    rows = state["cases"]
    if len(rows) != len(items) or {row["case_id"] for row in rows} != items.keys():
        raise ContractViolation("batch state does not cover its manifest cases")
    schemas = SchemaRegistry(schema_dir)
    for row in rows:
        case_id = row["case_id"]
        root = run_dir / "runs" / case_id
        path = root / "evaluation_result.toml"
        if path.is_file():
            result = _validated_case_result(path, row, items[case_id], state, schemas)
            _record_result(row, result, path)
            if "recovered_result_sha256" in row:
                row["recovered_result_sha256"] = sha256_file(path)
            continue
        if row.get("recovered_result_sha256"):
            raise ContractViolation(f"published recovery has no current result snapshot: {case_id}")
        row.pop("score", None)
        row.pop("next_retry_at", None)
        row["result_path"] = ""
        progress_path = root / "pipeline_state.toml"
        progress = store.load(progress_path) if progress_path.is_file() else row
        status = progress.get("status", "queued")
        if status in {"scored", "pending"}:
            raise ContractViolation(f"finalized batch case has no result snapshot: {case_id}")
        row.update(status=status, current_stage=progress.get("current_stage", ""),
                   basis=progress.get("basis", ""))
        core_checkpoint = root / "stages" / "core" / "run_state.toml"
        if core_checkpoint.is_file():
            row["web_search"] = store.load(core_checkpoint).get("web_search", "disabled")
    state["updated_at"] = now()
    _write_batch_reports(run_dir, state)
    return state


def run_batch(manifest_path: Path, *, run_dir: Path, schema_dir: Path, runner_factory,
              model: str = "gpt-6-astra", reasoning_effort: str = "max", max_parallel_cases: int = 4,
              allow_draft: bool = False, config: EvaluationRunConfig | None = None) -> dict:
    if max_parallel_cases <= 0:
        raise ValueError("case parallelism must be positive")
    manifest = preflight_batch(manifest_path, allow_draft=allow_draft, model=model, reasoning_effort=reasoning_effort)
    run_dir = run_dir.resolve()
    config = config or EvaluationRunConfig()
    smoke_root = run_dir / "runs" / manifest["smoke_case_id"]
    smoke_path = smoke_root / "evaluation_result.toml"
    if not smoke_path.is_file():
        raise ContractViolation("real smoke result is required before batch parallelism")
    schemas = SchemaRegistry(schema_dir)
    smoke = TomlStore().load(smoke_path)
    schemas.validate("evaluation_result.schema.json", smoke)
    validate_final_snapshot(smoke, schemas)
    smoke_state = TomlStore().load(smoke_root / "pipeline_state.toml")
    if smoke_state["status"] == "failed":
        raise ContractViolation("smoke has a technical failure")
    for source in smoke["sources"]:
        if sha256_file(Path(source["path"])) != source["sha256"]:
            raise ContractViolation("smoke source changed before batch launch")
    if smoke["provenance"].get("model") != model or smoke["provenance"].get("reasoning_effort") != reasoning_effort:
        raise ContractViolation("smoke did not use the batch evaluator configuration")
    smoke_manifest = TomlStore().load(smoke_root / "evaluation_manifest.toml")
    smoke_item = next(i for i in manifest["cases"] if i["case_id"] == manifest["smoke_case_id"])
    expected_smoke_config = vars(replace(
        config, independent_review=smoke_item.get("independent_review", config.independent_review),
    ))
    if smoke_manifest["config"] != expected_smoke_config:
        raise ContractViolation("case execution settings changed after the smoke")
    for name, digest in smoke_manifest["implementation_files"].items():
        if sha256_file(Path(__file__).parent/name) != digest:
            raise ContractViolation("evaluator implementation changed after the smoke")
    for role, digest in smoke_manifest["role_contracts"].items():
        if sha256_file(schemas.schema_dir.parent/".codex/agents"/f"{role}.toml") != digest:
            raise ContractViolation("role contract changed after the smoke")
    for name, digest in smoke_manifest["schemas"].items():
        if sha256_file(schemas.schema_dir/name) != digest:
            raise ContractViolation("schema changed after the smoke")
    binding = {"batch_manifest_sha256": sha256_file(manifest_path), "model": model,
               "reasoning_effort": reasoning_effort, "config": vars(config),
               "max_parallel_cases": max_parallel_cases}
    binding_path = run_dir / "batch_binding.toml"
    if binding_path.exists() and TomlStore().load(binding_path) != binding:
        raise ContractViolation("batch configuration changed; use a new run directory")
    TomlStore().save(binding_path, binding)
    rows = [{"case_id": i["case_id"], "question": i.get("question", ""), "source_model": i.get("source_model", ""),
             "status": "queued", "result_path": "", "basis": "", "elapsed_seconds": 0.0,
             "web_search": config.web_search} for i in manifest["cases"]]
    previous = TomlStore().load(run_dir/"batch_state.toml") if (run_dir/"batch_state.toml").exists() else {}
    state = {**binding, "manifest_path": str(manifest_path.resolve()),
             "status": "running", "started_at": previous.get("started_at", now()),
             "updated_at": now(), "capacity_retry_limit": len(CAPACITY_RETRY_DELAYS), "cases": rows}
    queue = []
    # Reuse the recorded cooldown if the scheduler itself was interrupted.
    previous_rows = {row["case_id"]: row for row in previous.get("cases", [])} if previous.get("status") == "running" else {}
    for index, row in enumerate(rows):
        old_row = previous_rows.get(row["case_id"], {})
        if old_row.get("capacity_retries"):
            for key in ("capacity_retries", "retry_delay_seconds", "next_retry_at", "last_capacity_error"):
                if key in old_row:
                    row[key] = old_row[key]
        delay = 0.0
        if "next_retry_at" in row:
            delay = (datetime.fromisoformat(row["next_retry_at"]) - datetime.now(timezone.utc)).total_seconds()
        heappush(queue, (time.monotonic() + max(0, delay), index))
    write_batch_reports(run_dir, state)

    def evaluate(item):
        started = time.monotonic()
        root = run_dir / "runs" / item["case_id"]
        try:
            root.mkdir(parents=True, exist_ok=True)
            case = EvaluationCase.load(Path(item["case_path"]))
            spec = TaskSpec.load(case.spec_path, allow_draft=allow_draft)
            case_config = replace(config, independent_review=item.get("independent_review", config.independent_review))
            result = run_evaluation(spec, case, evaluation_id=item["case_id"], run_dir=root, schema_dir=schema_dir,
                                    agent_runner=runner_factory(root), config=case_config,
                                    resume=(root / "stages" / "core" / "run_state.toml").is_file())
            return result, None, time.monotonic() - started
        except Exception as exc:
            return None, exc, time.monotonic() - started

    with ThreadPoolExecutor(max_workers=max_parallel_cases) as pool:
        futures = {}
        while queue or futures:
            while queue and len(futures) < max_parallel_cases and queue[0][0] <= time.monotonic():
                _, index = heappop(queue)
                rows[index].update(status="running", basis="")
                rows[index].pop("next_retry_at", None)
                futures[pool.submit(evaluate, manifest["cases"][index])] = index
            for index in futures.values():
                progress_path = run_dir / "runs" / rows[index]["case_id"] / "pipeline_state.toml"
                if progress_path.is_file():
                    progress = TomlStore().load(progress_path)
                    rows[index]["current_stage"] = progress.get("current_stage", "starting")
            state["updated_at"] = now()
            write_batch_reports(run_dir, state)
            poll_seconds = 5.0
            if queue and len(futures) < max_parallel_cases:
                poll_seconds = min(poll_seconds, max(0, queue[0][0] - time.monotonic()))
            if not futures:
                time.sleep(poll_seconds)
                continue
            done, _ = wait(futures, timeout=poll_seconds, return_when=FIRST_COMPLETED)
            for future in done:
                index = futures.pop(future)
                row = rows[index]
                result, error, elapsed = future.result()
                row["elapsed_seconds"] += elapsed
                if error is None:
                    _record_result(row, result, run_dir / "runs" / row["case_id"] / "evaluation_result.toml")
                    continue
                row.update(status="failed", basis=f"{type(error).__name__}: {error}")
                if isinstance(error, AgentCapacityError):
                    retries = row.get("capacity_retries", 0)
                    row["last_capacity_error"] = str(error)
                    if retries < len(CAPACITY_RETRY_DELAYS):
                        delay = CAPACITY_RETRY_DELAYS[retries]
                        retry_at = datetime.now(timezone.utc) + timedelta(seconds=delay)
                        row.update(status="queued", capacity_retries=retries + 1,
                                   retry_delay_seconds=delay, next_retry_at=retry_at.isoformat())
                        heappush(queue, (time.monotonic() + delay, index))
    state.update(status="completed", updated_at=now())
    write_batch_reports(run_dir, state)
    return state
