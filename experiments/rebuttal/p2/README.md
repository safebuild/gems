# P2 Rebuttal Package

## What P2 measures

P2 is a hard-case ambiguity audit for MCQ errors. It addresses a narrow question: whether the current best MCQ accuracy is mainly limited by benchmark ambiguity rather than by model weakness.

The audit samples 60 difficult cases from the `gemini-3-flash-preview` error set, with oversampling of multi-model consensus failures.

## Main result

Based on `p2-gemini-mcq-ambiguity-audit-filled.csv`:

- `68.33%` of audited hard cases were marked `clear`
- `31.67%` were marked `borderline` or `ambiguous`
- `78.33%` were judged to keep the current gold label
- among answered replacement-label rows, the selected answer matched the gold answer in `80.70%` of cases

In the hardest `ALL4_WRONG` subset:

- `73.33%` were still marked `clear`
- `70.00%` were judged to keep the current gold label

This supports the conclusion that benchmark ambiguity is real but not dominant, even inside deliberately difficult hard-case slices.

## Files to keep

- `p2-gemini-mcq-ambiguity-audit.csv`
- `p2-gemini-mcq-ambiguity-audit.json`
- `p2-gemini-mcq-ambiguity-audit.md`
- `p2-gemini-mcq-ambiguity-audit-filled.csv`
- `p2-gemini-mcq-ambiguity-audit-summary.json`
- `p2-gemini-mcq-ambiguity-audit-summary.md`
- `p2-gemini-mcq-ambiguity-audit-findings.md`
- `ambiguity_audit_ui.html`
- `build_ambiguity_audit_ui.py`

## Recommended rebuttal wording

To assess whether the roughly 60% best MCQ score mainly reflects benchmark ambiguity, we manually audited 60 hard cases drawn from the Gemini-3-Flash-Preview error set, with oversampling of multi-model consensus failures. Even in this stress-tested slice, 68.3% of cases were judged clear and 78.3% were judged to keep the current gold label; in the hardest subset where all four selected models were wrong, the corresponding figures remain 73.3% and 70.0%, suggesting that current model errors cannot be explained primarily by annotation ambiguity alone.
