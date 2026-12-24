---
name: evaluate-correctness-completeness
description: Run or inspect the correctness/completeness core evaluator.
---

# Run the core evaluator

This skill describes the repeatable user workflow. The Python controller owns
state, scope, budgets, early stopping, schema validation, and snapshots.

## Prepare an input

1. Load the task's canonical `evaluation_spec.toml` and a submission-specific
   `evaluation_case.toml`.
2. Let `TaskSpec` and `EvaluationCase` validate the source hashes and build the
   controller's in-memory task view.
3. Run the controller preparation command and inspect `run_state.toml` before
   any agent stage is enabled.

## Execute the core slice

- Use `CoreController.run_core(task_spec, evaluation_case)` with an explicitly
  injected `AgentRunner`.
- The repository's default runner is unavailable and must not be treated as a result.
- The offline `ScriptedAgentRunner` is only for fixed-case calibration and tests.
- Keep reproduction, conclusion-strength, and final-score stages out of this run.

## Core result rules

- `math_status` and `completion_status` are independent fields.
- `zero_eligible` is `eligible | not_eligible | pending`.
- Inspect the entire submitted argument. The target path only sets the order.
- Resolve every material concern, including an optional claim with no affected
  requirement. Independent confirmation of one substantive mathematical error
  or essential proof gap suffices for a total of zero. A second valid proof
  does not cancel the error. Record a concrete witness and original lines.
- Leave unreviewed claims and unresolved evidence pending unless a separate
  zero condition is already confirmed. Allow routine derivations and harmless
  slips uniquely supported by the original text. Do not repair the proof.
- A confirmed missing applicable mandatory requirement stops remaining completeness checks.
- Unchecked requirements are `not_run` and appear in the cancelled scope.

## Recovery and review

- Resume only under the same policy and input hashes. Use a new directory
  for a strict reassessment of an older run. Never rewrite frozen decisions.
- Check external mathematical assertions even outside the target path.
  Missing version metadata alone is advisory. Recover missing mathematical
  evidence for the affected modules. Resolve separate gaps independently.
- Validate every agent report against its schema before controller use.
- Treat annotation modules as ordered, non-overlapping candidate proof blocks. Each module has one continuous primary range, while claims inside a module may share evidence ranges.
- When a module report contains `issue_type=annotation_gap`, let the controller invoke
  `annotation_repair` with the bounded scope and recheck only the affected module once.
- Treat an unresolved repair as `pending_math`, and never silently replace the frozen target claim.
- Read `correctness_completeness.toml` only after the controller finalizes it.
- Do not treat a model's free-text score as an authoritative result.
