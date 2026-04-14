# Expected Response From P0 Only

## Generic

We added a month-stratified MCQ analysis on the full 2200-item mixed benchmark spanning July-November 2025 while keeping the evaluated models fixed. The paper models show clear month-to-month variation; for example, Gemini-3-Flash-Preview ranges from 52.2% in July to 62.4% in September and 55.7% in November, while Kimi-K2.5 ranges from 45.6% to 53.9% across the same months. The same pattern remains on a category-controlled macro metric over stable categories, showing that the temporal metadata is operationally meaningful and that aggregate scores hide month-specific differences. At the same time, we do not overinterpret this as a monotonic temporal-decay result or as a train-on-early/test-on-late transfer experiment.

## Reviewer QvD5

To make the temporal-robustness motivation quantitatively explicit, we added a month-stratified analysis on the full 2200-item mixed MCQ benchmark spanning July-November 2025 while keeping the evaluated models fixed. The paper models show clear month-to-month variation: Gemini-3-Flash-Preview ranges from 52.2% in July to 62.4% in September and 55.7% in November, while Kimi-K2.5 ranges from 45.6% to 53.9%. The same trend remains on a category-controlled macro metric over stable categories (00/01/02/20/21). These results directly show that the temporal metadata is meaningful for robustness-oriented evaluation and that aggregate scores hide month-specific differences, although we distinguish this from stronger forward temporal generalization claims that would require a different protocol.

## Reviewer 9ADZ

To directly support the temporal-robust benchmark framing, we added a month-stratified MCQ analysis on the full 2200-item mixed benchmark spanning July-November 2025 while keeping the evaluated models fixed. We observe clear month-to-month variation across paper models; for example, Gemini-3-Flash-Preview ranges from 52.2% in July to 62.4% in September and 55.7% in November, while Kimi-K2.5 ranges from 45.6% to 53.9%, and the same pattern remains on a category-controlled macro metric over stable categories. This shows that performance is not uniform across months and that the released benchmark already supports quantitative temporal slicing. We therefore view the benchmark’s temporal-robustness claim as a statement about the benchmark’s evaluation design and utility under temporal variation, rather than as a claim that the current paper already establishes a full forward-chaining or held-out-site protocol.

## 中文提醒

- 如果 rebuttal 字数紧张，优先保留第一段和 `QvD5` / `9ADZ` 对应段落。
- 如果 reviewer 继续追问 “是不是 temporal generalization”，要明确说：`P0 supports temporal heterogeneity under fixed-model evaluation, not a full train-on-early/test-on-late claim.`
