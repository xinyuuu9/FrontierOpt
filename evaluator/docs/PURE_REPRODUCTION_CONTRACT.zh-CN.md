# 纯复现阶段合同

本阶段消费 `TaskSpec + EvaluationCase + correctness_completeness.toml`，生成独立的
`pure_reproduction.toml`。运行策略为 `strict_substantive_match`。
不修改核心快照、不重新 annotation，不执行结论强度或最终总分。

## 文件分工

| 文件 | 职责 |
|---|---|
| `evaluation_spec.toml` | 题目级 reference、reproduction targets、条件和 gate |
| `.codex/agents/reproduction_checker.toml` | 通用英文 checker 合同 |
| `schemas/reproduction_check.schema.json` | 模型观察的 JSON Schema |
| `reproduction.py` | host 的 target 状态和阶段 gate 聚合 |
| `schemas/pure_reproduction.schema.json` | 最终阶段结果的结构约束 |
| `pure_reproduction.toml` | 某次提交的正式阶段快照 |

JSON Schema 是校验规则；agent JSON 是内部报告。任务合同、checkpoint 和正式阶段结果使用 TOML。

## 来源范围

`public-designated/v1` 只允许本版本冻结前已经公开且明确指定的成果。维护者在来源登记中确认 `public_at_freeze = true`，用 `public_sources` 列出对应版本的公开出处，并授予 `reproduction` 角色。版本和 SHA-256 共同固定本次核查依据。不得以后来发表的版本追溯改变旧结果。

复现评委不接收强度细则。内部稿件、专家比较说明、题面给定对象都不能补齐指定结果的覆盖范围。未登记公开状态或角色不符的目标使配置校验失败。核心通过且目标为空时，控制器不调用复现评委，写入 `not_needed` 和 `not_applicable`，继续强度比较。已指定公开文本缺失是输入问题，不能通过清空目标跳过。

## 前置条件和输入绑定

- 核心结果必须通过现有 schema 和 annotation 合同校验。
- 核心结果的 task、submission、spec ID、spec SHA-256 和 candidate SHA-256 必须与当前 case 一致。
- 只有 `math_status=pass` 且 `completion_status=pass` 时调用 checker。
- 核心未通过时，生成 stage=`not_run`、target status=`not_run` 的阶段快照；本阶段 zero 状态保持 pending，不覆盖核心的判零结论。
- 需要比较的每个 reference 必须有本地文本及匹配的 SHA-256。仅 citation 的条目不能作为实际复现证据。
- 当前使用可配置 gate ID，默认 `G3`；有 targets 且核心通过时，该 gate 必须存在于 spec。
- 本阶段执行已经确认的“纯复现触发零分”规则，不解析任意自然语言评分公式，不计算最终总分。

草案规格需要显式设置 `allow_draft=True` 或 CLI `--allow-draft`。
缺少 `target_role/check_policy` 时记录 warning，统一采用上述严格策略，保留原规格。

## 一次调用的职责

每个 reference 一次 checker 调用，多个 reference 可并行。不为每个 target 分别调用，也不追加全文 audit。
输入保留完整候选、已有 annotation/claim reviews/issues、题面、冻结的指定公开参考文本和 targets；
checker 对分配的 reference 逐项比较，并扫描整份候选有无指定参考集合之外的实质性结果。
所有参考均可见，以免把另一个指定 reference 中的结果误认为额外贡献。

候选和参考文本显示原文 1-based 行号。hash 对应原文件字节，证据 ranges 对应原文行号，不包含显示前缀。

## 模型观察结构

`reproduction_check` 必须包含 protocol、artifact type、report ID、reference ID、targets 和
`additional_contribution`。每个分配的 target 必须恰好出现一次，不能通过不返回该项表示“缺失”。

每个 target 包含：

- `applicability`: `applicable | not_applicable | uncertain`；
- `candidate_presence`: `present | absent | uncertain`；
- `candidate_claim_ids`、`candidate_evidence`、`reference_evidence`；
- `dimensions` 和简短 `basis`。

六个比较维度是 problem scope、assumptions、algorithm/protocol、conclusion、parameters/quantifiers、resource model，
取值 `same | different | uncertain | not_assessed`。
`dimensions.additional_contribution` 单独使用 `none | substantive | uncertain | not_assessed`。

报告级 `additional_contribution` 包含 status、候选 claim IDs、候选证据和 basis，
用于标记 targets 之外的额外实质性结果。它与 target 内的 extension 在同一次调用中检查。
未经证明的宣称和核心已标记的数学问题不能直接成为“实质性新增结果”的证据。

模型不能写 target 的最终 status、`pure_reproduction`、gate、zero 或 score。

发现新的数学疑点时，填入 `review_requests`，列出疑点编号、断言、理由及候选原卷行号。无疑点时返回空数组。复现关系和数学正确性分别判断。已有独立纯复现判零依据时照常判零，否则未决数学疑点阻止正分，由完整评测流程回送核心。

## host 判定规则

target 状态按以下优先顺序派生：

1. 只有 spec 明确为 conditional、且报告确认条件不成立时，才可为 `not_applicable`。
2. 条件适用性无法确认时为 `pending`。
3. 适用 target 没有出现时为 `not_matched`。
4. 任一维度 different，或 target 有 substantive extension，为 `not_matched`。
5. 其余情况下，有 uncertain/not_assessed 或 presence 未决，为 `pending`。
6. 全部比较维度 same 且没有新增贡献，为 `matched`。

变量改名、等价改写和证明顺序调整不构成差异。同名算法、同阶界本身不足以支持 matched。
本轮确认的严格规则要求全部适用 targets 都复现；只覆盖参考论文的一部分不会判为纯复现。

整体按以下优先顺序聚合：

| 条件 | pure_reproduction | gate_status | 本阶段 zero_eligible |
|---|---|---|---|
| 任一 target not_matched，或整份候选存在 substantive 额外结果 | no | pass | not_eligible |
| 没有上述已确认差异，但存在未决比较/额外结果扫描 | pending | pending | pending |
| 无 targets 或全部明确不适用 | not_applicable | pass | not_eligible |
| 全部适用 targets matched，且扫描未发现额外实质性结果 | yes | fail | eligible |

这些是本阶段的 gate 和判零资格，不是最终分数；不改写核心阶段的任何状态。

## 运行产物和恢复

```text
run_dir/
  reproduction_state.toml
  pure_reproduction.toml
  reports/reproduction/reference-001.json
  agent_artifacts/<call-id>/...
```

`reproduction_state.toml` 绑定 evaluation ID、版本、spec/candidate/core hashes、reference hashes 和 gate ID。
运行被中断且还没有最终快照时，可用相同参数重试：已通过 schema/host 校验的 reference 报告直接复用。
绑定不一致则拒绝复用。没有绑定 checkpoint 的遗留报告不能直接接入。

最终快照包含 inputs 的 hashes、各 target 观察与 host 状态、整份候选额外结果扫描、decision、execution、
pending reasons、warnings 和生成时间。已存在的最终快照不覆盖；对已定稿 pending 结果的重评使用新目录。

超时和 backend 失败记录 `pending_technical`，没有 checker 报告时 `checked_by` 为空，不能生成判零证据。
非法 target/claim、重复/遗漏 target、越界或反向行号、无依据的不适用、伪造 gate 字段会被拒绝。

## CLI

```bash
PYTHONPATH=src .venv/bin/python -m frontieropt_eval reproduce \
  --case /absolute/path/evaluation_case.toml \
  --core-result /absolute/path/correctness_completeness.toml \
  --run-dir /absolute/path/reproduction-run \
  --evaluation-id reproduction-example \
  --model YOUR_EVALUATOR_MODEL \
  --allow-draft
```

CLI 使用只读、独立 Codex home、禁用 web/plugins/apps/delegation 的 runner。
`--codex-binary` 指定可执行文件；`--checker-seconds` 和 `--max-parallel-references` 控制单次 deadline 与 reference 并行数。
Python 调用可通过 `CoreController(..., agent_runner=...)` 注入现有 runner。

## 本轮验收范围

固定样例覆盖完整复现、变量改名、缺失 target、假设/资源差异、同阶但不同保证、target 内 extension、
targets 外的新结果、未决比较和条件不适用；controller 测试覆盖 hash、早期跳过、缓存恢复、超时和证据校验。
Codex 接口用本地 fake process 验证 provider schema、角色合同、调用记录和 TOML 写入。
