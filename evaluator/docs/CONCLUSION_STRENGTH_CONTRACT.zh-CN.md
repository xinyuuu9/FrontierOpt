# 结论强度阶段合同

输入为 TaskSpec、EvaluationCase、已定稿核心与纯复现快照；输出独立的
`conclusion_strength.toml`。不重做 annotation，不改写上游结果，不计算最终总分。

## 检查范围

完整 rubric 和参考原文决定评分含义。TaskSpec 提供实际 item IDs 和明确的数值分档，
没有明确分档或存在抽取冲突的项保持 pending。通用逻辑不假设九项或统一三档。
`task_validity` 是职责名；source_gate_ids 仅溯源，不按 G1/G2/G3 推断职责。

同次调用先判断 task_validity：pass/fail/pending/not_applicable；fail/pending 时 items 为空。
确定的 pass/fail 必须有候选与 rubric 证据。fail 仅用于本题原定资格/零分条款的明确违反；
更强但非平凡的假设、合法下界隔离其他资源，不直接导致任务失效。

通过或明确不适用后，每个 item 恰好返回一次。模型提出分档和理由，host 校验格式、
合法分数、IDs、材料行号与结果绑定，不能机械证明可比性或改进的数学语义。
所有评分须依据兼容定理、精度、参数和真实资源预算；不拼接不兼容结果，不重复计分。
证据不足不是等价、有证明的权衡或零分。单项零分不代表整题资格失败。

每个评分项在 `comparison_scope` 写明该项指定的比较对象，在 `evidence` 引用评分条款、答卷定理和比较对象的原文行号。比较对象可以是题目允许的假设、冻结参考定理或答卷自己上界覆盖的范围。主张严格放宽假设时，给出新增的适用情形，逐个核查评分条款要求保留的基线分支、初始化和保证。主张两个维度均有收益时，分别给出依据，例如固定工作量的通信字数下降，以及达到同一精度所需的轮数下降。按本项规定的区域性改善、必要性或最优性途径另行核查相应证据。

逐项按本项实际指标评分。题目要求固定其他资源预算时，先在相同预算下比较；
若本项关键指标更差，其他资源更省不能抵扣这一退步，也不能据此给本项中档。
其他资源的收益归对应评分项。整体资源组合互不支配，不等于每个单项均有权衡；
本项的权衡分须由本项所评因素的相反变化及证据支持，按实际 rubric 分档。

checker 在本次调用内完成可做的代数、计量单位和联合预算换算，不将“继续完成比较”
交给后续核查。固定预算定理中的分析参数不等于算法实际访问了不可获得信息；
应引用需要该信息的具体操作/调参及信息声明，并对候选与基线使用相同约定。
评分依据仍须保留初始化、精度、编码范围、调度和全部实际成本。

单项 pending 必须指出具体缺失事实，以及不同合理解释会导致哪些不同的合法分档；
规格分档不明确时说明缺失的评分规则。若辅助疑点解决与否都不改变分档，使用已支持结果
直接评分，不能把该项列入 review_request。已完成的等价/权衡按本题实际分档处理，
不能用中档代替尚未完成的比较。

## 一次主评与独立复核

默认一次 primary。`--independent-review` 增加一次 independent 完整评估，
使用相同原始材料和相同上游结果，输入不包含任何主评报告或分数。
主评和复核分别用新的 Codex 调用。两份报告都有来源与独立产物。

自动聚合时，只有所需评估均完成、任务有效性判断一致，且该项评分一致、无待解决数学支持问题时，
该项才写入正式 score。分歧与 pending 保留双方 proposals，不平均、不第三轮自动仲裁。
一致评分不代表绝对正确，真实案例仍需人工校准。

## 同题跨卷复核

同题多份答卷各自完成单卷评审后，在批次比较报告中做一次逐项对照。单卷评委看不到其他卷的分数或评语。`--independent-review` 控制同一份卷的第二次盲评。跨卷对照使用已生成的评审和原文。

1. 按 `task_id`、相同的 `spec_sha256` 和 `item_id` 分组，给各卷分配匿名代号，隐藏模型名。不同规格分别列示。记录已评分、待定和因准入未进入强度评分的状态，只有已评分项参与档位对照。
2. 每卷每项列出原档、评分条款、实际比较对象、候选与比较对象的原文行号，以及决定档位的假设、输出、参数范围、成本单位或独立收益。可以从 `evaluation_report.md` 取定位，再回到答卷和比较对象的原文核实。
3. 核查同一理由却档位不同，以及档位相同却使用不同比较对象的情形。对每处分歧，引用足以解释档差的定理、参数区间或独立成本，同时查找能支持原判或相反结论的证据。例如，通信下界须核实谁实际取得输出，通信节省须区分达到精度所需的轮数和相同工作量下的字数。
4. 在批次复核记录中标出“口径一致”“档差有据”或“需复核”，写明条款、证据及可能受影响的档位。复核结论单独留存。需要更正正式分数时，按既有裁定或重评流程另存有来源的新版本。

### 人工裁定评分分歧

对两份已完成评估之间的明确评分分歧，可按用户授权另存人审版本。
可选 `human_review` 保存审核人、授权原话、时间、原模型快照绝对路径/SHA、逐项分数和理由。
仅修改明确裁定的 pending 项，保留原 proposals、证据、assessment_kinds 和模型报告；
使用更高 artifact_version 与 supersedes，原快照不覆盖。无需新增模型调用。

该入口只解决评分分歧，不清除技术失败、数学支持疑点或资格待定，不改写已一致的项；
本版只从原始模型快照创建一次人审版本。部分裁定后其余项仍 pending。
最终汇总会检查原文件 SHA，并重放人审变换，拒绝未声明的分数/字段改动。
人审 execution 记录新增模型调用为 0、复用报告数与人审完成状态；原调用耗时仍在 assessments 中保留。

## 报告与结果

每次正式定稿同时生成 `evaluation_report.md`。总分和分项等级来自正式成绩文件，每项理由旁显示绑定的强度快照中的比较范围和原文行号。对于已定稿的历史答卷，运行 `frontieropt-eval report --result /path/to/evaluation_result.toml` 可校验来源并将同一格式的报告输出到标准输出。这个命令不调用模型，也不修改原快照。

来源核验恢复完成后，所属批次的 TOML、CSV 和 Markdown 会同步写入这份答卷的已验证结果。其他答卷继续运行时，调度器保留已发布的恢复结果。

模型报告为 `strength_check.schema.json`：assessment_kind、task_validity、items、review_requests。
item 含 item_id、status、score、claim_ids、issue_ids、comparison_scope、evidence 和 basis。
status 为 scored/pending；pending 的 agent JSON score 为 null。
位置统一为 `{material_id, ranges}`，使用原文 1-based 行号。来源包括 candidate、problem、
rubric 和指定 reference ID。可以引用 rubric 中完整的基线描述，否则要引用对应论文原文。

发现新的数学错误候选时，在 `review_requests` 中写明原文行号、疑点及已知断言，设 `affects_eligibility=true`，允许 `affected_item_ids=[]`。整卷暂停出分，由完整评测流程交核心独立复核。纯分档分歧设为 `false` 并列出相关项。正确的较弱结果按原有档位评分。不能删除错误主张再用剩余证据给正分。

正式 TOML 中 pending/not_run 项省略 score，proposals 也不写 null 或伪造 0。
`task_validity` 在上游不通过时为 not_run。
`decision.strength_status` 为 completed/pending/not_run；task_validity fail 时评分 not_run。
`decision.zero_eligible` 仅表达本阶段任务有效性条款是否提供零分依据：
fail→eligible；pass/not_applicable→not_eligible；pending/not_run→pending。
完整评测由 final_scoring 另行汇总全部资格与评分结果，见 FULL_EVALUATION_CONTRACT.zh-CN.md。

## 输入与恢复

核心 math/completion 必须 pass 且无核心判零资格，纯复现 gate 必须 pass 才调用模型。
校验 task/submission/spec/candidate hashes，且纯复现绑定的 core hash 必须匹配本次核心文件。
这里不依赖纯复现 gate 的字面 ID。参考原文验证 SHA-256；无法取得的 citation-only 条目明确告知。

strength_state.toml 绑定输入、参考、角色合同、schema、调用配置及所需评估种类。
中断且未定稿时只复用已校验报告。已定稿结果即使 pending 也不覆盖；重评使用新目录。
传输层可对临时故障有限重试。未能完成的模型调用和格式校验错误保留技术记录，不能据此判定数学错误。

```text
run_dir/
  strength_state.toml
  conclusion_strength.toml
  reports/strength/primary.json
  reports/strength/independent.json   # 启用独立复核时
  agent_artifacts/<call-id>/...
```

CLI：`python -m frontieropt_eval strength --case CASE --core-result CORE
--reproduction-result REPRODUCTION --run-dir DIRECTORY --evaluation-id ID`。
可指定 `--model`、`--codex-binary`、`--reasoning-effort`、`--checker-seconds`、
`--independent-review`；draft 实验需要 `--allow-draft`。
强度阶段默认不设单次调用时限（`--checker-seconds 0`，底层 timeout=None）；
只有显式传入正数时才启用相应超时。完整评测当前默认所有阶段均不设固定超时；单阶段强度选项只控制本阶段。
强度 CLI 默认推理档位为 max；`--reasoning-effort` 可显式覆盖，实际值记录于运行快照。
