# FrontierOpt

A research benchmark for AI in optimization theory with 63 public problems and their scoring criteria.

Read the [project overview](https://xinyuuu9.github.io/FrontierOpt/), [browse the problems](https://xinyuuu9.github.io/FrontierOpt/#/problems), or compare eight model configurations on the [full benchmark leaderboard](https://xinyuuu9.github.io/FrontierOpt/#/leaderboard).

[Figure 1](https://xinyuuu9.github.io/FrontierOpt/#/overview?figure=1) follows a decentralized optimization problem from construction to grading. [Figure 2](https://xinyuuu9.github.io/FrontierOpt/#/overview?figure=2) breaks down the 63 problems by primary research area, research task and source. Both figures are available as full-size PDFs from the overview.

## Problem IDs

The paper, catalog and [scores](results.json) use consecutive IDs from Q01 to Q63. The [ID table](task-ids.csv) matches each previous ID to its current ID and problem title. The problems, scoring criteria and scores are unchanged.

Older links under `#/tasks/` still open the same problems. New links use `#/problems/`. For example, [previous Q49](https://xinyuuu9.github.io/FrontierOpt/#/tasks/Q49) and [current Q42](https://xinyuuu9.github.io/FrontierOpt/#/problems/Q42) both open the entropy geometry problem. When comparing against the [earlier score file](https://github.com/xinyuuu9/FrontierOpt/blob/de9a61807537a3a541651a226d5bf6a4bc216bf5/results.json), use the ID table to match rows.

## Evaluation results

The 9 December 2026 scorecard records all 504 official scores. After review at 20:31 (UTC+8), GPT-6.2-astra and GPT-6.2-sol each scored 95/100 on Q22, and GPT-6.2-astra scored 76⅔/100 on Q60. The judge graded 501 submissions. DeepSeek-V4.1-Flash-1017 received zero for non-submission on Q52, and Intern-S2 received zero for non-submission on Q35 and Q53. Each model’s mean covers all 63 problems.

The [public results file](results.json) gives the release cutoff, model settings, and a score out of 100 for each model and problem. A numeric zero counts in the mean. The `non_submissions` list identifies zeros explicitly recorded for missing final answers. Earlier snapshots used `null` for unresolved decisions and excluded those entries from the mean. The [scoring protocol](https://xinyuuu9.github.io/FrontierOpt/#/protocol) explains the proof checks, baseline comparisons, and ranking. Public rubrics and results use the same 100-point scale.

## Paper and citation

The accompanying FrontierOpt paper is not yet publicly available. If you report results on FrontierOpt, please cite this repository and include the commit you evaluated.

## Reusing problems and scoring criteria

The original FrontierOpt problem statements and public scoring criteria are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). You may copy, redistribute, translate, and otherwise adapt them for noncommercial purposes. When sharing them, credit The FrontierOpt authors, keep the copyright notice, link to the source and license, and indicate any changes.

**Example attribution for a translation**

> Translated into Chinese from [FrontierOpt Q01](https://xinyuuu9.github.io/FrontierOpt/#/problems/Q01), © 2026 The FrontierOpt authors, licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

See the [full license](LICENSE) for the terms covering these materials. For commercial permissions or permission to reuse the website code, [contact the maintainers](https://github.com/xinyuuu9/FrontierOpt/issues).
