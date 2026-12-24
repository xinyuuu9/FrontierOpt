---
name: evaluate-pure-reproduction
description: Run or inspect FrontierOpt pure-reproduction checks from an existing correctness/completeness snapshot and a task spec.
---

# Evaluate pure reproduction

Only frozen public results explicitly registered for reproduction can cover a submission. Do not use strength-only baselines as evidence. If there are no targets after core eligibility, record `not_needed` and run no checker.

Use the existing `evaluation_case.toml`, its `evaluation_spec.toml`, and a finalized
`correctness_completeness.toml`. Reuse the candidate and core annotation.
The stage contract is [PURE_REPRODUCTION_CONTRACT.zh-CN.md](../../../docs/PURE_REPRODUCTION_CONTRACT.zh-CN.md).

For an authorized real run, execute the repository CLI:

```bash
PYTHONPATH=src .venv/bin/python -m frontieropt_eval reproduce \
  --case /absolute/path/evaluation_case.toml \
  --core-result /absolute/path/correctness_completeness.toml \
  --run-dir /absolute/path/reproduction-run \
  --evaluation-id reproduction-example \
  --model YOUR_EVALUATOR_MODEL
```

Use `--allow-draft` only for an explicitly authorized draft-spec experiment.
`--codex-binary` selects a local executable. The CLI isolates Codex configuration
and disables web search, plugins/apps, and recursive delegation.
Python callers can inject an existing `AgentRunner` into `CoreController.run_reproduction`.

- The controller requires core math/completion pass before invoking a checker.
- Each reference is checked once for all assigned targets. The same call scans
  the whole candidate for additional substantive results outside the designated set.
- The current strict policy treats a missing or substantively different target as
  not_matched. Renaming and mathematically equivalent exposition can still match.
- Only explicit conditional targets can be not_applicable; uncertainty remains pending.
- Send a new mathematical concern to the controller in `review_requests`
  with original candidate locations. A mismatch with a reference alone
  is not a mathematical error. Keep the concern separate from coverage.
- Agents return observations. The host derives target status, G3 gate and this
  stage's zero eligibility; it does not calculate a final score.

Inspect `pure_reproduction.toml` and its exact candidate/reference evidence.
`pure_reproduction=yes` fails the reproduction gate, `no` passes it, and pending
leaves the gate unresolved. These fields do not overwrite the core result.

An interrupted run can resume with the same command and input hashes, reusing
validated reference reports. A finalized result is immutable: use a new run
directory for reassessment, including a finalized pending result.
Do not regenerate the submission, rerun core checks, freeze the spec or start
strength evaluation unless those actions are included in the user's request.
