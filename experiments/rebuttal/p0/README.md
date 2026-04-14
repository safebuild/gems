# P0 Rebuttal Package

## P0 做了什么

P0 是一个固定模型的月度切片分析，用来补充论文里关于 temporal robustness 的定量证据。

这个实验没有重新训练任何模型，也不是 train-on-early / test-on-late 的时序泛化实验。它做的是：

- 使用论文实际评测所对应的 2200 条混合 MCQ benchmark
- 按月份将样本切成 2025 年 7 月到 11 月
- 对已经跑好的模型结果按月重新统计准确率
- 额外计算稳定类别 `00/01/02/20/21` 上的 category-controlled macro accuracy

## 使用的数据与结果文件

- benchmark: paper-aligned mixed MCQ benchmark (`2200` items; source path omitted in public release)
- result/score: paper-time benchmark result and score exports, summarized into the files in this directory

benchmark 月份分布：

- 2025-07: 953
- 2025-08: 378
- 2025-09: 245
- 2025-10: 66
- 2025-11: 558

## 主要结论

- 当前 benchmark 已经能支持定量的 temporal slicing。
- 固定模型在不同月份上的表现并不一致。
- 这种月度差异在 stable-category macro 上依然存在，因此不只是类别分布变化造成的。
- 但这个结果不等于已经证明了单调 temporal decay，也不等于真正的 forward-chaining temporal generalization。

代表性结果：

- Gemini-3-Flash-Preview: `52.15% / 60.05% / 62.45% / 60.61% / 55.73%`
- Kimi-K2.5: `45.65% / 51.32% / 53.88% / 50.00% / 49.82%`
- Claude-Sonnet-4.5: `46.38% / 51.85% / 51.02% / 54.55% / 47.31%`
- Qwen3-VL-Plus: `36.83% / 41.53% / 40.82% / 33.33% / 45.88%`

月份顺序均为 July to November。

## 最稳妥的 rebuttal 口径

P0 最适合支持下面这类说法：

- SafeBuild-Bench 的 temporal metadata 是可操作且有意义的
- benchmark 支持在 temporal variation 下评估模型
- aggregate score 会掩盖 month-specific differences

P0 不适合单独支持下面这类更强说法：

- 我们已经证明模型存在单调 temporal decay
- 我们已经完成了严格的时间外推泛化验证
- benchmark 已经完整验证了 temporal robustness 和 site robustness

## 本目录内容

- `p0-paper-monthly-mcq-summary.md`: 逐模型逐月份完整结果表
- `p0-paper-monthly-mcq-summary.json`: 结果表的 JSON 版本
- `p0-paper-monthly-mcq-findings.md`: P0 的文字化结论与 safe interpretation
- `p0_monthly_mcq_analysis.py`: P0 分析脚本
- `expected-response.md`: 只基于 P0 的预计 rebuttal 段落

## 备注

- 旧的 `p0-monthly-*` 文件是更早的 July-October 版本，已被这里的 `p0-paper-*` 文件取代。
- 由于 2025-10 只有 66 条 MCQ 样本，任何关于 October 的结论都应谨慎解释。
