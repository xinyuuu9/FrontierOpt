"""Deterministic aggregation for the pure-reproduction stage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


CHECK_PROTOCOL = "frontieropt-reproduction-check/v1"
RESULT_PROTOCOL = "frontieropt-pure-reproduction/v1"
STRATEGY = "strict_substantive_match"
COMPARISON_DIMENSIONS = (
    "problem_scope",
    "assumptions",
    "algorithm_or_protocol",
    "conclusion",
    "parameters_and_quantifiers",
    "resource_model",
)


@dataclass(frozen=True)
class ReproductionRunConfig:
    checker_seconds: int = 0
    max_parallel_references: int = 4
    gate_id: str = "G3"

    def __post_init__(self) -> None:
        if self.checker_seconds < 0 or self.max_parallel_references <= 0:
            raise ValueError("reproduction deadline must be nonnegative and parallelism positive")
        if not self.gate_id.strip():
            raise ValueError("reproduction gate_id must not be empty")


def derive_target_status(observation: dict[str, Any]) -> str:
    """Apply the approved strict match rule to a validated observation."""

    if observation["applicability"] == "not_applicable":
        return "not_applicable"
    if observation["applicability"] == "uncertain":
        return "pending"
    if observation["candidate_presence"] == "absent":
        return "not_matched"
    dimensions = observation["dimensions"]
    if (
        any(dimensions[key] == "different" for key in COMPARISON_DIMENSIONS)
        or dimensions["additional_contribution"] == "substantive"
    ):
        return "not_matched"
    if (
        observation["candidate_presence"] == "uncertain"
        or any(dimensions[key] != "same" for key in COMPARISON_DIMENSIONS)
        or dimensions["additional_contribution"] != "none"
    ):
        return "pending"
    return "matched"


def derive_reproduction_decision(
    targets: list[dict[str, Any]],
    additional_contributions: list[dict[str, Any]],
    *,
    gate_id: str,
    core_passed: bool = True,
    open_math: bool = False,
) -> dict[str, str]:
    """Derive this stage's gate only; do not change the core decision."""

    if not core_passed:
        return {
            "pure_reproduction": "pending",
            "gate_id": gate_id,
            "gate_status": "not_run",
            "zero_eligible": "pending",
            "basis": "reproduction was not run because the core result did not pass",
        }
    statuses = {target["status"] for target in targets}
    extras = {item["status"] for item in additional_contributions}
    if "not_matched" in statuses or "substantive" in extras:
        pure, gate, zero = "no", "pass", "not_eligible"
        basis = "a designated target differs or a substantive additional result is evidenced"
    elif (
        statuses & {"pending", "not_run"}
        or extras & {"uncertain", "not_assessed"}
        or (targets and not additional_contributions)
    ):
        pure, gate, zero = "pending", "pending", "pending"
        basis = "a required comparison or the additional-result scan remains unresolved"
    elif not targets or statuses == {"not_applicable"}:
        pure, gate, zero = "not_applicable", "pass", "not_eligible"
        basis = "there are no applicable designated reproduction targets"
    else:
        pure, gate, zero = "yes", "fail", "eligible"
        basis = "all applicable targets match in substance and no additional result was found"
    if open_math and zero != "eligible":
        gate, zero = "pending", "pending"
        basis = "independent confirmation of a new mathematical concern is required"
    return {
        "pure_reproduction": pure,
        "gate_id": gate_id,
        "gate_status": gate,
        "zero_eligible": zero,
        "basis": basis,
    }


def unreviewed_target(target: dict[str, Any], *, status: str, basis: str) -> dict[str, Any]:
    """Record an unrun or technically unresolved target without an agent report."""

    return {
        "target_id": target["id"],
        "reference_id": target["reference_id"],
        "status": status,
        "applicability": (
            "uncertain" if target.get("applicability") == "conditional" else "applicable"
        ),
        "candidate_presence": "uncertain",
        "candidate_claim_ids": [],
        "candidate_evidence": [],
        "reference_evidence": [],
        "dimensions": {
            **{key: "not_assessed" for key in COMPARISON_DIMENSIONS},
            "additional_contribution": "not_assessed",
        },
        "basis": basis,
        "checked_by": [],
    }
