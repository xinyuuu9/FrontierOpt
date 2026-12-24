"""Deterministic host checks for cross-object evaluator contracts."""

from __future__ import annotations

import copy
import hashlib
import json
import math
from collections import defaultdict
from typing import Any, Iterable

from .reproduction import derive_reproduction_decision, derive_target_status
from .strength import apply_human_review, combine_assessments


MATH_POLICY = "whole-submission/v1"
MATH_ZERO = "substantive_math_error"
MATH_INSTRUCTION = (
    "Stay within your assigned role and scope. The evaluator checks every mathematical "
    "assertion presented as established in the frozen submission. "
    "An independently confirmed substantive error or essential proof gap anywhere gives zero, "
    "including separate proofs, comparisons, examples, imports and optional cost claims. "
    "This supersedes only older instructions to excuse an error because it is off the main "
    "path or to delete the assertion and score the remainder. Keep the task, mandatory scope, "
    "allowed routes, comparison rules and numerical tiers unchanged. Omitted optional work, "
    "unused conjectures, true weaker results and uniquely recoverable harmless slips are exempt. "
    "Unresolved verification stays pending unless another zero condition is confirmed."
)


class ContractViolation(ValueError):
    """Raised when a schema-valid report violates a host invariant."""


def is_math_zero(issue: dict[str, Any]) -> bool:
    return (
        issue["kind"] not in {"missing_requirement", "annotation_gap"}
        and issue["disposition"] == "confirmed"
        and issue["substantive"] == "yes"
        and bool(issue["claim_ids"]) and bool(issue["discovery_report_ids"])
        and any(e["material_id"] == "candidate" and e["ranges"] for e in issue["locations"])
        and bool(issue["confirmation_report_ids"])
        and set(issue["confirmation_report_ids"]).isdisjoint(issue["discovery_report_ids"])
    )


def validate_whole_submission(core: dict[str, Any]) -> None:
    """Check the policy on every live stage boundary, including offline finalization."""
    if core.get("math_policy") != MATH_POLICY:
        raise ContractViolation("a new evaluation requires a whole-submission core")
    decision = core["decision"]
    issues = core["issues"]
    failed = any(is_math_zero(i) for i in issues)
    if failed != (decision["math_status"] == "fail") or failed != (MATH_ZERO in decision["zero_reasons"]):
        raise ContractViolation("math verdict disagrees with the confirmed issues")
    if failed and decision["zero_eligible"] != "eligible":
        raise ContractViolation("a confirmed substantive error requires zero")
    for i in issues:
        if i["kind"] == "missing_requirement":
            continue
        if i["disposition"] == "confirmed" and not is_math_zero(i):
            raise ContractViolation("a mathematical zero requires independent confirmation")
        if i["disposition"] == "non_blocking" and (
            i["substantive"] != "no" or not i["confirmation_report_ids"]
            or not i["discovery_report_ids"]
            or not set(i["confirmation_report_ids"]).isdisjoint(i["discovery_report_ids"])
        ):
            raise ContractViolation("a substantive or unresolved issue cannot be cleared")
    if decision["math_status"] == "pass":
        marked = {c["id"] for c in core["annotation"]["claims"]}
        checked = {r["claim_id"] for r in core["claim_reviews"] if r["checked_by"]}
        if (not marked or checked != marked
                or any(i["disposition"] == "unresolved" for i in issues)
                or any(r["code"] in {"pending_math", "pending_source"} for r in core["pending_reasons"])):
            raise ContractViolation("full mathematical coverage required before pass")


def validate_external_source_marker(result: dict[str, Any]) -> None:
    """Ensure the source-rerun marker is derived from unresolved source issues."""

    expected = any(
        issue.get("external_source_required") is True
        and issue.get("disposition") == "unresolved"
        for issue in result.get("issues", [])
    )
    if bool(result.get("external_source_required", False)) != expected:
        raise ContractViolation("external_source_required does not match unresolved source issues")
    if expected and not any(
        reason.get("code") == "pending_source"
        for reason in result.get("pending_reasons", [])
    ):
        raise ContractViolation("external_source_required result must record pending_source")


def validate_human_strength_review(result: dict, items: list[dict], schemas: Any) -> None:
    """Replay a human decision against the unchanged original model snapshot."""
    if "human_review" not in result:
        return
    from pathlib import Path
    from .storage import TomlStore
    from .task_spec import sha256_file

    review = result["human_review"]
    path = Path(review["source_path"])
    if not path.is_absolute() or sha256_file(path) != review["source_sha256"]:
        raise ContractViolation("human review source hash/path mismatch")
    source = TomlStore().load(path)
    schemas.validate("conclusion_strength.schema.json", source)
    try:
        expected = apply_human_review(source, review, items)
    except ValueError as exc:
        raise ContractViolation(str(exc)) from exc
    if result != expected:
        raise ContractViolation("human-reviewed strength differs from its declared source and decisions")


def validate_strength_report(view: dict[str, Any], report: dict[str, Any]) -> None:
    if report["assessment_kind"] != view["assessment_kind"]:
        raise ContractViolation("strength assessment kind does not match assignment")
    items = {item["id"]: item for item in view["strength_items"]}
    materials = {m["material_id"]: (m["text"], m["line_count"]) for m in view["materials"]}
    claims = {claim["id"] for claim in view["core_result"]["annotation"]["claims"]}
    issues = {issue["id"] for issue in view["core_result"]["issues"]}
    validity = report["task_validity"]
    gate_ids = _unique(validity["source_gate_ids"], "source gate IDs")
    if not gate_ids <= {gate["id"] for gate in view["gates"]}:
        raise ContractViolation("task validity cites an unknown source gate")
    _validate_locations(validity["evidence"], materials, "task-validity evidence")
    validity_materials = {e["material_id"] for e in validity["evidence"]}
    if validity["status"] in {"pass", "fail"} and not {"candidate", "rubric"} <= validity_materials:
        raise ContractViolation("determinate task validity requires candidate and rubric evidence")
    observed = _unique((item["item_id"] for item in report["items"]), "strength item IDs")
    expected = set(items) if validity["status"] in {"pass", "not_applicable"} else set()
    if observed != expected:
        raise ContractViolation("strength report must cover exactly the applicable assigned items")
    for observation in report["items"]:
        if not _unique(observation["claim_ids"], "strength claim IDs") <= claims:
            raise ContractViolation("strength report cites an unknown claim")
        if not _unique(observation["issue_ids"], "strength issue IDs") <= issues:
            raise ContractViolation("strength report cites an unknown issue")
        _validate_locations(observation["evidence"], materials, "strength item evidence")
        score = observation["score"]
        if observation["status"] == "scored":
            allowed = items[observation["item_id"]]["allowed_scores"]
            if type(score) not in {int, float} or not math.isfinite(score) or score not in allowed:
                raise ContractViolation("strength score is outside this item's explicit allowed scores")
            if not observation["comparison_scope"].strip():
                raise ContractViolation("scored strength item requires a comparison scope")
            if not {"candidate", "rubric"} <= {e["material_id"] for e in observation["evidence"]}:
                raise ContractViolation("scored strength item requires candidate and rubric evidence")
        elif score is not None:
            raise ContractViolation("pending strength item must not have a score")
    _unique((request["id"] for request in report["review_requests"]), "review request IDs")
    for request in report["review_requests"]:
        if not _unique(request["claim_ids"], "review claim IDs") <= claims:
            raise ContractViolation("review request cites an unknown claim")
        affected = _unique(request["affected_item_ids"], "affected strength items")
        if not affected <= set(items) or (not affected and not request["affects_eligibility"]):
            raise ContractViolation("review request has no valid affected scope")
        _validate_locations(request["evidence"], materials, "review evidence")
        if not any(e["material_id"] == "candidate" for e in request["evidence"]):
            raise ContractViolation("mathematical review request requires candidate evidence")


def validate_strength_result(
    result: dict[str, Any], items: list[dict[str, Any]], reports: list[dict[str, Any]],
    *, upstream_passed: bool,
) -> None:
    ids = _unique((report["report_id"] for report in reports), "strength report IDs")
    kinds = _unique((report["assessment_kind"] for report in reports), "assessment kinds")
    if not kinds <= set(result["assessment_kinds"]):
        raise ContractViolation("unexpected strength assessment kind")
    if set(result["execution"]["report_ids"]) != ids:
        raise ContractViolation("strength report registry is inconsistent")
    expected = combine_assessments(items, reports, result["assessment_kinds"], upstream_passed=upstream_passed)
    for key in ("task_validity", "items", "review_requests", "decision"):
        if result[key] != expected[key]:
            raise ContractViolation(f"strength {key} differs from deterministic consensus")
    if not all(reason in result["pending_reasons"] for reason in expected["pending_reasons"]):
        raise ContractViolation("strength pending reasons are missing")
    execution = result["execution"]
    if set(execution["checked_item_ids"]) != {i["item_id"] for i in result["items"] if i["status"] != "not_run"}:
        raise ContractViolation("strength checked scope is inconsistent")
    if set(execution["cancelled_item_ids"]) != {i["item_id"] for i in result["items"] if i["status"] == "not_run"}:
        raise ContractViolation("strength cancelled scope is inconsistent")


def validate_reproduction_report(view: dict[str, Any], report: dict[str, Any]) -> None:
    """Bind observations to assigned targets, core claims and frozen sources."""

    reference_id = view["reference"]["id"]
    if report["reference_id"] != reference_id:
        raise ContractViolation("reproduction report references the wrong source")
    targets = {item["id"]: item for item in view["targets"]}
    observed = _unique(
        (item["target_id"] for item in report["targets"]), "reproduction target IDs"
    )
    if observed != set(targets):
        raise ContractViolation("reproduction observations must cover assigned targets exactly")
    claim_ids = {claim["id"] for claim in view["core_result"]["annotation"]["claims"]}
    candidate_materials = {
        "candidate": (view["candidate"]["text"], view["candidate_line_count"])
    }
    reference_materials = {
        item["id"]: (item["text"], item["line_count"])
        for item in view["references"]
    }

    requests = report.get("review_requests", [])
    _unique((r["id"] for r in requests), "reproduction math request IDs")
    for request in requests:
        if not set(request["claim_ids"]) <= claim_ids:
            raise ContractViolation("unknown claim in reproduction math request")
        _validate_locations(request["evidence"], candidate_materials, "reproduction math request")

    def check_candidate_evidence(item: dict[str, Any]) -> None:
        ids = _unique(item["candidate_claim_ids"], "candidate claim IDs")
        if not ids <= claim_ids:
            raise ContractViolation("reproduction report references an unknown core claim")
        _validate_locations(
            item["candidate_evidence"], candidate_materials, "reproduction candidate evidence"
        )

    for observation in report["targets"]:
        target = targets[observation["target_id"]]
        check_candidate_evidence(observation)
        if (
            observation["applicability"] != "applicable"
            and target.get("applicability", "all") != "conditional"
        ):
            raise ContractViolation("unconditional reproduction target must be applicable")
        if observation["candidate_presence"] == "present" and (
            not observation["candidate_claim_ids"] or not observation["candidate_evidence"]
        ):
            raise ContractViolation("present reproduction target requires core claims and evidence")
        if observation["candidate_presence"] == "absent" and observation["candidate_claim_ids"]:
            raise ContractViolation("absent reproduction target cannot cite supporting claims")
        for location in observation["reference_evidence"]:
            if location["reference_id"] != reference_id:
                raise ContractViolation("target evidence must cite its assigned reference")
            _validate_locations(
                [{"material_id": reference_id, "ranges": location["ranges"]}],
                reference_materials,
                "reproduction reference evidence",
            )
        status = derive_target_status(observation)
        if status in {"matched", "not_matched"} and not observation["reference_evidence"]:
            raise ContractViolation("determinate target comparison requires reference evidence")
        if (
            observation["dimensions"]["additional_contribution"] == "substantive"
            and not observation["candidate_evidence"]
        ):
            raise ContractViolation("additional contribution requires candidate evidence")

    extra = report["additional_contribution"]
    check_candidate_evidence(extra)
    if extra["status"] == "substantive" and (
        not extra["candidate_claim_ids"] or not extra["candidate_evidence"]
    ):
        raise ContractViolation("substantive additional result requires core claims and evidence")


def validate_reproduction_result(
    result: dict[str, Any], task_targets: list[dict[str, Any]]
) -> None:
    """Validate the final snapshot's scope, provenance and derived decision."""

    expected_targets = {item["id"]: item for item in task_targets}
    target_ids = _unique((item["target_id"] for item in result["targets"]), "result target IDs")
    if target_ids != set(expected_targets):
        raise ContractViolation("reproduction result must contain every task target")
    execution = result["execution"]
    if _unique(execution["target_ids"], "execution target IDs") != target_ids:
        raise ContractViolation("reproduction execution scope does not match targets")
    report_ids = _unique(execution["report_ids"], "reproduction report IDs")
    core_passed = execution["stage"] != "not_run"
    reference_ids = {item["reference_id"] for item in task_targets}
    loaded = _unique((item["reference_id"] for item in result["references"]), "loaded reference IDs")
    if loaded != (reference_ids if core_passed else set()):
        raise ContractViolation("reproduction source bindings differ from the designated scope")
    if core_passed and not task_targets:
        if (execution["stage"] != "not_needed" or result["additional_contributions"]
                or result.get("review_requests") or report_ids):
            raise ContractViolation("empty reproduction scope requires not_needed and no reports")
    if core_passed and task_targets and execution["stage"] == "not_needed":
        raise ContractViolation("a designated public target cannot be skipped")
    if _unique(execution["reference_ids"], "execution reference IDs") != reference_ids:
        raise ContractViolation("reproduction reference scope does not match task targets")
    expected_cancelled = set() if core_passed else target_ids
    if _unique(execution["cancelled_target_ids"], "cancelled target IDs") != expected_cancelled:
        raise ContractViolation("cancelled reproduction scope is inconsistent")
    for target in result["targets"]:
        source = expected_targets[target["target_id"]]
        if target["reference_id"] != source["reference_id"]:
            raise ContractViolation("result target references the wrong source")
        if not set(target["checked_by"]) <= report_ids:
            raise ContractViolation("target checked_by contains an unregistered report")
        if core_passed:
            if target["applicability"] != "applicable" and source.get("applicability", "all") != "conditional":
                raise ContractViolation("unconditional result target must be applicable")
            if target["status"] != derive_target_status(target):
                raise ContractViolation("target status differs from deterministic comparison")
            if target["status"] != "pending" and not target["checked_by"]:
                raise ContractViolation("determinate target result has no checker report")
        elif target["status"] != "not_run" or target["checked_by"]:
            raise ContractViolation("skipped reproduction targets must be not_run")
    extras = result["additional_contributions"]
    if core_passed and task_targets:
        if _unique((item["reference_id"] for item in extras), "additional-result reference IDs") != reference_ids:
            raise ContractViolation("each reference requires an additional-result scan")
        for item in extras:
            if not set(item["checked_by"]) <= report_ids:
                raise ContractViolation("additional-result scan contains an unregistered report")
            if item["status"] in {"none", "substantive"} and not item["checked_by"]:
                raise ContractViolation("determinate additional-result scan has no checker report")
    used_reports = {
        report_id for item in [*result["targets"], *extras] for report_id in item["checked_by"]
    }
    if used_reports != report_ids:
        raise ContractViolation("reproduction report registry does not match checked_by")
    checked_references = {item["reference_id"] for item in extras if item["checked_by"]}
    if _unique(execution["checked_reference_ids"], "checked reference IDs") != checked_references:
        raise ContractViolation("checked reference scope does not match reports")
    for request in result.get("review_requests", []):
        if request["report_id"] not in report_ids or request["reference_id"] not in reference_ids:
            raise ContractViolation("unbound reproduction math request")
    expected_decision = derive_reproduction_decision(
        result["targets"], extras, open_math=bool(result.get("review_requests")),
        gate_id=result["decision"]["gate_id"], core_passed=core_passed,
    )
    if result["decision"] != expected_decision:
        raise ContractViolation("reproduction decision differs from deterministic aggregation")


def annotation_digest(annotation: dict[str, Any]) -> str:
    """Return the canonical digest used to bind a repair to one annotation."""

    encoded = json.dumps(
        annotation,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _unique(values: Iterable[str], label: str) -> set[str]:
    values = list(values)
    if len(values) != len(set(values)):
        raise ContractViolation(f"duplicate {label}")
    return set(values)


def _materials(input_payload: dict[str, Any]) -> dict[str, tuple[str, int]]:
    result: dict[str, tuple[str, int]] = {}
    sources = [input_payload["problem"], input_payload["candidate"]]
    sources.extend(input_payload.get("background_materials", []))
    for material in sources:
        material_id = material["material_id"]
        if material_id in result:
            raise ContractViolation(f"duplicate material_id: {material_id}")
        line_count = max(1, len(material["text"].splitlines()))
        result[material_id] = (material["text"], line_count)
    return result


def _validate_locations(
    locations: list[dict[str, Any]],
    materials: dict[str, tuple[str, int]],
    label: str,
) -> None:
    for location in locations:
        material_id = location["material_id"]
        if material_id not in materials:
            raise ContractViolation(f"{label} references unknown material: {material_id}")
        line_count = materials[material_id][1]
        for start, end in location["ranges"]:
            if start > end or end > line_count:
                raise ContractViolation(
                    f"{label} range [{start}, {end}] is outside {material_id} (1..{line_count})"
                )


def annotation_module_locations(
    annotation: dict[str, Any], module: dict[str, Any]
) -> list[dict[str, Any]]:
    """Return canonical locations for a compact or legacy module."""

    locations = module.get("locations")
    if locations is not None:
        return locations
    module_range = module.get("range")
    if module_range is None:
        raise ContractViolation(f"module {module.get('id', '<unknown>')} has no range")
    return [
        {
            "material_id": annotation["candidate_material_id"],
            "ranges": [module_range],
        }
    ]


def annotation_claim_locations(
    annotation: dict[str, Any], claim: dict[str, Any]
) -> list[dict[str, Any]]:
    """Return canonical evidence locations for a compact or legacy claim."""

    locations = claim.get("locations")
    if locations is not None:
        return locations
    evidence_ranges = claim.get("evidence_ranges")
    if evidence_ranges is None:
        raise ContractViolation(f"claim {claim.get('id', '<unknown>')} has no evidence range")
    return [
        {
            "material_id": annotation["candidate_material_id"],
            "ranges": evidence_ranges,
        }
    ]


def annotation_coverage(
    input_payload: dict[str, Any], annotation: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Compute candidate coverage and gaps from ordered module ranges."""

    if "covered_ranges" in annotation or "unmapped_ranges" in annotation:
        return (
            list(annotation.get("covered_ranges", [])),
            list(annotation.get("unmapped_ranges", [])),
        )

    candidate_id = annotation["candidate_material_id"]
    candidate = next(
        material
        for material in [input_payload["candidate"]]
        if material["material_id"] == candidate_id
    )
    line_count = max(1, len(candidate["text"].splitlines()))
    ranges = [
        range_pair
        for module in annotation["modules"]
        for location in annotation_module_locations(annotation, module)
        if location["material_id"] == candidate_id
        for range_pair in location["ranges"]
    ]
    merged: list[list[int]] = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    gaps: list[list[int]] = []
    cursor = 1
    for start, end in merged:
        if cursor < start:
            gaps.append([cursor, start - 1])
        cursor = max(cursor, end + 1)
    if cursor <= line_count:
        gaps.append([cursor, line_count])
    covered = [
        {
            "material_id": candidate_id,
            "ranges": merged,
        }
    ] if merged else []
    unmapped = [
        {
            "material_id": candidate_id,
            "ranges": gaps,
        }
    ] if gaps else []
    return covered, unmapped


def normalize_compact_annotation(
    annotation: dict[str, Any],
    candidate_line_count: int | None = None,
) -> dict[str, Any]:
    """Normalize structural boundaries before strict annotation validation."""

    normalized = copy.deepcopy(annotation)
    target_claim_id = normalized.get("target_claim_id")
    target_path = normalized.get("target_path_claim_ids")
    if (
        isinstance(target_claim_id, str)
        and isinstance(target_path, list)
        and target_claim_id in target_path
        and target_path[-1] != target_claim_id
    ):
        normalized["target_path_claim_ids"] = [
            claim_id for claim_id in target_path if claim_id != target_claim_id
        ] + [target_claim_id]
    if not any("range" in module for module in normalized.get("modules", [])):
        return normalized

    claims = {claim["id"]: claim for claim in normalized["claims"]}
    modules = normalized["modules"]
    if candidate_line_count is not None:
        retained_modules: list[dict[str, Any]] = []
        replacements: dict[str, str] = {}
        for module in modules:
            raw_start = module["range"][0]
            if raw_start > candidate_line_count and retained_modules:
                replacements[module["id"]] = retained_modules[-1]["id"]
                retained_modules[-1]["claim_ids"].extend(module["claim_ids"])
            else:
                retained_modules.append(module)
        modules = retained_modules
        normalized["modules"] = modules
        for claim in normalized["claims"]:
            claim["module_id"] = replacements.get(claim["module_id"], claim["module_id"])
    module_order = [module["id"] for module in modules]

    def clamp_range(range_pair: list[int]) -> list[int]:
        if candidate_line_count is None:
            return range_pair
        start = max(1, min(range_pair[0], candidate_line_count))
        end = max(start, min(range_pair[1], candidate_line_count))
        return [start, end]

    for module in modules:
        module["range"] = clamp_range(module["range"])
    if candidate_line_count is not None and modules:
        # Leading/trailing prose belongs to the adjacent proof envelope. This
        # avoids spending a repair call on title or closing context that does
        # not form an independent module.
        modules[0]["range"][0] = 1
        modules[-1]["range"][1] = candidate_line_count
    for claim in normalized["claims"]:
        claim["evidence_ranges"] = [
            clamp_range(range_pair) for range_pair in claim.get("evidence_ranges", [])
        ]

    module_ranges = {
        module["id"]: tuple(module["range"])
        for module in modules
    }

    def evidence_ranges(claim: dict[str, Any]) -> list[list[int]]:
        return list(claim.get("evidence_ranges", []))

    def contains(module_range: tuple[int, int], ranges: list[list[int]]) -> bool:
        return all(
            module_range[0] <= start <= end <= module_range[1]
            for start, end in ranges
        )

    for claim in normalized["claims"]:
        ranges = evidence_ranges(claim)
        if not ranges:
            continue
        current_module_id = claim["module_id"]
        if contains(module_ranges[current_module_id], ranges):
            continue
        candidates = [
            module_id
            for module_id, module_range in module_ranges.items()
            if contains(module_range, ranges)
        ]
        if len(candidates) == 1:
            claim["module_id"] = candidates[0]
        elif len(candidates) > 1:
            raise ContractViolation(
                f"claim {claim['id']} evidence has multiple module owners"
            )
        else:
            current_index = module_order.index(current_module_id)
            next_module_id = (
                module_order[current_index + 1]
                if current_index + 1 < len(module_order)
                else None
            )
            maximum_evidence_end = max(end for _, end in ranges)
            if next_module_id is not None:
                next_start, next_end = module_ranges[next_module_id]
                if next_start <= maximum_evidence_end <= next_end:
                    claim["module_id"] = next_module_id
                    continue
            previous_module_id = (
                module_order[current_index - 1] if current_index > 0 else None
            )
            previous_start = (
                module_ranges[previous_module_id][0]
                if previous_module_id is not None
                else None
            )
            if previous_start is not None and min(start for start, _ in ranges) < previous_start:
                raise ContractViolation(
                    f"claim {claim['id']} evidence does not have one module owner"
                )

    claims_by_module = {module["id"]: [] for module in modules}
    for claim in normalized["claims"]:
        claims_by_module[claim["module_id"]].append(claim["id"])
    for module in modules:
        module["claim_ids"] = claims_by_module[module["id"]]

    index = 0
    while index + 1 < len(module_order):
        previous_id = module_order[index]
        current_id = module_order[index + 1]
        previous_claim_ranges = [
            range_pair
            for claim_id in claims_by_module[previous_id]
            for range_pair in evidence_ranges(claims[claim_id])
        ]
        current_claim_ranges = [
            range_pair
            for claim_id in claims_by_module[current_id]
            for range_pair in evidence_ranges(claims[claim_id])
        ]
        if previous_claim_ranges and current_claim_ranges:
            previous_max = max(end for _, end in previous_claim_ranges)
            current_min = min(start for start, _ in current_claim_ranges)
            if previous_max >= current_min:
                claims_by_module[previous_id].extend(claims_by_module[current_id])
                for claim_id in claims_by_module[current_id]:
                    claims[claim_id]["module_id"] = previous_id
                module_ranges[previous_id] = (
                    min(module_ranges[previous_id][0], module_ranges[current_id][0]),
                    max(module_ranges[previous_id][1], module_ranges[current_id][1]),
                )
                modules[index]["claim_ids"] = claims_by_module[previous_id]
                modules.pop(index + 1)
                module_order.pop(index + 1)
                module_ranges.pop(current_id)
                claims_by_module.pop(current_id)
                continue
        index += 1

    desired_ranges: dict[str, list[int]] = {}
    evidence_bounds: dict[str, tuple[int, int] | None] = {}
    for module in modules:
        module_evidence_ranges = [
            range_pair
            for claim_id in module["claim_ids"]
            for range_pair in claims[claim_id].get("evidence_ranges", [])
        ]
        bounds = (
            (
                min(start for start, _ in module_evidence_ranges),
                max(end for _, end in module_evidence_ranges),
            )
            if module_evidence_ranges
            else None
        )
        evidence_bounds[module["id"]] = bounds
        original_start, original_end = module_ranges[module["id"]]
        desired_ranges[module["id"]] = [
            min(original_start, bounds[0]) if bounds else original_start,
            max(original_end, bounds[1]) if bounds else original_end,
        ]

    for index in range(1, len(module_order)):
        previous_id = module_order[index - 1]
        current_id = module_order[index]
        previous_range = desired_ranges[previous_id]
        current_range = desired_ranges[current_id]
        if current_range[0] <= previous_range[1]:
            previous_bounds = evidence_bounds[previous_id]
            current_bounds = evidence_bounds[current_id]
            if previous_bounds is None or current_bounds is None:
                raise ContractViolation(
                    f"module ranges overlap at {previous_id} and {current_id}"
                )
            if previous_bounds[1] >= current_bounds[0]:
                raise ContractViolation(
                    f"claim evidence overlaps module boundary between {previous_id} and {current_id}"
                )
            boundary = current_bounds[0] - 1
            previous_range[1] = boundary
            current_range[0] = boundary + 1

    if candidate_line_count is not None and module_order:
        desired_ranges[module_order[-1]][1] = candidate_line_count

    for module in modules:
        module["range"] = desired_ranges[module["id"]]

    original_claim_order = {
        claim["id"]: index for index, claim in enumerate(normalized["claims"])
    }
    normalized["claims"] = sorted(
        normalized["claims"],
        key=lambda claim: (
            module_order.index(claim["module_id"]),
            original_claim_order[claim["id"]],
        ),
    )

    target_claim_id = normalized["target_claim_id"]
    for claim in normalized["claims"]:
        if claim["id"] == target_claim_id:
            claim["role"] = "target"
        elif claim["role"] == "target":
            claim["role"] = "derivation"
    return normalized


def _locations_overlap(left: dict[str, Any], right: dict[str, Any]) -> bool:
    if left["material_id"] != right["material_id"]:
        return False
    return any(
        left_start <= right_end and right_start <= left_end
        for left_start, left_end in left["ranges"]
        for right_start, right_end in right["ranges"]
    )


def _locations_hit_scope(
    locations: list[dict[str, Any]], scope_locations: list[dict[str, Any]]
) -> bool:
    return any(
        _locations_overlap(location, scope_location)
        for location in locations
        for scope_location in scope_locations
    )


def _location_equal(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return left == right


def _check_acyclic(claim_ids: set[str], dependencies: list[dict[str, Any]]) -> None:
    graph: dict[str, set[str]] = defaultdict(set)
    for dependency in dependencies:
        source = dependency["from_claim_id"]
        target = dependency["to_claim_id"]
        if source == target:
            raise ContractViolation(f"self dependency: {source}")
        graph[source].add(target)

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(claim_id: str) -> None:
        if claim_id in visiting:
            raise ContractViolation("dependency graph contains a cycle")
        if claim_id in visited:
            return
        visiting.add(claim_id)
        for dependency in graph.get(claim_id, ()):
            visit(dependency)
        visiting.remove(claim_id)
        visited.add(claim_id)

    for claim_id in claim_ids:
        visit(claim_id)


def validate_annotation(input_payload: dict[str, Any], annotation: dict[str, Any]) -> None:
    """Validate annotation references, ranges, and the frozen target path."""

    if annotation["protocol_version"] != input_payload["protocol_version"]:
        raise ContractViolation("annotation protocol_version does not match input")
    if annotation["task_id"] != input_payload["task_id"]:
        raise ContractViolation("annotation task_id does not match input")
    if annotation["submission_id"] != input_payload["submission_id"]:
        raise ContractViolation("annotation submission_id does not match input")
    if annotation["candidate_material_id"] != input_payload["candidate"]["material_id"]:
        raise ContractViolation("annotation candidate_material_id does not match input")

    materials = _materials(input_payload)
    module_ids = _unique((module["id"] for module in annotation["modules"]), "module IDs")
    claim_ids = _unique((claim["id"] for claim in annotation["claims"]), "claim IDs")
    requirement_ids = _unique(
        (requirement["requirement_id"] for requirement in annotation["requirements"]),
        "annotation requirement IDs",
    )
    _unique(
        (item["id"] for item in annotation.get("external_results", [])),
        "external result IDs",
    )

    module_claim_ids: set[str] = set()
    module_ranges: dict[str, tuple[int, int]] = {}
    previous_module_end: int | None = None
    for module in annotation["modules"]:
        locations = annotation_module_locations(annotation, module)
        _validate_locations(locations, materials, f"module {module['id']}")
        if len(locations) != 1:
            raise ContractViolation(
                f"module {module['id']} must have exactly one primary location"
            )
        primary_location = locations[0]
        if primary_location["material_id"] != annotation["candidate_material_id"]:
            raise ContractViolation(
                f"module {module['id']} primary location must cite the candidate"
            )
        if len(primary_location["ranges"]) != 1:
            raise ContractViolation(
                f"module {module['id']} primary location must have one continuous range"
            )
        module_start, module_end = primary_location["ranges"][0]
        if previous_module_end is not None and module_start <= previous_module_end:
            raise ContractViolation(
                "modules must be ordered by non-overlapping candidate ranges"
            )
        previous_module_end = module_end
        module_ranges[module["id"]] = (module_start, module_end)
        for claim_id in module["claim_ids"]:
            if claim_id not in claim_ids:
                raise ContractViolation(f"module {module['id']} references unknown claim: {claim_id}")
            module_claim_ids.add(claim_id)
    if module_claim_ids != claim_ids:
        raise ContractViolation("module claim_ids do not cover annotation claims exactly")

    for claim in annotation["claims"]:
        if claim["module_id"] not in module_ids:
            raise ContractViolation(f"claim {claim['id']} references unknown module")
        module = next(item for item in annotation["modules"] if item["id"] == claim["module_id"])
        if claim["id"] not in module["claim_ids"]:
            raise ContractViolation(f"claim {claim['id']} is not listed by its module")
        locations = annotation_claim_locations(annotation, claim)
        _validate_locations(locations, materials, f"claim {claim['id']}")
        module_start, module_end = module_ranges[claim["module_id"]]
        candidate_ranges = [
            range_pair
            for location in locations
            if location["material_id"] == annotation["candidate_material_id"]
            for range_pair in location["ranges"]
        ]
        if not candidate_ranges:
            raise ContractViolation(
                f"claim {claim['id']} must have candidate evidence inside its module"
            )
        outside_ranges = [
            range_pair
            for range_pair in candidate_ranges
            if not (module_start <= range_pair[0] <= range_pair[1] <= module_end)
        ]
        if outside_ranges:
            raise ContractViolation(
                f"claim {claim['id']} evidence ranges {outside_ranges} must be fully "
                f"contained in module {claim['module_id']} range "
                f"[{module_start}, {module_end}]"
            )
        if "requirement_ids" in claim:
            unknown_requirement_ids = set(claim["requirement_ids"]) - requirement_ids
            if unknown_requirement_ids:
                raise ContractViolation(
                    f"claim {claim['id']} references unknown requirement"
                )

    dependency_pairs: set[tuple[str, str]] = set()
    dependencies = annotation.get("dependencies", [])
    for dependency in dependencies:
        source = dependency["from_claim_id"]
        target = dependency["to_claim_id"]
        if source not in claim_ids or target not in claim_ids:
            raise ContractViolation("dependency references unknown claim")
        pair = (source, target)
        if pair in dependency_pairs:
            raise ContractViolation(f"duplicate dependency: {source}->{target}")
        dependency_pairs.add(pair)
    if dependencies:
        _check_acyclic(claim_ids, dependencies)

    target_claim_id = annotation["target_claim_id"]
    if target_claim_id not in claim_ids:
        raise ContractViolation("target_claim_id is not a known claim")
    target_role_ids = [
        claim["id"] for claim in annotation["claims"] if claim["role"] == "target"
    ]
    if target_role_ids != [target_claim_id]:
        raise ContractViolation(
            "only target_claim_id may use role=target"
        )
    target_path = annotation["target_path_claim_ids"]
    if len(target_path) != len(set(target_path)):
        raise ContractViolation("target_path_claim_ids must not contain duplicates")
    if target_path[-1] != target_claim_id:
        raise ContractViolation("target_path_claim_ids must end at target_claim_id")
    for current, following in zip(target_path, target_path[1:]):
        if current not in claim_ids or following not in claim_ids:
            raise ContractViolation("target path references unknown claim")
        if dependencies:
            if (following, current) not in dependency_pairs:
                raise ContractViolation(
                    f"target path edge is missing: {following} depends on {current}"
                )

    input_requirements = {item["id"]: item for item in input_payload["requirements"]}
    if requirement_ids != set(input_requirements):
        raise ContractViolation("annotation requirements do not match input requirements")
    for requirement in annotation["requirements"]:
        source = input_requirements[requirement["requirement_id"]]
        expected_applicability = source.get("applicability", "always")
        for key in ("statement", "mandatory", "applicability"):
            if key in requirement and requirement[key] != source.get(key, expected_applicability):
                raise ContractViolation(
                    f"annotation requirement metadata differs from input: {requirement['requirement_id']}"
                )
        if expected_applicability == "conditional":
            condition = requirement.get("applicability_condition")
            if condition is not None and condition != source.get("applicability_condition"):
                raise ContractViolation(
                    f"annotation applicability condition differs from input: {requirement['requirement_id']}"
                )
        for claim_id in requirement["claim_ids"]:
            if claim_id not in claim_ids:
                raise ContractViolation(f"requirement references unknown claim: {claim_id}")
        _validate_locations(
            requirement.get("evidence", []),
            materials,
            f"requirement {requirement['requirement_id']}",
        )

    for external in annotation.get("external_results", []):
        _validate_locations(external["locations"], materials, f"external result {external['id']}")
    if "covered_ranges" in annotation:
        _validate_locations(annotation["covered_ranges"], materials, "covered_ranges")
    if "unmapped_ranges" in annotation:
        _validate_locations(annotation["unmapped_ranges"], materials, "unmapped_ranges")


def validate_annotation_repair(
    input_payload: dict[str, Any],
    base_annotation: dict[str, Any],
    repair: dict[str, Any],
) -> dict[str, Any]:
    """Validate and apply one local annotation repair patch."""

    if repair["protocol_version"] != input_payload["protocol_version"]:
        raise ContractViolation("annotation repair protocol_version does not match input")
    if repair["base_annotation_digest"] != annotation_digest(base_annotation):
        raise ContractViolation("annotation repair is based on a stale annotation")

    materials = _materials(input_payload)
    _validate_locations(repair["evidence"], materials, "annotation repair evidence")
    scope = repair["scope"]
    scope_module_ids = set(scope["module_ids"])
    scope_claim_ids = set(scope["claim_ids"])
    scope_requirement_ids = set(scope["requirement_ids"])
    scope_locations = scope["locations"]
    _unique(scope_module_ids, "annotation repair scope module IDs")
    _unique(scope_claim_ids, "annotation repair scope claim IDs")
    _unique(scope_requirement_ids, "annotation repair scope requirement IDs")
    _validate_locations(scope_locations, materials, "annotation repair scope")

    base_modules = {module["id"]: module for module in base_annotation["modules"]}
    base_claims = {claim["id"]: claim for claim in base_annotation["claims"]}
    base_requirements = {
        requirement["requirement_id"]: requirement
        for requirement in base_annotation["requirements"]
    }
    if not scope_requirement_ids <= set(base_requirements):
        raise ContractViolation("annotation repair scope references an unknown requirement")

    if repair["outcome"] == "unresolved":
        if not scope_module_ids <= set(base_modules):
            raise ContractViolation("unresolved annotation repair scope references an unknown module")
        if not scope_claim_ids <= set(base_claims):
            raise ContractViolation("unresolved annotation repair scope references an unknown claim")
        return copy.deepcopy(base_annotation)

    operations = repair["operations"]
    added_module_ids = {
        operation["module"]["id"]
        for operation in operations
        if operation["kind"] == "add_module"
    }
    added_claim_ids = {
        operation["claim"]["id"]
        for operation in operations
        if operation["kind"] == "add_claim"
    }
    if len(added_module_ids) != sum(
        operation["kind"] == "add_module" for operation in operations
    ):
        raise ContractViolation("annotation repair adds a module more than once")
    if len(added_claim_ids) != sum(
        operation["kind"] == "add_claim" for operation in operations
    ):
        raise ContractViolation("annotation repair adds a claim more than once")
    if added_claim_ids & set(base_claims):
        raise ContractViolation("annotation repair add_claim reuses an existing claim ID")
    if added_module_ids & set(base_modules):
        raise ContractViolation("annotation repair add_module reuses an existing module ID")
    if not scope_module_ids <= (set(base_modules) | added_module_ids):
        raise ContractViolation("annotation repair scope references an unknown module")
    if not scope_claim_ids <= (set(base_claims) | added_claim_ids):
        raise ContractViolation("annotation repair scope references an unknown claim")
    if not scope_requirement_ids <= set(base_requirements):
        raise ContractViolation("annotation repair scope references an unknown requirement")

    patched = copy.deepcopy(base_annotation)
    module_map = {module["id"]: module for module in patched["modules"]}
    claim_map = {claim["id"]: claim for claim in patched["claims"]}
    requirement_map = {
        requirement["requirement_id"]: requirement
        for requirement in patched["requirements"]
    }

    def require_module_scope(module_id: str, *, new: bool = False) -> None:
        if module_id in scope_module_ids:
            return
        if new and module_id in added_module_ids:
            return
        raise ContractViolation(f"annotation repair module is outside scope: {module_id}")

    def require_claim_scope(claim_id: str, *, new: bool = False) -> None:
        if claim_id in scope_claim_ids:
            return
        if new and claim_id in added_claim_ids:
            return
        raise ContractViolation(f"annotation repair claim is outside scope: {claim_id}")

    def require_requirement_scope(requirement_id: str) -> None:
        if requirement_id not in scope_requirement_ids:
            raise ContractViolation(
                f"annotation repair requirement is outside scope: {requirement_id}"
            )

    def require_local_locations(locations: list[dict[str, Any]], label: str) -> None:
        _validate_locations(locations, materials, label)
        if not _locations_hit_scope(locations, scope_locations):
            raise ContractViolation(f"{label} does not intersect repair scope")

    def module_locations(module: dict[str, Any]) -> list[dict[str, Any]]:
        return annotation_module_locations(base_annotation, module)

    def claim_locations(claim: dict[str, Any]) -> list[dict[str, Any]]:
        return annotation_claim_locations(base_annotation, claim)

    def dependency_pair(dependency: dict[str, Any]) -> tuple[str, str]:
        return dependency["from_claim_id"], dependency["to_claim_id"]

    def current_dependency_pairs() -> set[tuple[str, str]]:
        return {
            dependency_pair(dependency)
            for dependency in patched.get("dependencies", [])
        }

    def require_dependency_scope(dependency: dict[str, Any]) -> None:
        from_claim_id = dependency["from_claim_id"]
        to_claim_id = dependency["to_claim_id"]
        if not (
            from_claim_id in scope_claim_ids
            or to_claim_id in scope_claim_ids
            or from_claim_id in added_claim_ids
            or to_claim_id in added_claim_ids
        ):
            raise ContractViolation("annotation repair dependency has no scoped endpoint")

    for operation in operations:
        kind = operation["kind"]
        if kind == "add_module":
            module = copy.deepcopy(operation["module"])
            module_id = module["id"]
            require_module_scope(module_id, new=True)
            require_local_locations(module_locations(module), f"new module {module_id}")
            for claim_id in module["claim_ids"]:
                require_claim_scope(claim_id, new=claim_id in added_claim_ids)
            if module_id in module_map:
                raise ContractViolation(f"annotation repair module already exists: {module_id}")
            module_map[module_id] = module
            module_start = module_locations(module)[0]["ranges"][0][0]
            insert_at = next(
                (
                    index
                    for index, existing in enumerate(patched["modules"])
                    if module_locations(existing)[0]["ranges"][0][0] > module_start
                ),
                len(patched["modules"]),
            )
            patched["modules"].insert(insert_at, module)
        elif kind == "replace_module":
            module_id = operation["module_id"]
            module = copy.deepcopy(operation["module"])
            require_module_scope(module_id)
            if module["id"] != module_id or module_id not in module_map:
                raise ContractViolation(f"annotation repair cannot replace module: {module_id}")
            require_local_locations(module_locations(module), f"repaired module {module_id}")
            old_claim_ids = set(module_map[module_id]["claim_ids"])
            changed_claim_ids = old_claim_ids ^ set(module["claim_ids"])
            for claim_id in changed_claim_ids:
                require_claim_scope(claim_id, new=claim_id in added_claim_ids)
            module_map[module_id] = module
            for index, existing in enumerate(patched["modules"]):
                if existing["id"] == module_id:
                    patched["modules"][index] = module
                    break
        elif kind == "add_claim":
            claim = copy.deepcopy(operation["claim"])
            claim_id = claim["id"]
            require_claim_scope(claim_id, new=True)
            require_module_scope(
                claim["module_id"],
                new=claim["module_id"] in added_module_ids,
            )
            require_local_locations(claim_locations(claim), f"new claim {claim_id}")
            if claim_id in claim_map:
                raise ContractViolation(f"annotation repair claim already exists: {claim_id}")
            claim_map[claim_id] = claim
            patched["claims"].append(claim)
        elif kind == "replace_claim":
            claim_id = operation["claim_id"]
            claim = copy.deepcopy(operation["claim"])
            require_claim_scope(claim_id)
            if claim["id"] != claim_id or claim_id not in claim_map:
                raise ContractViolation(f"annotation repair cannot replace claim: {claim_id}")
            if claim["module_id"] != claim_map[claim_id]["module_id"]:
                raise ContractViolation("annotation repair cannot move a claim between modules")
            require_local_locations(claim_locations(claim), f"repaired claim {claim_id}")
            claim_map[claim_id] = claim
            for index, existing in enumerate(patched["claims"]):
                if existing["id"] == claim_id:
                    patched["claims"][index] = claim
                    break
        elif kind in {"add_dependency", "remove_dependency"}:
            dependency = copy.deepcopy(operation["dependency"])
            from_claim_id = dependency["from_claim_id"]
            to_claim_id = dependency["to_claim_id"]
            if from_claim_id not in claim_map and from_claim_id not in added_claim_ids:
                raise ContractViolation("annotation repair dependency references unknown source claim")
            if to_claim_id not in claim_map and to_claim_id not in added_claim_ids:
                raise ContractViolation("annotation repair dependency references unknown target claim")
            require_dependency_scope(dependency)
            pair = dependency_pair(dependency)
            pairs = current_dependency_pairs()
            if kind == "add_dependency":
                if pair in pairs:
                    raise ContractViolation("annotation repair adds an existing dependency")
                patched.setdefault("dependencies", []).append(dependency)
            else:
                if pair not in pairs:
                    raise ContractViolation("annotation repair removes a missing dependency")
                patched["dependencies"] = [
                    item for item in patched["dependencies"]
                    if dependency_pair(item) != pair
                ]
        elif kind == "replace_requirement":
            requirement_id = operation["requirement_id"]
            requirement = copy.deepcopy(operation["requirement"])
            require_requirement_scope(requirement_id)
            if (
                requirement["requirement_id"] != requirement_id
                or requirement_id not in requirement_map
            ):
                raise ContractViolation(
                    f"annotation repair cannot replace requirement: {requirement_id}"
                )
            old_requirement = requirement_map[requirement_id]
            changed_claim_ids = set(old_requirement["claim_ids"]) ^ set(requirement["claim_ids"])
            for claim_id in changed_claim_ids:
                require_claim_scope(claim_id, new=claim_id in added_claim_ids)
            if "evidence" in requirement:
                require_local_locations(
                    requirement["evidence"],
                    f"repaired requirement {requirement_id}",
                )
            requirement_map[requirement_id] = requirement
            for index, existing in enumerate(patched["requirements"]):
                if existing["requirement_id"] == requirement_id:
                    patched["requirements"][index] = requirement
                    break
        elif kind == "replace_target_path":
            new_path = list(operation["target_path_claim_ids"])
            for claim_id in new_path:
                if claim_id not in claim_map and claim_id not in added_claim_ids:
                    raise ContractViolation(
                        f"annotation repair target path references unknown claim: {claim_id}"
                    )
                require_claim_scope(claim_id, new=claim_id in added_claim_ids)
            base_target_modules = {
                base_claims[claim_id]["module_id"]
                for claim_id in base_annotation["target_path_claim_ids"]
            }
            path_claims = dict(claim_map)
            path_claims.update(
                {
                    operation["claim"]["id"]: operation["claim"]
                    for operation in operations
                    if operation["kind"] == "add_claim"
                }
            )
            path_modules = {
                path_claims[claim_id]["module_id"]
                for claim_id in new_path
            }
            if not path_modules <= (base_target_modules | added_module_ids):
                raise ContractViolation(
                    "annotation repair target path references an unscoped module"
                )
            patched["target_path_claim_ids"] = new_path
        elif kind == "add_covered_range":
            location = copy.deepcopy(operation["location"])
            require_local_locations([location], "added covered range")
            if not any(_location_equal(location, item) for item in patched["covered_ranges"]):
                patched["covered_ranges"].append(location)
        elif kind == "remove_unmapped_range":
            location = copy.deepcopy(operation["location"])
            require_local_locations([location], "removed unmapped range")
            if not any(_location_equal(location, item) for item in patched["unmapped_ranges"]):
                raise ContractViolation("annotation repair removes a range that is not unmapped")
            patched["unmapped_ranges"] = [
                item
                for item in patched["unmapped_ranges"]
                if not _location_equal(location, item)
            ]
        else:
            raise ContractViolation(f"unknown annotation repair operation: {kind}")

    if annotation_digest(patched) == annotation_digest(base_annotation):
        raise ContractViolation("annotation repair did not change the annotation")
    if patched["target_claim_id"] != base_annotation["target_claim_id"]:
        raise ContractViolation("annotation repair cannot replace the frozen target claim")
    patched = normalize_compact_annotation(
        patched,
        candidate_line_count=materials[input_payload["candidate"]["material_id"]][1],
    )
    validate_annotation(input_payload, patched)
    return patched


def validate_math_report(
    input_payload: dict[str, Any],
    annotation: dict[str, Any],
    report: dict[str, Any],
    *,
    expected_checker_kind: str,
    assigned_module_id: str | None = None,
) -> None:
    """Validate a mathematics report against the annotation scope."""

    if report["checker_kind"] != expected_checker_kind:
        raise ContractViolation(
            f"expected {expected_checker_kind} report, got {report['checker_kind']}"
        )
    materials = _materials(input_payload)
    claim_map = {claim["id"]: claim for claim in annotation["claims"]}
    module_map = {module["id"]: module for module in annotation["modules"]}
    requirement_ids = {requirement["id"] for requirement in input_payload["requirements"]}
    scope = report["scope"]
    scope_modules = _unique(scope["module_ids"], "math scope module IDs")
    scope_claims = _unique(scope["claim_ids"], "math scope claim IDs")
    if not scope_modules <= set(module_map):
        raise ContractViolation("math report scope references unknown module")
    if not scope_claims <= set(claim_map):
        raise ContractViolation("math report scope references unknown claim")
    if assigned_module_id is not None:
        if scope_modules != {assigned_module_id}:
            raise ContractViolation("local report must cover exactly its assigned module")
        expected_claims = set(module_map[assigned_module_id]["claim_ids"])
        if scope_claims != expected_claims:
            raise ContractViolation("local report claim scope does not match its assigned module")
    for location in scope["locations"]:
        _validate_locations([location], materials, "math report scope")

    observation_ids: set[str] = set()
    for observation in report["observations"]:
        if observation["id"] in observation_ids:
            raise ContractViolation(f"duplicate math observation ID: {observation['id']}")
        observation_ids.add(observation["id"])
        if observation["claim_id"] not in scope_claims:
            raise ContractViolation("math observation claim is outside report scope")
        if "affected_requirement_ids" not in observation:
            raise ContractViolation(
                f"math observation {observation['id']} must include affected_requirement_ids"
            )
        if not set(observation["affected_requirement_ids"]) <= requirement_ids:
            raise ContractViolation("math observation references unknown requirement")
        _validate_locations(observation["evidence"], materials, f"math observation {observation['id']}")
        if expected_checker_kind == "local":
            dimensions = observation.get("dimensions")
            required_dimensions = {"local_inference", "dependency_support", "conclusion_support"}
            if dimensions is None or set(dimensions) != required_dimensions:
                raise ContractViolation(
                    f"local observation {observation['id']} must include all three dimensions"
                )

    if expected_checker_kind == "decisive":
        assessment = report.get("decisive_assessment")
        if assessment is None:
            raise ContractViolation("decisive report has no decisive_assessment")
        affected_requirements = _unique(
            assessment["affected_requirement_ids"],
            "decisive affected requirement IDs",
        )
        if not affected_requirements <= requirement_ids:
            raise ContractViolation(
                "decisive assessment references an unknown affected requirement"
            )
        if assessment["verdict"] == "refuted" and assessment["substantive"] != "no":
            raise ContractViolation("a refuted concern must have substantive=no")
        _validate_locations(assessment["evidence"], materials, "decisive assessment")
        if report.get("independent_of_report_ids") and report["report_id"] in report["independent_of_report_ids"]:
            raise ContractViolation("decisive report cannot be independent of itself")


def validate_completeness_report(
    input_payload: dict[str, Any],
    annotation: dict[str, Any],
    report: dict[str, Any],
    assigned_requirement_ids: set[str],
) -> None:
    """Validate a completeness report and its requirement coverage."""

    if report["checker_kind"] != "completeness":
        raise ContractViolation("expected completeness report")
    materials = _materials(input_payload)
    claim_ids = {claim["id"] for claim in annotation["claims"]}
    scope_ids = _unique(report["scope"]["requirement_ids"], "completeness scope requirement IDs")
    if scope_ids != assigned_requirement_ids:
        raise ContractViolation("completeness report scope does not match assigned requirements")
    observed_ids: set[str] = set()
    for observation in report["observations"]:
        requirement_id = observation["requirement_id"]
        if requirement_id not in assigned_requirement_ids:
            raise ContractViolation("completeness observation is outside assigned scope")
        if requirement_id in observed_ids:
            raise ContractViolation(f"duplicate completeness observation: {requirement_id}")
        observed_ids.add(requirement_id)
        _validate_locations(observation["evidence"], materials, f"completeness {requirement_id}")
        if not set(observation["support_claim_ids"]) <= claim_ids:
            raise ContractViolation("completeness observation references unknown claim")
    if observed_ids != assigned_requirement_ids:
        raise ContractViolation("completeness report must observe every assigned requirement exactly once")
