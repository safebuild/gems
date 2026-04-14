# P2 MCQ Ambiguity Audit Findings

## Main Result

We manually audited `60` hard MCQ cases drawn from the error set of `gemini-3-flash-preview`, with oversampling of multi-model consensus errors.

Single-reviewer audit results:

- `68.33%` of the audited hard cases were marked `clear`
- `31.67%` were marked `borderline` or `ambiguous`
- `78.33%` were judged as cases where the current gold label should stand
- when a replacement answer was provided, the selected answer matched the released gold answer in `80.70%` of cases (`57` answered cases)

## Hardest Subset

The strongest rebuttal statistic comes from the `ALL4_WRONG` subset, where all four selected models were wrong on the same item:

- `73.33%` were still judged `clear`
- `70.00%` were judged to keep the current gold label
- selected-answer match to gold was `75.00%`

This is the most relevant result for the reviewer concern, because it tests the hardest, consensus-failure cases rather than easy benchmark items.

## Safe Interpretation

The safest conclusion is:

- benchmark ambiguity is real but not dominant, even inside deliberately difficult hard-case slices;
- most audited hard errors remain clear benchmark items rather than collapsing into pure annotation noise;
- the current top-line model weakness is therefore unlikely to be explained solely by benchmark ambiguity.

At the same time, this should not be overstated:

- this is a `60`-case audit, not a full benchmark relabeling study;
- it currently reflects a single-reviewer ambiguity audit, not a formal two-expert agreement study;
- the borderline or ambiguous fraction is non-zero and should be acknowledged honestly.

## Rebuttal-Ready Wording

One safe sentence is:

“To assess whether the roughly 60% best MCQ score mainly reflects benchmark ambiguity, we manually audited 60 hard cases drawn from the Gemini-3-Flash-Preview error set, with oversampling of multi-model consensus failures. Even in this stress-tested slice, 68.3% of cases were judged clear and 78.3% were judged to keep the current gold label; in the hardest subset where all four selected models were wrong, the corresponding figures remain 73.3% and 70.0%, suggesting that current model errors cannot be explained primarily by annotation ambiguity alone.”
