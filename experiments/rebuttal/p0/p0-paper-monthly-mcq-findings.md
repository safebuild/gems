# P0 Paper-Aligned Monthly MCQ Findings

## Setup

This analysis uses the paper-aligned mixed MCQ benchmark referenced by the SafeBuild evaluation logs, together with released score summaries in `benchmark/score/` and raw model outputs that are now archived separately from the lightweight git release.

The mixed MCQ benchmark contains 2200 items with month distribution:

- July 2025: 953
- August 2025: 378
- September 2025: 245
- October 2025: 66
- November 2025: 558

This is a fixed-model temporal slice analysis. No model is retrained on early months.

## Main Finding

The current benchmark already shows clear month-to-month performance heterogeneity under fixed evaluated models.

Examples from the paper models:

- Gemini-3-Flash-Preview: `52.15%` in July, `60.05%` in August, `62.45%` in September, `60.61%` in October, `55.73%` in November
- Kimi-K2.5: `45.65%`, `51.32%`, `53.88%`, `50.00%`, `49.82%`
- Claude-Sonnet-4.5: `46.38%`, `51.85%`, `51.02%`, `54.55%`, `47.31%`
- Qwen3-VL-Plus: `36.83%`, `41.53%`, `40.82%`, `33.33%`, `45.88%`
- GPT-4o: `30.12%`, `37.83%`, `40.00%`, `27.27%`, `37.46%`

Across models, the month-level accuracy range is typically about 8 to 13 points. On category-controlled macro accuracy over the stable categories `00/01/02/20/21`, the same month-to-month variation remains.

## Safe Interpretation

The safe conclusion is:

- the released benchmark already supports quantitative temporal slicing;
- fixed models do not perform uniformly across months;
- this variation is not explained only by class mix, because the stable-category macro metric also moves.

The safe conclusion is **not**:

- that the benchmark already proves a monotonic temporal-decay curve;
- that November is always hardest;
- that this is the same as a train-on-early, test-on-late transfer experiment.

October should be interpreted cautiously because it has only 66 MCQ items.

## Rebuttal-Ready Wording

We added a month-stratified MCQ analysis on the full 2200-item mixed benchmark spanning July-November 2025, while keeping the evaluated models fixed. The paper models show clear month-to-month variation: for example, Gemini-3-Flash-Preview ranges from 52.2% in July to 62.4% in September and 55.7% in November, while Kimi-K2.5 ranges from 45.6% to 53.9% across the same months. The same pattern remains on a category-controlled macro metric over stable categories, so the current release already exposes measurable temporal heterogeneity, even though it does not yet establish a clean monotonic temporal-decay curve.
