# P2 MCQ Ambiguity Audit

## Protocol

- Anchor model: `gemini-3-flash-preview` (use its wrong MCQ cases as the base pool)
- Supporting models for hardness scoring: `gemini-3-flash-preview`, `kimi-k2.5`, `claude-sonnet-4-5`, `qwen3-vl-plus`
- Full anchor-error pool size: `972`
- Audit sample size: `60`
- Sampling seed: `20260409`
- Sampling rule: prioritize higher multi-model error consensus, while keeping month/category coverage

## Sample Composition

- `ALL4_WRONG`: `30`
- `LOWER_CONSENSUS_COVERAGE`: `10`
- `THREE_OF_FOUR_WRONG`: `20`

Multi-model error consensus within the selected sample:
- wrong by `4` / 4 selected models: `30`
- wrong by `3` / 4 selected models: `20`
- wrong by `2` / 4 selected models: `6`
- wrong by `1` / 4 selected models: `4`

Month distribution:
- `2025-07`: `22`
- `2025-08`: `13`
- `2025-09`: `8`
- `2025-10`: `3`
- `2025-11`: `14`

Top category distribution:
- `00`: `11`
- `01`: `10`
- `02`: `10`
- `20`: `7`
- `03`: `6`
- `06`: `5`
- `21`: `4`
- `30`: `2`
- `10`: `2`
- `26`: `1`

## What To Fill

- `auditor1_clarity_label`: `clear`, `borderline`, or `ambiguous`
- `auditor1_gold_should_stand`: `yes`, `no`, or `uncertain`
- `auditor1_selected_answer`: `A`, `B`, `C`, `D`, or empty if undecidable
- `auditor1_notes`: brief reason

If a second reviewer is available, fill the corresponding `auditor2_*` columns.
