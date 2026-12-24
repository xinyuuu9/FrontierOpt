# 正确性与完整性检查

本合同适用于 `math_policy = "whole-submission/v1"` 的正确性与完整性检查。历史结果沿用生成时的口径。

## 1. 第一阶段输入和输出

输入由任务级 `evaluation_spec.toml` 和提交级 `evaluation_case.toml` 组成。spec 保存冻结题面、rubric、requirements、completion 和来源 hash；case 保存 submission ID、候选证明路径和 spec hash。controller 直接读取完整 `TaskSpec`，不再使用旧的 `core_input.json` 合同。题面 spec 的 core requirements 是本阶段固定的必答目标集合；候选提交按一条主检查路径调度，不要求评测器枚举候选没有提交的替代证明。

输出包括：

- 一次 annotation 生成的模块、claim、依赖边和 requirement 映射；
- 每个 claim 的检查状态和原文证据；
- 每个 requirement 的满足状态和原文证据；
- 已确认 issue、未决原因、检查范围和取消范围；
- `external_source_required`：是否因原卷中的数学断言依赖未提供的外部来源而需要来源核验；该标记不等于数学错误或零分；
- `math_status`、`completion_status` 和数学分支的 `zero_eligible`（`eligible | not_eligible | pending`）；
- 不含最终总分的 `correctness_completeness.toml` 快照。

结果快照还必须保留：使用的 `spec_id/spec_sha256`、候选 hash、每个 requirement 由哪些 completeness report 产生、每个 issue 的发现 report 和确认 report，以及本次运行使用过的 report ID 集合。agent 的原始结构化输出仍可作为内部 JSON receipt 保存，但它不是任务规范或正式结果来源。

第一阶段不读取或裁决指定参考集合纯复现，也不执行结论强度 rubric。

## 2. 状态语义

### `math_status`

- `pass` 要求全文已标注断言均被检查，数学疑点均已解决，且无已确认实质性错误。
- `fail` 表示已独立确认至少一个实质性数学错误或关键证明缺口。
- `pending` 表示无确认错误，但有未覆盖或未决的数学内容。

### `completion_status`

- `pass`：所有适用的必答 requirement 均已满足；
- `fail`：至少一个适用的必答 requirement 被确认未满足；
- `pending`：必答检查没有完成，或存在无法裁决的 requirement 证据。

单个 requirement 可以使用 `not_run`，表示由于早停没有执行；这与已经执行但证据不足的 `pending` 不同。早停时顶层 `completion_status` 保持 `pending`，并在 `execution` 和 `pending_reasons` 中记录 `not_run_due_to_early_stop`。

如果 completeness checker 已经确认一个适用的 mandatory requirement 为 `not_met`，则顶层 `completion_status` 立即为 `fail`，并停止剩余 requirement 检查。尚未检查的 requirement 标为 `not_run`，列入 `cancelled_scope.requirement_ids`；如果确实还有未检查项，`execution.stages.completeness` 为 `pending`，但这不改变已经确定的 `completion_status=fail` 和 `zero_eligible=eligible`。

## 3. Annotation 合同

Annotation 只运行一次。它是结构地图，不是数学 verdict，至少包含：

- `modules`：按候选原文顺序排列的 proof block、一个连续主范围、模块角色和 claim ID；模块主范围不能重叠。模块角色只使用 `premise`、`derivation`、`algorithm`、`resource`、`conclusion` 或 `other`，上下文行并入相邻 proof block；
- `claims` 记录全文独立数学主张及其模块、角色、陈述和原文范围，包括附录、比较、资源明细、示例和独立证明。
- `dependencies`：`from_claim_id` 依赖 `to_claim_id` 的方向；
- `target_claim_id`：主检查路径的导航锚点，不重新定义题面的必答目标；
- `target_path_claim_ids`：按依赖顺序优先检查的 claim 列表，只用于调度和定位证据；
- `requirements`：requirement 到支持 claim 和证据范围的映射；
- `external_results`：候选使用的外部结果及其用途。

host 负责确定性检查范围、ID、重复、模块顺序、模块主范围重叠、claim 归属和未知引用。只有发现 annotation gap、冲突或必要证据未绑定时，才允许局部 targeted repair；不重新做全文 annotation audit。题面的固定 requirement 集合不能由 annotation 增删或改写。

局部 repair 使用 `schemas/annotation_repair.schema.json`。repair 请求绑定一次
`base_annotation_digest`，只能操作声明的 module、claim、requirement 和原文范围。模块检查触发的 repair 可以补充或替换现有模块中的 claim、模块成员、依赖、requirement claim 映射和 target path。host preflight repair 先把缺口并入最近相邻 module，并在需要时补充 claim，只有没有现有 module 能承接时才增加普通 module。冻结的 `target_claim_id` 不能修改。repair 成功后只重查受影响模块，已修复的 annotation gap 不进入最终 `issues`。repair 未决或超时则保留原 annotation 并将目标数学状态置为 `pending`。

## 4. 数学检查合同

模块 checker 只返回局部观察：

```text
supported | error_candidate | uncertain
```

它必须给出 claim、问题类型、依据和原文证据，但不能直接写最终 `fail` 或 `zero_eligible`。

claim 的最终记录还要把三个维度分开保存：`local_inference`、`dependency_support` 和 `conclusion_support`。这样“局部等式正确但依赖没有满足”和“依赖成立但结论没有推出”不会被压缩成一个含义不清的总状态。

对 `error_candidate` 和 `uncertain` 逐条派发 decisive checker。标注缺口先做局部修复和复查。其他数学疑点均须送审，`affected_requirement_ids` 可以是空数组。非空时须为真实必答项编号。禁止为送审虚构编号。

独立复核须另一次调用，标明发现报告 `independent_of_report_ids`，引用争议 claim 及候选原文。说明反例、无效推理或关键缺口，解释现有前提与原文论证为何不足。分别报告 `verdict`、`substantive`、`affected_requirement_ids`、`basis` 和 `evidence`。发现者不能确认自己的报告。

评委须在移除自己补充的构造和关键论证后核查原卷。对反例先检查计算，再核对它能否用于原文声称的情形。例如，实际投影步上的主张需要所给实例确实能产生该步。限于任意点对的主张无需额外验证可达性。保留原对象、条件和量词的常规展开可以接受。见[两个边界例子](Policy.md)。

## 5. 判零合同

```text
substantive_math_error
  = independent_confirmation
  AND verdict == confirmed
  AND substantive == yes
```

该规则覆盖卷中作为成立结果给出的每个数学断言。即使另有独立正确证明、错误位于可选部分或后文总界仍成立，也适用同一规则。既有快照字段 `target_impact` 和 `cut_test` 在新结果中分别写 `not_assessed` 和 `not_applicable`，仅供兼容。

排除疑点或确认无害笔误后继续检查。任何实质性未决、数学来源缺失、必要检查未完成均阻止正分。另有已确认零分依据时照常判零。缺少适用必答内容、纯复现及任务有效性的原规则保留。

## 6. 边界情况

- 能从原文唯一还原的记号、编号、排版和常规展开可接受。严格号笔误仅限同一处精确关系已经给出，且未缩小范围、未宣称或使用严格性的收益。
- 改变量词、增加假设、削弱结论、改算法或成本、补出新的关键论证，均属实质性修补。明示未证且未用的猜想和未作答的选做内容不构成已证断言。
- 明确断言某项成本却漏算必要操作，经确认即判零。没有另行主张该明细，且总界已正确覆盖时，不据此判错。
- 原文仍有多种合理读法、来源暂不可得或工具超时，保留待核。未能形式化本身不能判零。

## 7. 运行和早停

主路径优先检查。默认在确认任一实质性数学错误后早停。关闭 `early_stop_on_math_error` 只改变检查量。早停时执行以下操作。

- 停止无关模块、接口和完整性检查；
- 写入 `math_status=fail` 和 `zero_eligible=eligible`；
- 记录 `checked_scope`、`cancelled_scope` 和 `stop_reason`；
- 将未执行的 requirement 标为 `not_run`，不伪装成已完成审查。

未早停时，继续必要的接口检查和必答完整性检查。阶段超时只产生 `pending_technical`，不转换成数学错误。

核心评测默认使用 `web_search=disabled`。单纯的引文标签或版本缺漏可作提示。引用的数学条件、结果、适用性或换算未核实时，记录 `pending_source` 与 `external_source_required=true`，包括辅助主张。保留涉及的模块、断言及已识别的必答项。

只有在用户明确以 `web_search=live` 从 checkpoint 恢复时，controller 才重跑来源相关 module；annotation、无关 module 和已有结构化证据继续复用。旧核心快照会移入 history，新快照通过 `artifact_version` 和 `supersedes` 关联。来源重跑必须保留原始关闭搜索结果，不能覆盖历史证据。

完整性阶段同样采用早停：一旦确认适用 mandatory requirement 缺失，就停止其余完整性检查，不再为了把无关 requirement 标成 `met` 而继续调用 checker。

## 8. Host 不变量

后续 controller 实现必须保证：

1. agent 不能修改目标 ID、阶段、预算或快照状态；
2. 题面 `TaskSpec.core_requirements` 冻结必答目标集合；annotation 的 target/path 只能调度和定位，不能改变目标集合；
3. 每个局部观察必须显式给出 `affected_requirement_ids`；可能影响固定 requirement 时列出对应 ID，明确局限于辅助材料时使用空数组；decisive 的 ID 必须是输入 requirement 的子集；
4. 已独立确认的实质错误或确认缺失的必答项分别足以使 `zero_eligible=eligible`。无判零依据且仍有待核内容时为 `pending`。
5. 每个 issue 都能追溯到 discovery report；confirmed/non-blocking issue 还必须有 confirmation report；
6. 每个已执行的 requirement 都记录 completeness report，`not_run` requirement 的 `checked_by` 必须为空；
7. `execution.report_ids` 覆盖本次运行实际使用的报告，`execution.stages.interface` 区分已完成、无需检查和因早停未运行；
8. `stop_reason=mandatory_requirement_missing` 时，`completion_status=fail`、`zero_eligible=eligible`，并且零分原因包含 `mandatory_requirement_missing`；
9. 早停结果必须同时记录已检查和已取消范围；
10. 普通运行不覆盖旧的 `correctness_completeness.toml`；来源 checkpoint 重跑会先将旧快照移入 history，再通过 `artifact_version` 和 `supersedes` 关联新快照。

## 9. 关联 schema

- [annotation.schema.json](../schemas/annotation.schema.json)
- [annotation_repair.schema.json](../schemas/annotation_repair.schema.json)
- [math_check.schema.json](../schemas/math_check.schema.json)
- [completeness_check.schema.json](../schemas/completeness_check.schema.json)
- [correctness_completeness.schema.json](../schemas/correctness_completeness.schema.json)
