# Running the evaluator on your own material

A task specifies the mathematical problem and the scoring policy. A case binds one submitted proof to one version of that task. Use UTF-8 for text and preserve the original line breaks. Evidence uses one-based inclusive line ranges.

## Try a new proof for the bundled task

From the checkout, copy the [example directory](../examples/quadratic) to a private location. Replace `candidate.md` and choose a fresh `submission_id` in `evaluation_case.toml`. You may omit `offline_reports.json` for live evaluation. The offline demo is deliberately fixed to the original inputs.

```bash
mkdir -p private
cp -R examples/quadratic private/trial
frontieropt-eval prepare --case private/trial/evaluation_case.toml \
  --evaluation-id trial --run-dir runs/preflight
```

`prepare` validates the case and creates a checkpoint without calling a model. For a live evaluation, use `evaluate` with the same case and a separate run directory. The live workflow uses the registered task and the candidate file. It does not load the demo reports.

## Define a task

| File | What to supply |
| --- | --- |
| [problem.md](../examples/quadratic/problem.md) | Problem, assumptions, mandatory deliverables and public scoring information |
| [rubric.md](../examples/quadratic/rubric.md) | Eligibility conditions, designated baselines, item criteria and exact points |
| [reference.md](../examples/quadratic/reference.md) | A local reference text you may share with the judge, when required |
| [evaluation_spec.toml](../examples/quadratic/evaluation_spec.toml) | Reviewed task ID, version, paths, hashes, requirement IDs, gates, comparison targets and score tiers |
| [scoring_policy.toml](../examples/quadratic/scoring_policy.toml) | Rubric hash, base, maximum, item IDs and reproduction gate. Keep it beside the spec. |
| [evaluation_case.toml](../examples/quadratic/evaluation_case.toml) | Task and submission IDs, candidate path, spec path and exact spec hash |

Resolve case paths relative to the case file and source paths relative to the specification. Use unique IDs. Put unconditional mandatory requirement IDs in `completion.all_of` and supply explicit conditions for conditional requirements. Keep `any_of_groups` empty in this version. Draft specs require the explicit `--allow-draft` flag. Freeze reviewed inputs before comparing submissions.

Compute each SHA-256 from the actual file bytes. For example, in the task directory run

```bash
python -c "import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())" rubric.md
```

For a reproduction target, register the exact public edition and its file under `references`. Include its SHA-256, `public_at_freeze = true`, a nonempty `public_sources` list of publication records and `"reproduction"` in `roles`. Reviewers must verify publication and version before freezing. Validation checks the recorded designation and file digest and does not discover publication dates. An internal comparison may be specified in the rubric. Leave `reproduction_targets = []` when no eligible public result was designated.

After an intentional revision, update the source or reference hashes in the specification, the rubric hash in the scoring policy and finally the spec hash in each new case. Keep the previous sources for historical runs. Editing a proof creates a new evaluation even if the problem is unchanged.

For an existing task pack, check that the task, rubric and specification agree on [whole-submission correctness](Policy.md). A legacy exemption that would allow an unrelated substantive mathematical error is superseded by this version's controller instruction. Keep the original task scope and point tiers. An input hash check establishes identity, not agreement about mathematical meaning.

From a checkout with the evaluator installed, run the optional structural check on your own local index.

```bash
python scripts/check_task_bank.py /path/to/evaluation_specs/current.toml
```

The index contains a `[[tasks]]` entry per task, with `task_id`, `path` and `sha256`. This check reads the task and reference files locally. It validates registered hashes, scoring tiers and reference availability without running a judge. It cannot resolve conflicting rubric prose.

## What a run keeps

The backend reads the local Codex login. A live run creates a dedicated Codex home under the run directory with a symbolic link to the login file. It can retain proof text, references, judge prompts, model responses, local paths, diagnostic logs and binding files. Use a private directory. Do not publish a run directory or create an archive that follows those links.

The controller sends role-specific views of the task and submission to the chosen judge. Reproduction and strength checks may include full designated references. The standard runner uses read-only mode and disables web search, plugins and recursive delegation. Use only trusted case files and runner binaries. The read-only setting does not guarantee confidentiality.

## Recovery and validation

- Resume an interrupted evaluation with the original `evaluate` command and `--resume`. Changed inputs or role prompts require a fresh directory.
- If a source remains unresolved, `--resume --web-search live` explicitly permits online lookup. Recheck source-sharing permissions first.
- `frontieropt-eval validate-result PATH/evaluation_result.toml` checks the final result against bound source files. Paths in completed snapshots are absolute.
- `frontieropt-eval report --result PATH/evaluation_result.toml` prints a verified report without model calls. The report currently uses Chinese section headings.
- For a batch, first complete a real smoke case under `ROOT/runs/CASE_ID` with matching model, effort and execution settings. The manifest binds each case and candidate digest. A scripted example cannot serve as the live judge smoke run. See the [batch controller](../src/frontieropt_eval/batch.py).
