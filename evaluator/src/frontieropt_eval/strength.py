"""Strength assessments and evidence-preserving consensus."""

from __future__ import annotations

import copy
import json
import math
from dataclasses import dataclass
from typing import Any

CHECK_PROTOCOL = "frontieropt-strength-check/v1"
RESULT_PROTOCOL = "frontieropt-conclusion-strength/v1"


def apply_human_review(source: dict, review: dict, items: list[dict]) -> dict:
    """Resolve explicit scoring disagreements; preserve all model observations."""
    if "human_review" in source:
        raise ValueError("human review must start from an original model snapshot")
    if (source["task_validity"]["status"] not in {"pass", "not_applicable"}
            or source["decision"]["zero_eligible"] != "not_eligible"
            or source["review_requests"]
            or any(a["status"] != "completed" for a in source["assessments"])
            or any(p["code"] != "pending_item" for p in source["pending_reasons"])):
        raise ValueError("human scoring review cannot clear eligibility, mathematical or technical uncertainty")
    if not review["reviewer"].strip() or not review["authorization"].strip():
        raise ValueError("human review needs an identified reviewer and explicit authorization")
    decisions = {d["item_id"]: d for d in review["decisions"]}
    if not decisions or len(decisions) != len(review["decisions"]):
        raise ValueError("human review item IDs must be nonempty and unique")
    allowed = {i["id"]: i["allowed_scores"] for i in items}
    result = copy.deepcopy(source)
    by_id = {i["item_id"]: i for i in result["items"]}
    for item_id, decision in decisions.items():
        item = by_id.get(item_id)
        proposals = item["proposals"] if item else []
        if (not item or item["status"] != "pending"
                or {p["assessment_kind"] for p in proposals} != set(source["assessment_kinds"])
                or not all(p["status"] == "scored" and "score" in p for p in proposals)
                or len({p["score"] for p in proposals}) < 2):
            raise ValueError("human review can resolve only an explicit model scoring disagreement")
        score = decision["score"]
        if (type(score) not in {int, float} or not math.isfinite(score)
                or score not in allowed.get(item_id, [])):
            raise ValueError("human review score is outside this item's allowed scores")
        if not decision["basis"].strip():
            raise ValueError("human review needs a reason for each decision")
        item.update(status="scored", score=score, basis=decision["basis"])
        item["checked_by"].append(f"human:{review['reviewer']}")
    remaining = []
    for reason in result["pending_reasons"]:
        unresolved = [i for i in reason["item_ids"] if i not in decisions]
        if unresolved or not reason["item_ids"]:
            remaining.append({**reason, "item_ids": unresolved})
    result["pending_reasons"] = remaining
    completed = not remaining and all(i["status"] == "scored" for i in result["items"])
    result["decision"].update(strength_status="completed" if completed else "pending",
                              basis="model assessments with explicit human adjudication of scoring disagreements")
    result["artifact_version"] += 1
    result["supersedes"] = review["source_path"]
    result["human_review"] = copy.deepcopy(review)
    result["generated_at"] = review["reviewed_at"]
    result["execution"].update(stage="completed" if completed else "pending",
                               stop_reason="human_review", checker_calls=0,
                               reused_reports=len(source["assessments"]), elapsed_seconds=0)
    return result


@dataclass(frozen=True)
class StrengthRunConfig:
    checker_seconds: int = 0
    independent_review: bool = False

    def __post_init__(self) -> None:
        if self.checker_seconds < 0:
            raise ValueError("strength deadline must be nonnegative; 0 means no timeout")

    @property
    def assessment_kinds(self) -> list[str]:
        return ["primary", "independent"] if self.independent_review else ["primary"]


def _union(values: list[Any]) -> list[Any]:
    result, seen = [], set()
    for value in values:
        key = json.dumps(value, sort_keys=True)
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def combine_assessments(
    items: list[dict[str, Any]],
    reports: list[dict[str, Any]],
    expected_kinds: list[str],
    *,
    upstream_passed: bool,
) -> dict[str, Any]:
    """Agree on supported proposals; never average or invent missing scores."""
    by_kind = {report["assessment_kind"]: report for report in reports}
    complete = set(by_kind) == set(expected_kinds)
    reports = [by_kind[kind] for kind in expected_kinds if kind in by_kind]
    validity_observations = [report["task_validity"] for report in reports]
    statuses = {item["status"] for item in validity_observations}
    if not upstream_passed:
        validity_status, validity_basis = "not_run", "upstream checks did not pass"
    elif not complete:
        validity_status, validity_basis = "pending", "a required assessment is unavailable"
    elif len(statuses) != 1:
        validity_status, validity_basis = "pending", "task-validity assessments disagree"
    else:
        validity_status = next(iter(statuses))
        validity_basis = validity_observations[0]["basis"]
    validity = {
        "status": validity_status,
        "source_gate_ids": _union([g for v in validity_observations for g in v["source_gate_ids"]]),
        "basis": validity_basis,
        "evidence": _union([e for v in validity_observations for e in v["evidence"]]),
        "checked_by": [report["report_id"] for report in reports],
    }
    requests = [
        {**request, "report_id": report["report_id"]}
        for report in reports for request in report["review_requests"]
    ]
    blocked_items = {item_id for request in requests for item_id in request["affected_item_ids"]}
    item_results, pending = [], []
    if validity_status == "pending":
        pending.append({"code": "pending_task_validity", "item_ids": [], "basis": validity_basis})
    if any(request["affects_eligibility"] for request in requests):
        pending.append({"code": "pending_eligibility_review", "item_ids": [],
                        "basis": "a mathematical concern may affect scoring eligibility"})
    for item in items:
        observations = [
            (report, observation) for report in reports for observation in report["items"]
            if observation["item_id"] == item["id"]
        ]
        proposals = []
        for report, observation in observations:
            proposal = {"assessment_kind": report["assessment_kind"], "report_id": report["report_id"],
                        "status": observation["status"]}
            if observation["score"] is not None:
                proposal["score"] = observation["score"]
            proposals.append(proposal)
        result = {
            "item_id": item["id"], "status": "not_run",
            "claim_ids": _union([c for _, o in observations for c in o["claim_ids"]]),
            "issue_ids": _union([i for _, o in observations for i in o["issue_ids"]]),
            "comparison_scope": observations[0][1]["comparison_scope"] if observations else "",
            "evidence": _union([e for _, o in observations for e in o["evidence"]]),
            "basis": "task validity or upstream eligibility was not established",
            "checked_by": [report["report_id"] for report, _ in observations],
            "proposals": proposals,
        }
        if validity_status in {"pass", "not_applicable"}:
            supported = (
                len(observations) == len(expected_kinds)
                and all(o["status"] == "scored" for _, o in observations)
                and len({o["score"] for _, o in observations}) == 1
                and item["id"] not in blocked_items
            )
            if supported:
                result.update(status="scored", score=observations[0][1]["score"],
                              basis=observations[0][1]["basis"])
            else:
                reason = (
                    "a targeted mathematical review is required" if item["id"] in blocked_items
                    else "assessment scores or evidence remain unresolved; see proposals and reports"
                )
                result.update(status="pending", basis=reason)
                pending.append({"code": "pending_item", "item_ids": [item["id"]], "basis": reason})
        item_results.append(result)
    if validity_status in {"fail", "not_run"}:
        status = "not_run"
    elif validity_status == "pending" or pending:
        status = "pending"
    else:
        status = "completed"
    zero = (
        "eligible" if validity_status == "fail" else "not_eligible"
        if validity_status in {"pass", "not_applicable"} else "pending"
    )
    return {
        "task_validity": validity, "items": item_results, "review_requests": requests,
        "decision": {"strength_status": status, "zero_eligible": zero,
                     "basis": "task-validity eligibility and independently supported item scores"},
        "pending_reasons": pending,
    }
