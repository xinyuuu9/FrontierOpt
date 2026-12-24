"""Verify a separately supplied FrontierOpt index offline, without copying task material."""
from __future__ import annotations

import argparse
import tomllib
from pathlib import Path

from frontieropt_eval.final_scoring import load_scoring_policy
from frontieropt_eval.task_spec import TaskSpec, TaskSpecError


def check_bank(index: Path) -> tuple[int, int]:
    tasks = tomllib.loads(index.read_text(encoding="utf-8"))["tasks"]
    if not tasks:
        raise TaskSpecError("The task index is empty")
    seen = set()
    references = 0
    for row in tasks:
        spec = TaskSpec.load(index.parent / row["path"])
        if spec.task_id != row["task_id"] or spec.sha256 != row["sha256"]:
            raise TaskSpecError(f"Index binding mismatch for {row['task_id']}")
        if spec.task_id in seen:
            raise TaskSpecError(f"Duplicate task ID {spec.task_id}")
        seen.add(spec.task_id)
        if spec.completion.get("any_of_groups"):
            raise TaskSpecError(f"Unsupported completion groups in {spec.task_id}")
        _, policy = load_scoring_policy(spec)
        tiers = {item["id"]: item["allowed_scores"] for item in spec.strength_view()}
        for item_id in policy.get("comparison_item_ids", []):
            neutral = policy["neutral_points"][item_id]
            if neutral not in tiers[item_id] or any(0 < x < neutral for x in tiers[item_id]):
                raise TaskSpecError(f"Invalid comparison tiers in {spec.task_id}/{item_id}")
        for ref in spec.references:
            if ref.get("path"):
                spec.reference_material(ref["id"])
                references += 1
    return len(seen), references


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, help="Path to the task pack's current.toml")
    try:
        count, references = check_bank(parser.parse_args().index)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Task check failed. {error}\n")
    print(f"Verified {count} task bindings and {references} reference files.")
    print("Check natural-language grading rules separately.")
