# 完整评测运行合同

输入为 evaluation_case.toml、TaskSpec 与独立的任务级 scoring_policy.toml；
problem.md、rubric.md 和冻结参考原文仍是语义依据。模型不直接决定总分。

使用 `math_policy = "whole-submission/v1"` 时，全文数学正确性按[核心合同](CORE_CONTRACT.zh-CN.md)执行，覆盖旧材料中按主目标影响豁免错误的条款。任务内容、允许路线、必答范围、比较标准及权重沿用原规格。新评测隔离旧快照和缓存，历史结果只读回放。

复现和强度阶段各可自动回送一批新数学疑点。按原卷证据范围和依据去重。保留原快照与报告，重建核心并刷新依赖阶段。确认实质错误即判零，排除后继续。无法对应断言、重复未决或再次出现新疑点时保留待核。单独运行复现或强度阶段只记录待核。

新建案例时，在该提交的 `evaluation_case.toml` 中填写本次使用的 `spec_path` 和 `spec_sha256`。评测器按案例记录的路径加载规格并校验哈希。历史回放使用原案例记录的版本。

运行顺序：核心正确性/完整性 → 指定集合纯复现 → rubric 强度 → 确定性总分。
已确认判零时后续阶段记录 not_run，不再调用模型。未决项和技术失败不填成 0 或中档。
所有资格与分档确定后，按该题实际基础分和分项（含明确奖金项）求和。

输出 evaluation_result.toml：decision 为 scored/pending；scored 含 score，pending 省略它；
含资格状态、分项、绑定的来源路径与 SHA、实际模型/推理档位、调用和耗时记录。
validate-result 除 schema 外会检查来源并重新计算分数，不仅检查字段形状。

明确评分分歧可引用另存的 human_review 强度版本；旧 pending 结果保留。
汇总及最终验证会校验其原模型快照 SHA 并重放逐项人工裁定，保持其余评分与上游结果不变。
人工裁定不算模型调用，不能记为两份模型评分一致。详见 CONCLUSION_STRENGTH_CONTRACT.zh-CN.md。

```text
run/
  evaluation_manifest.toml
  pipeline_state.toml
  call_events.jsonl
  call_cache/
  agent_artifacts/
  stages/core/correctness_completeness.toml
  stages/reproduction/pure_reproduction.toml
  stages/strength/conclusion_strength.toml
  evaluation_result.toml
```

默认模型为 `gpt-6-astra`，推理档位为 `max`，单次无固定超时，默认关闭搜索。输入、角色、校验文件与模型等设置匹配时可续跑。
已完成阶段不重做，未定稿核心从完全相同的 receipt 继续，host 再校验其合同。
输出长度使用所选模型和 Codex CLI 支持的设置。
相同报告不重复写入，不覆盖不同内容；已定稿结果变化须新建目录。
`execution.model_calls` 统计未命中缓存的模型调用。离线示例不产生模型调用，客户端内部重连记录在日志中。
stdout/stderr 实时写入，即使中断仍保留已有事件。

如果核心快照带有 `external_source_required=true`，可以显式使用 `web_search=live` 从同一核心 checkpoint 恢复。数学模块检查只重跑来源相关 module，复用 annotation 和无关 module。旧核心、复现和强度快照移入 history 后按新的核心 hash 重建。中断可用同一命令继续。

来源恢复保留原 `evaluation_manifest.toml`，并在 `resume_manifest.toml` 记录迁移原因、旧配置、旧角色哈希和本次实际绑定。复用的标注、标注修复和模块检查合同必须一致。将重新运行或按现行合同命中缓存的 checker，可以在重查 core 时带入新合同。题面、候选、模型、schema 和其他运行设置继续校验绑定。

分阶段补齐标准运行目录中的三个快照后，`finalize` 根据 manifest 和快照校验结果并写出总分。对于已有用时记录，保留阶段实际用时。缺少阶段快照时退出，不触发模型调用。

```bash
python -m frontieropt_eval evaluate --case CASE --run-dir RUN --evaluation-id ID --allow-draft
python -m frontieropt_eval evaluate --case CASE --run-dir RUN --evaluation-id ID --resume --web-search live --allow-draft
python -m frontieropt_eval finalize --case CASE --run-dir RUN --allow-draft
python -m frontieropt_eval validate-result RUN/evaluation_result.toml
python -m frontieropt_eval batch --manifest BATCH --run-dir ROOT --max-parallel-cases 4 --allow-draft
python -m frontieropt_eval batch-refresh --manifest BATCH --run-dir ROOT
```

batch manifest 列出案例、原答案 hash、source_model 和 smoke_case_id。
批次在并行前校验全部来源、评分策略与参考，并验证 smoke 的完整来源、模型和实现版本。
单例失败不终止其他案例，持续写 batch_state.toml、batch_summary.csv、batch_report.md；
区分 queued/running/scored/pending/failed。技术故障不进入数学零分。

单次调用耗尽容量重试后，批次在 30、120、300 秒后最多再尝试三次，每次从同一 checkpoint 继续。退避中的案例释放并发槽，报表记录重试次数和下一次时间。耗尽预算后保留技术失败状态，省略分数。

`batch-refresh` 用于已结束的批次，重读每个案例的现行快照，验证来源哈希并重算总分。若案例只有运行状态，则同步该状态与报错。它更新汇总文件，保留原始阶段快照。
交付同题多卷的比较表前，按[同题跨卷复核](CONCLUSION_STRENGTH_CONTRACT.zh-CN.md#同题跨卷复核)核对各卷的分项档位与原文证据，并在批次复核记录中说明档差依据。
已定稿结果的耗时取首次启动到本次定稿的墙钟时间，包含历次运行间隔。
