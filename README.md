# FrontierOpt

A research benchmark for AI in optimization theory with 63 public problems and their scoring criteria.

Read the [project overview](https://xinyuuu9.github.io/FrontierOpt/), [browse the problems](https://xinyuuu9.github.io/FrontierOpt/#/tasks), or compare eight model configurations on the [full benchmark leaderboard](https://xinyuuu9.github.io/FrontierOpt/#/leaderboard).

[Figure 1](https://xinyuuu9.github.io/FrontierOpt/#/overview?figure=1) follows a decentralized optimization problem from construction to grading. [Figure 2](https://xinyuuu9.github.io/FrontierOpt/#/overview?figure=2) breaks down the 63 problems by primary research area, research task and source. Both figures are available as full-size PDFs from the overview.

## Evaluation results

The 9 December 2026 release (05:31 UTC+8) records 499 official scores across 504 model–problem pairs. Of 501 submitted answers, 496 received a numeric grade and five decisions remain unresolved. Three non-submissions received zero and are included in the 499 scores.

The [public results file](results.json) gives the release cutoff, model settings, and a score out of 100 for each model and problem. A numeric zero counts in the mean. The `non_submissions` list identifies zeros explicitly recorded for missing final answers. A `null` score marks an unresolved decision and is excluded from the mean. The [scoring protocol](https://xinyuuu9.github.io/FrontierOpt/#/protocol) explains the proof checks, baseline comparisons, and ranking. Public rubrics and results use the same 100-point scale.

## Paper and citation

The accompanying FrontierOpt paper is not yet publicly available. If you report results on FrontierOpt, please cite this repository and include the commit you evaluated.

## Reusing problems and scoring criteria

The original FrontierOpt problem statements and public scoring criteria are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). You may copy, redistribute, translate, and otherwise adapt them for noncommercial purposes. When sharing them, credit The FrontierOpt authors, keep the copyright notice, link to the source and license, and indicate any changes.

**Example attribution for a translation**

> Translated into Chinese from [FrontierOpt Q01](https://xinyuuu9.github.io/FrontierOpt/#/tasks/Q01), © 2026 The FrontierOpt authors, licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

See the [full license](LICENSE) for the terms covering these materials. For commercial permissions or permission to reuse the website code, [contact the maintainers](https://github.com/xinyuuu9/FrontierOpt/issues).
