# FrontierOpt

FrontierOpt publishes **63 research problems in optimization theory**. Each statement includes public scoring criteria on a 100-point scale. All **52 problems drawn from papers** include grading rubrics, evaluation specifications, scoring policies and reference lists. For the 11 problems from internal research projects, only the statements and their public criteria are available. See [what is available for each problem](benchmark/README.md#problems).

[Problem index](benchmark/README.md) · [Scoring policy](evaluator/docs/Policy.md) · [Evaluator](evaluator/README.md) · [Historical results](results/README.md) · [简体中文](README.zh-CN.md)

## Which version am I reading?

| Edition | Correctness rule | Results |
| --- | --- | --- |
| Current · `whole-submission/v1` | One independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives zero. | [52 published specifications](benchmark/current.toml). No leaderboard has been computed for this edition. |
| R1 · 9 December 2026 | The historical judge applied the required-conclusion rule. | [504 published scores](results.json) across eight configurations, including three non-submissions. [Version bindings](results/r1-versions.csv) |

Both editions use **Q01–Q63** and display scores out of **100**. The [ID map](task-ids.csv) translates previous IDs. For instance, previous Q25 is now Q22. The historical scores are unchanged.

## What can earn credit?

A correct upper bound with an omitted optional lower bound can earn credit. A purported proof of that lower bound with a confirmed substantive mathematical error gives **zero for the entire submission**, even if the upper bound stands on its own. A uniquely correctable local typo that leaves the argument intact is harmless. Reviewers may verify calculations. They cannot introduce a new assumption, replace a witness or supply an essential missing argument.

Missing mandatory work and pure reproduction of the designated results also give zero. Under `public-designated/v1`, pure reproduction can use only results explicitly listed for this task that were public before this edition was frozen. An empty list skips the check. Strength baselines alone cannot justify a reproduction zero. Later publication of a result does not change an earlier decision. Incomplete verification leaves the decision pending unless a zero condition is already established. Eligible submissions earn 10 base points plus the registered item scores. The sum is capped by the item weights at 100. Add fractional tiers before rounding.

## Start locally

Use Python 3.11 or later on Linux or macOS. From the repository root, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./evaluator
python scripts/verify_release.py
frontieropt-eval demo --run-dir runs/demo
frontieropt-eval validate-result runs/demo/evaluation_result.toml
```

The verifier checks IDs, source bindings, scoring tiers, aggregation and the historical snapshot. The offline demo uses a separate 3-point synthetic example and makes no model calls. [Run the full evaluator tests](evaluator/README.md) from `evaluator/`.

To preview the site locally, run `python3 -m http.server 8000 --bind 127.0.0.1` at the repository root and open [the overview](http://127.0.0.1:8000/). The [original site snapshot](http://127.0.0.1:8000/results/2026-12-09/index.html#/protocol) uses its own catalog and protocol. Old `#/tasks/` links retain the previous numbering. New `#/problems/` links use the public IDs.

## Run a benchmark problem

Give the solver **only** the corresponding `problem.md` in an isolated workspace. Published judge files can reveal baselines and proof details. Keep them out of the solver's context, tools and retrieval index.

[Prepare a private task pack](benchmark/README.md#prepare-a-private-task-pack) using the [reference downloader](scripts/references/README.md). The 52 specifications contain 86 registrations for 59 distinct texts. The downloader uses versioned TeX when this matches the evaluated text. It checks both the source and final text hashes. No third-party papers are included.

In release testing, public downloads reproduced 57 texts covering **50 complete tasks**. Running all 52 requires [two additional files for Q20 and Q27](scripts/references/README.md#q20-and-q27). Supply authorized copies of the registered journal PDFs or the matching extracted texts. The [live evaluation guide](evaluator/README.md#evaluate-a-submission-with-a-live-judge) explains the data sent to the judge and possible fees.

## Reporting and reuse

Report the repository revision, task ID, specification digest, scoring policy, judge model and effort, search setting and any unresolved cases. Distinguish R1 from the current edition when comparing results. The [archive](results/README.md) describes the three reviewed entries.

Original statements and public scoring criteria use [CC BY-NC 4.0](LICENSE). The evaluator and scripts use a [noncommercial source license draft](evaluator/LICENSE). See [scope and attribution](LICENSING.md).
