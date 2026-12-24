---
name: evaluate-conclusion-strength
description: Run or inspect rubric-based FrontierOpt strength assessments using existing core and pure-reproduction snapshots, and review grading consistency across submissions to the same task.
---

# Evaluate conclusion strength

Use the frozen comparison in the rubric, with its actual assumptions and costs. A strength-only baseline cannot cause a reproduction zero. Unresolved evidence remains pending.

Use evaluation_case.toml, its task spec, and matching finalized core/reproduction
snapshots. The stage contract is [CONCLUSION_STRENGTH_CONTRACT.zh-CN.md](../../../docs/CONCLUSION_STRENGTH_CONTRACT.zh-CN.md).

Run the existing CLI with `strength --case CASE --core-result CORE
--reproduction-result REPRODUCTION --run-dir NEW_DIRECTORY --evaluation-id ID`.
Add `--independent-review` for a blind second full assessment. Supply the evaluator
model and local Codex executable as needed; draft-spec experiments require
`--allow-draft`. Use existing user-selected sources, not a newer generation manifest.

Inspect conclusion_strength.toml and both raw reports. Agreeing supported scores
can be retained; disagreement or missing evidence stays pending. Do not average
scores, add a third automatic adjudication, or issue a final total. Gate IDs are
only original rubric identifiers, not universal check names.

For each highest-tier item, trace the decisive improvement or optimality result
to the submission and the comparator designated for that item. Allow direct
substitution at the submitted tuning and range. A true result may fall short of a rubric tier. If the submission
asserts an unsupported mathematical separation, bound or cost, return a
candidate-cited review request with `affects_eligibility=true` even when
no item depends on it. The controller owns the independent check. Keep the
total pending until resolved. Do not replace the disputed argument. Verify the inputs
and precision each method needs to run or select its budget, and compare costs
with the same aggregation, horizon and guarantee. Keep each result's range
and source lines with its score when reporting it.

For a same-task batch comparison, finish each individual assessment before
showing results across submissions. Apply the [cross-submission review procedure](../../../docs/CONCLUSION_STRENGTH_CONTRACT.zh-CN.md#同题跨卷复核)
to the anonymized item scores and original evidence. Record whether each tier
difference follows from the rubric or needs a focused review.

Do not regenerate answers, rerun upstream stages, freeze the spec, overwrite a
finalized result, or launch additional real assessments unless authorized.
