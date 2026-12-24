"""Numerical aggregation of bound stage snapshots; no model judgement."""
from __future__ import annotations

import hashlib
import math
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .contract_validation import (
    ContractViolation,
    validate_external_source_marker, validate_whole_submission, is_math_zero,
    validate_human_strength_review, validate_reproduction_result,
)
from .schema_validation import SchemaRegistry
from .storage import TomlStore
from .task_spec import EvaluationCase, TaskSpec, TaskSpecError, sha256_file

PROTOCOL = "frontieropt-evaluation-result/v1"
STAGE_FILES = {"core": "correctness_completeness", "reproduction": "pure_reproduction",
               "strength": "conclusion_strength"}


def load_scoring_policy(spec: TaskSpec, path: Path | None = None) -> tuple[Path, dict[str, Any]]:
    path = (path or spec.path.parent / "scoring_policy.toml").resolve()
    policy = TomlStore().load(path)
    if policy.get("schema_version") != "frontieropt-scoring-policy/v1" or policy.get("task_id") != spec.task_id:
        raise TaskSpecError("scoring policy does not belong to this task/protocol")
    if policy.get("rubric_sha256") != sha256_file(spec.source_path("rubric")):
        raise TaskSpecError("scoring policy rubric hash mismatch")
    ids = policy.get("item_ids", [])
    if not isinstance(ids, list) or len(ids) != len(set(ids)) or set(ids) != {i["id"] for i in spec.strength_items}:
        raise TaskSpecError("scoring policy must include exactly the actual rubric items")
    for key in ("base_points", "max_points"):
        value = policy.get(key)
        if type(value) not in {int, float} or not math.isfinite(value) or value < 0:
            raise TaskSpecError(f"invalid scoring policy {key}")
    if policy["base_points"] > policy["max_points"] or not policy.get("source_anchor"):
        raise TaskSpecError("invalid scoring policy range/provenance")
    if type(policy.get("confirm_base_after_eligibility", False)) is not bool:
        raise TaskSpecError("confirm_base_after_eligibility must be a boolean")
    tiers = [i["allowed_scores"] for i in spec.strength_view()]
    if not all(tiers) or policy["base_points"] + math.fsum(max(t) for t in tiers) != policy["max_points"]:
        raise TaskSpecError("scoring policy maximum does not match the actual additive rubric tiers")
    if policy.get("reproduction_gate_id") not in {g["id"] for g in spec.gates}:
        raise TaskSpecError("scoring policy reproduction gate is not a declared source gate")
    return path, policy


def derive_final_decision(core: dict | None, reproduction: dict | None,
                          strength: dict | None, policy: dict) -> dict:
    """Confirmed zero takes precedence; uncertainty never fabricates points."""
    for name, stage in (("core", core), ("reproduction", reproduction), ("strength", strength)):
        if stage and stage["decision"]["zero_eligible"] == "eligible":
            return {"status": "scored", "score": 0, "basis": f"confirmed zero condition in {name}"}
    reasons = []
    if reproduction and reproduction.get("review_requests"):
        reasons.append("unresolved mathematical concern from reproduction")
    if strength and any(r["affects_eligibility"] for r in strength.get("review_requests", [])):
        reasons.append("unresolved mathematical concern from strength")
    if not core or not (core["decision"]["math_status"] == core["decision"]["completion_status"] == "pass"
                        and core["decision"]["zero_eligible"] == "not_eligible"):
        reasons.append("core correctness/completeness is unresolved")
    if not reproduction or reproduction["decision"]["gate_status"] != "pass":
        reasons.append("pure-reproduction eligibility is unresolved")
    base_basis = ""
    if policy.get("confirm_base_after_eligibility") and not reasons and strength:
        scope = strength["task_validity"]["status"]
        eligibility_review = any(request["affects_eligibility"] for request in strength["review_requests"])
        if scope in {"pass", "not_applicable"} and not eligibility_review:
            base_basis = f"Confirmed base points: {policy['base_points']:g}. "
        else:
            reasons.append("task eligibility is unresolved")
    if not strength or strength["decision"]["strength_status"] != "completed":
        reasons.append("strength assessment is unresolved")
    if reasons:
        return {"status": "pending", "basis": base_basis + "; ".join(reasons)}
    items = {i["item_id"]: i for i in strength["items"]}
    if set(items) != set(policy["item_ids"]) or any(i["status"] != "scored" or "score" not in i for i in items.values()):
        return {"status": "pending", "basis": base_basis + "not every actual rubric item has a supported score"}
    score = policy["base_points"] + math.fsum(items[item_id]["score"] for item_id in policy["item_ids"])
    if not 0 <= score <= policy["max_points"]:
        raise ContractViolation("sum of rubric points exceeds the explicit score range")
    return {"status": "scored", "score": score, "basis": "all eligibility checks passed; base plus actual rubric item points"}


def finalize_evaluation(spec: TaskSpec, case: EvaluationCase, *, evaluation_id: str,
                        stage_paths: dict[str, Path], run_dir: Path, schemas: SchemaRegistry,
                        provenance: dict[str, Any] | None = None,
                        execution: dict[str, Any] | None = None,
                        write_result: bool = True) -> dict:
    spec.validate(allow_draft=spec.status == "draft")
    if sha256_file(spec.path) != spec.sha256:
        raise ContractViolation("task spec changed after loading")
    spec.runtime_payload(case, "frontieropt-correctness-completeness/v1")
    store = TomlStore()
    policy_path, policy = load_scoring_policy(spec)
    sources = [{"name": name, "path": str(path.resolve()), "sha256": sha256_file(path)}
               for name, path in (("case", case.path), ("spec", spec.path), ("scoring_policy", policy_path))]
    stages = {}
    for name, path in stage_paths.items():
        if name not in STAGE_FILES:
            raise ContractViolation(f"unknown evaluation stage: {name}")
        stage = store.load(path)
        schemas.validate(f"{STAGE_FILES[name]}.schema.json", stage)
        if name == "core":
            validate_external_source_marker(stage)
            # Historical totals remain readable, but new output requires strict evidence.
            if write_result or "math_policy" in stage:
                validate_whole_submission(stage)
        for key, expected in (("task_id", spec.task_id), ("submission_id", case.submission_id),
                              ("spec_id", spec.spec_id), ("spec_sha256", spec.sha256),
                              ("candidate_sha256", sha256_file(case.candidate_path))):
            if stage.get(key) != expected:
                raise ContractViolation(f"{name} snapshot {key} does not match current case")
        for reference in stage.get("references", []):
            material = spec.reference_material(reference["reference_id"])
            if material["sha256"] != reference["sha256"]:
                raise ContractViolation("stage reference hash mismatch")
        stages[name] = stage
        sources.append({"name": name, "path": str(path.resolve()), "sha256": sha256_file(path)})
    hashes = {s["name"]: s["sha256"] for s in sources}
    for name in ("reproduction", "strength"):
        if name in stages and stages[name]["core_result_sha256"] != hashes.get("core"):
            raise ContractViolation(f"{name} refers to a different/missing core")
    if "strength" in stages and stages["strength"]["reproduction_result_sha256"] != hashes.get("reproduction"):
        raise ContractViolation("strength refers to a different/missing reproduction")
    core, reproduction, strength = (stages.get(n) for n in ("core", "reproduction", "strength"))
    if reproduction:
        spec.validate_reproduction_scope()
        validate_reproduction_result(reproduction, spec.reproduction_targets)
        if reproduction["decision"]["gate_id"] != policy["reproduction_gate_id"]:
            raise ContractViolation("wrong reproduction gate for this policy")
        passed = all(core["decision"][k] == "pass" for k in ("math_status", "completion_status"))
        if passed != (reproduction["execution"]["stage"] != "not_run"):
            raise ContractViolation("reproduction execution does not reflect core eligibility")
    if strength:
        validate_human_strength_review(strength, spec.strength_view(), schemas)
    allowed = {i["id"]: i["allowed_scores"] for i in spec.strength_view()}
    for item in strength["items"] if strength else []:
        if item["status"] == "scored" and item.get("score") not in allowed.get(item["item_id"], []):
            raise ContractViolation("strength snapshot has an illegal rubric score")
    decision = derive_final_decision(core, reproduction, strength, policy)
    gates = {
        "math_status": core["decision"]["math_status"] if core else "not_run",
        "completion_status": core["decision"]["completion_status"] if core else "not_run",
        "reproduction_status": reproduction["decision"]["gate_status"] if reproduction else "not_run",
        "task_validity": strength["task_validity"]["status"] if strength else "not_run",
    }
    result = {"protocol_version": PROTOCOL, "artifact_type": "evaluation_result",
              "evaluation_id": evaluation_id, "task_id": spec.task_id,
              "submission_id": case.submission_id, "spec_id": spec.spec_id,
              "spec_sha256": spec.sha256, "candidate_sha256": sha256_file(case.candidate_path),
              "scoring_policy_sha256": sha256_file(policy_path), "max_score": policy["max_points"],
              "external_source_required": any(
                  stage.get("external_source_required", False) for stage in stages.values()
              ),
              "decision": decision, "gates": gates,
              "items": [{k: i[k] for k in ("item_id", "status", "score", "basis") if k in i}
                        for i in strength["items"]] if strength else [],
              "sources": sources, "provenance": provenance or {}, "execution": execution or {},
              "generated_at": datetime.now(timezone.utc).isoformat()}
    if core and "math_policy" in core:
        result["math_policy"] = core["math_policy"]
    schemas.validate("evaluation_result.schema.json", result)
    if not write_result:
        return result
    output = run_dir / "evaluation_result.toml"
    if output.exists():
        previous = store.load(output)
        schemas.validate("evaluation_result.schema.json", previous)
        for key in ("math_policy", "task_id", "submission_id", "spec_sha256", "candidate_sha256", "scoring_policy_sha256", "external_source_required", "decision", "gates", "items", "sources"):
            if previous.get(key, False) != result.get(key, False):
                raise ContractViolation(f"final snapshot cannot be reused: {key} changed")
        result = previous
    else:
        store.save(output, result)
    with tempfile.TemporaryDirectory(dir=run_dir, prefix=".report-") as temporary:
        report = Path(temporary) / "evaluation_report.md"
        report.write_text(render_report(result, spec, case, strength), encoding="utf-8")
        report.replace(run_dir / report.name)
    return result


def render_report(result: dict, spec: TaskSpec, case: EvaluationCase, strength: dict | None) -> str:
    """Present the frozen rationale, scope and line evidence beside each awarded score."""
    decision = result["decision"]
    score = f"{decision['score']:g}/{result['max_score']:g}" if "score" in decision else decision["status"]
    lines = [f"# {result['evaluation_id']}", "", f"**{score}**", "", decision["basis"]]
    if result.get("provenance", {}).get("model") == "offline-example":
        lines += ["", "Offline example with scripted reports. No model calls."]
    bindings = {source["name"]: source for source in result["sources"]}
    if result.get("math_policy") and "core" in bindings:
        lines += ["", f"数学正确性规则 {result['math_policy']}"]
        snapshot = TomlStore().load(Path(bindings["core"]["path"]))
        for issue in snapshot["issues"]:
            if is_math_zero(issue):
                spans = [f"{start}–{end}" for loc in issue["locations"]
                         if loc["material_id"] == "candidate" for start, end in loc["ranges"]]
                lines += ["", "## 全文数学错误", f"原卷第 {'、'.join(spans)} 行",
                          issue["basis"], "独立复核 " + ", ".join(issue["confirmation_report_ids"])]
                break
    if strength is None:
        return "\n".join(lines) + "\n"
    binding = bindings["strength"]
    if decision.get("score", 0) > 0:
        points = math.fsum(item["score"] for item in strength["items"])
        lines += ["", f"基础分 {decision['score'] - points:g}，分项合计 {points:g}。"]
    lines += ["", f"[强度评审快照](<{binding['path']}>) · SHA256 `{binding['sha256']}`"]
    materials = {"candidate": case.candidate_path, "problem": spec.source_path("problem"),
                 "rubric": spec.source_path("rubric")}
    materials.update({ref["id"]: (spec.path.parent / Path(ref["path"]).expanduser()).resolve()
                      for ref in spec.references if ref.get("path")})
    tiers = {item["id"]: item["allowed_scores"] for item in spec.strength_view()}
    for item in strength["items"]:
        item_id = item["item_id"]
        value = f"{item['score']:g}/{max(tiers[item_id]):g}" if "score" in item else item["status"]
        lines += ["", f"## {item_id} · {value}", "", item["basis"]]
        if item["comparison_scope"]:
            lines += ["", "**比较范围**", "", item["comparison_scope"]]
        if item["evidence"]:
            lines += ["", "**原始证据行号**", ""]
            for evidence in item["evidence"]:
                material = evidence["material_id"]
                links = []
                for start, end in evidence["ranges"]:
                    label = str(start) if start == end else f"{start}–{end}"
                    links.append(f"[{label}](<{materials[material]}:{start}>)" if material in materials else label)
                lines.append(f"- {material} {'、'.join(links)}")
    return "\n".join(lines) + "\n"


def report_from_snapshot(path: Path, schemas: SchemaRegistry) -> str:
    store = TomlStore()
    result = store.load(path)
    validate_final_snapshot(result, schemas)
    sources = {source["name"]: source for source in result["sources"]}
    spec = TaskSpec.load(Path(sources["spec"]["path"]), allow_draft=True)
    case = EvaluationCase.load(Path(sources["case"]["path"]))
    strength = None
    if "strength" in sources:
        raw = Path(sources["strength"]["path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sources["strength"]["sha256"]:
            raise ContractViolation("strength snapshot changed before rendering")
        strength = tomllib.loads(raw.decode("utf-8"))
    return render_report(result, spec, case, strength)


def validate_final_snapshot(result: dict, schemas: SchemaRegistry) -> None:
    """Recheck source hashes and recompute the score without writing files."""
    schemas.validate("evaluation_result.schema.json", result)
    sources = {s["name"]: Path(s["path"]) for s in result["sources"]}
    if len(sources) != len(result["sources"]) or not {"case", "spec", "scoring_policy"} <= sources.keys():
        raise ContractViolation("final snapshot source registry is incomplete or duplicated")
    for source in result["sources"]:
        if sha256_file(Path(source["path"])) != source["sha256"]:
            raise ContractViolation("final snapshot source hash changed")
    case = EvaluationCase.load(sources["case"])
    spec = TaskSpec.load(sources["spec"], allow_draft=True)
    expected = finalize_evaluation(spec, case, evaluation_id=result["evaluation_id"],
        stage_paths={n:p for n,p in sources.items() if n in STAGE_FILES}, run_dir=sources["case"].parent,
        schemas=schemas, provenance=result["provenance"], execution=result["execution"], write_result=False)
    for key in ("math_policy", "task_id", "submission_id", "spec_id", "spec_sha256", "candidate_sha256", "scoring_policy_sha256",
                "external_source_required",
                "max_score", "decision", "gates", "items", "sources"):
        if result.get(key, False) != expected.get(key, False):
            raise ContractViolation(f"final snapshot {key} differs from bound source aggregation")
