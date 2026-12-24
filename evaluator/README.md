# FrontierOpt Eval

**v0.1.0 · Noncommercial source preview** &nbsp; | &nbsp; [简体中文](README.zh-CN.md) · [Scoring rules](docs/Policy.md) · [Input guide](docs/Inputs.md) · [License draft](LICENSE)

FrontierOpt Eval evaluates natural-language mathematical proofs. A judge reports its findings with source line numbers. The Python controller checks the evidence, requests independent review of mathematical concerns and computes the score from a fixed rubric.

The default policy is `whole-submission/v1`. One independently confirmed substantive mathematical error or essential proof gap anywhere in a submission gives zero, including in an optional example. The judge must evaluate the submitted proof with its original assumptions and witnesses.

Under `public-designated/v1`, pure reproduction can use only results explicitly listed for this task that were public before this edition was frozen. An empty list skips the check. Strength baselines alone cannot justify a reproduction zero. Later publication of a result does not change an earlier decision.

## Try a proof offline

Use Python 3.11 or newer on Linux or macOS. From the `evaluator/` directory, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
frontieropt-eval demo --run-dir runs/demo
frontieropt-eval validate-result runs/demo/evaluation_result.toml
frontieropt-eval report --result runs/demo/evaluation_result.toml
```

The demo runs locally without a Codex login or model calls. It replays [handwritten role reports](examples/quadratic/offline_reports.json) through the controller. The reports apply only to the bundled [proof](examples/quadratic/candidate.md). Use a new or empty directory for each demo.

The [example](examples/quadratic/problem.md) asks for a lower bound on $x^2-2x+2$. Completing the square proves a bound of 1, attained at $x=1$. The [reference](examples/quadratic/reference.md) proves only nonnegativity. The expected **3/3** is one base point plus one point each for positivity and sharpness. This checks the software path. It does not measure judge accuracy.

## Evaluate a submission with a live judge

**Live evaluation can incur fees.** It sends the task, submission and relevant evaluation material, including rubric and designated reference text, to the configured judge. Use only material you have permission to send. The default disables web search. Read [the data handling notes](docs/Inputs.md#what-a-run-keeps) before using confidential inputs.

The native backend needs the Codex CLI on your path and an existing login at `~/.codex/auth.json`. The pilot used Codex CLI 0.173.0 on macOS. Choose a model and effort available to your account. This command uses the pilot settings explicitly.

```bash
frontieropt-eval evaluate \
  --case examples/quadratic/evaluation_case.toml \
  --evaluation-id quadratic-live \
  --run-dir runs/quadratic-live \
  --model gpt-6.3-astra --reasoning-effort max
```

The live judge evaluates the proof independently of the demo reports. The CLI defaults to `gpt-6-astra` and `max` when the flags are omitted. To continue an interrupted evaluation, repeat the command with `--resume` and the same inputs. To start fresh, choose a new run directory.

## Read a result

| File | Contents |
| --- | --- |
| `evaluation_report.md` | Human-readable decision, evidence and awarded points |
| `evaluation_result.toml` | Machine-readable decision, gates, provenance and source hashes |
| `stages/` | Correctness, completeness, reproduction and rubric decisions |
| `evaluation_manifest.toml` | Exact task, role, model and implementation bindings |

A `scored` decision includes a numeric score. A `pending` decision omits it. Preserve the run and its bound source files at their original paths for validation. Scores depend on the task rubric. The software checks structured reports and source bindings. Mathematical judgments remain fallible.

## Work with your own tasks

- [Define a case and bind the source files](docs/Inputs.md).
- [See how a disputed example is reviewed](docs/Policy.md).
- Check a separate task index offline with [the task pack checker](scripts/check_task_bank.py).
- Inspect the [judge prompts](.codex/agents), [host workflows](.agents/skills) and [JSON schemas](schemas).
- For implementation details, see the [stage contracts in Chinese](docs/FULL_EVALUATION_CONTRACT.zh-CN.md).

Run the offline test suite from this checkout after installation.

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py'
```

## Scope and terms

The Python package includes the evaluator and a synthetic example. The [63 benchmark problems](../benchmark/README.md) live separately in this repository. Private submissions, judge logs and third-party texts are excluded. The [noncommercial source license draft](LICENSE) covers the evaluator materials. Commercial use requires separate permission.

The original [FrontierOpt](https://github.com/xinyuuu9/FrontierOpt) problem statements and public scoring criteria have their own [CC BY-NC 4.0 terms](https://github.com/xinyuuu9/FrontierOpt/blob/main/LICENSE). When reporting experiments, please identify both the evaluator revision and the task version, alongside the judge model and effort.
