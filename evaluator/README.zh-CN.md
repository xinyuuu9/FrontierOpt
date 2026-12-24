# FrontierOpt 评测器

**v0.1.0 · 非商业源码预览版**　[English](README.md) · [许可草案](LICENSE) · [评分流程](docs/FULL_EVALUATION_CONTRACT.zh-CN.md)

本项目评测自然语言数学证明。评委给出原文行号、数学依据和结构化判断。程序校验证据，组织独立复核，再按任务固定的分值计算总分。

## 离线运行

在 macOS 或 Linux 上使用 Python 3.11 及以上版本。在 `evaluator/` 目录中执行以下命令。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
frontieropt-eval demo --run-dir runs/demo
frontieropt-eval validate-result runs/demo/evaluation_result.toml
frontieropt-eval report --result runs/demo/evaluation_result.toml
```

安装后，示例运行无需联网、登录或付费调用。它只对[内置答卷](examples/quadratic/candidate.md)使用预先编写的[示例评审报告](examples/quadratic/offline_reports.json)，经过真实控制器的校验和计分。再次运行请指定一个新的空目录。

示例要求证明 $x^2-2x+2$ 的一致下界。参考材料给出下界 0，答卷给出下界 1，并证明 $x=1$ 时取等号。预期总分 **3/3**，含基础分、正下界和最优性各 1 分。这个结果用于检查流程，无法用来估计模型评审准确率。

## 全文严格判零

本版使用 `whole-submission/v1`。只要独立复核确认答卷中任何一处有实质性数学错误或关键证明缺口，整卷计零分。该规则也适用于选做结论、反例、比较和资源开销。缺少必答内容或被确认为指定参考集合的纯复现，同样计零分。

`public-designated/v1` 只核查版本冻结前已公开、且本题明确指定的成果。集合为空时跳过纯复现检查。仅用于强度比较的结果不能据以判纯复现。事后公开的成果不追溯影响原版本。

- 评委必须核对原卷实际提交的证明。可以展开常规计算，不得另换构造、增加假设或补入关键论证来判定通过。
- 未做选答、已明确留作猜想且未被依赖的陈述和能唯一还原的无害笔误均不触发数学判零。
- 缺少核验依据时保留 `pending`，除非已有其他已确认的零分条件。技术故障不算数学错误。

详见[正确性与完整性](docs/CORE_CONTRACT.zh-CN.md)、[纯复现](docs/PURE_REPRODUCTION_CONTRACT.zh-CN.md)和[结论强度](docs/CONCLUSION_STRENGTH_CONTRACT.zh-CN.md)。

## 调用真实评委

**真实调用可能产生费用。** 答卷、题面、评分材料及对应参考原文会按角色发送给评委。请先确认授权。使用本地已登录的 Codex CLI，默认关闭网页搜索。以下命令显式采用试验时使用的模型和推理档位，可按账号支持情况调整。

```bash
frontieropt-eval evaluate \
  --case examples/quadratic/evaluation_case.toml \
  --evaluation-id quadratic-live \
  --run-dir runs/quadratic-live \
  --model gpt-6.3-astra --reasoning-effort max
```

省略模型参数时默认使用 `gpt-6-astra / max`。真实评测不使用离线示例的裁决。中断后可用相同命令加 `--resume` 恢复，重新评测请指定新目录。替换答卷或接入题库见[输入说明](docs/Inputs.md)。

结果目录包含 `evaluation_report.md` 和 `evaluation_result.toml`。请保留原路径及来源文件以便验证。运行记录可能含完整原卷、评委输入输出、个人路径和登录文件的符号链接，请勿直接公开。

使用本地独立题库时，可以运行 `python scripts/check_task_bank.py /path/to/evaluation_specs/current.toml`。该命令核查文件、分档与哈希，评分条款的含义仍需另行核对。

## 复验与授权

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py'
```

Python 包包含评测器及自编示例。[63 道正式题目](../benchmark/README.md)单独放在仓库的 `benchmark/` 目录中。私有答卷、论文全文和真实模型日志不随包分发。评测器代码、提示词、文档、测试和示例按[非商业许可草案](LICENSE)提供。商业使用需另行获得授权。[原 FrontierOpt 项目](https://github.com/xinyuuu9/FrontierOpt)的原创题面与公开评分标准继续适用其[原有许可](https://github.com/xinyuuu9/FrontierOpt/blob/main/LICENSE)。
