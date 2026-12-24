# FrontierOpt

FrontierOpt 收录 **63 道优化理论研究题**，采用官网编号 Q01–Q63，每题 100 分。全部题面均附面向答题者的公开评分信息。**52 道取材于论文的题目**均提供评委细则、评测规格、评分策略和参考文献清单。其余 11 道来自内部研究项目，仅公开题面及其中的评分信息。可在[逐题目录](benchmark/README.md#problems)查看开放范围。

[题库目录](benchmark/README.md) · [评测规格索引](benchmark/current.toml) · [评测器说明](evaluator/README.zh-CN.md) · [旧题号对照表](task-ids.csv) · [历史榜单](results/README.md)

## 当前规则

采用 `whole-submission/v1`。经独立复核确认，全文任何位置出现实质性数学错误或关键证明缺口，整卷 0 分。必答内容缺失、经确认属于指定参考集合的纯复现，也判 0 分。`public-designated/v1` 只核查版本冻结前已公开、且本题明确指定的成果。集合为空时跳过纯复现检查。仅用于强度比较的结果不能据以判纯复现。事后公开的成果不追溯影响原版本。未能完成核验时保留待定，已确认的判零条件优先。

例如，选做下界没有提交，可以依其余内容评分。如果答卷声称已证明这个下界，且论证确有实质性数学错误，即使上界独立成立，整卷也计 0 分。原文唯一确定、不改变数学推理的笔误可以豁免。评委不得替作者增加假设、改换见证、缩小定义域或补上关键证明。

通过准入后获 10 分基础分，再累加题目登记的各项分数。常规项全部持平时，含基础分的小计为 40 分。独立项按题目条件另计一次。分数档位先求和再舍入。Q06、Q07 必答下界另计 10 或 20 分。

## 历史成绩

[2026 年 12 月 9 日 R1 榜单](results/2026-12-09/results.json)沿用当时的必答结论判定口径。8 组模型共 504 条记录，其中 501 份经过评测，3 份未提交计零。复核后定分的 3 条记录保留官网最终值。[版本表](results/r1-versions.csv)记录原规格与评分策略的哈希。历史数据没有按全文严格规则重算。新版尚无正式榜单。

## 离线使用

在仓库根目录使用 Python 3.11 或以上版本运行以下命令。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./evaluator
python scripts/verify_release.py
frontieropt-eval demo --run-dir runs/demo
frontieropt-eval validate-result runs/demo/evaluation_result.toml
```

内置演示采用独立的 3 分示例，不调用模型。用 `python3 -m http.server 8000 --bind 127.0.0.1` 启动[本地网页](http://127.0.0.1:8000/)。

## 正式评测

答题端只接收对应的 `problem.md`。请将评委材料与答题环境隔离。评委细则包含基线与推导，直接提供给答题模型会影响比较。

公开的 52 份评测规格共有 86 条来源登记，按 SHA-256 去重后得到 59 份评测文本。仓库不分发第三方论文、内部稿件、答卷或评审记录。[下载脚本](scripts/references/README.md)优先使用与登记版本一致的 TeX，核对下载文件和还原文本的哈希。论文预印本只供对照，不能自动替换出版版。

发布测试中，从公开下载文件还原了 57 份文本，可完整装载 **50 道题**。运行全部 52 题还需为 [Q20 和 Q27](scripts/references/README.md#q20-and-q27) 各提供一份有权使用的指定期刊 PDF 或匹配文本。按[题库说明](benchmark/README.md#prepare-a-private-task-pack)生成独立评测包。材料不全时默认停止，显式选择 `--available-only` 才会列出并跳过缺项题目。向模型评委发送材料前须确认有权发送并知悉费用。

原创题面和公开评分标准沿用 [CC BY-NC 4.0](LICENSE)。评测器与脚本采用[非商业源码许可草案](evaluator/LICENSE)。详见[适用范围](LICENSING.md)。
