# P1 Kimi-K2.5 Judge Audit Findings

## Setup

This audit uses the manually filled Kimi-K2.5 description audit sheet:

- [p1-kimi-k2.5-judge-audit-filled.csv](p1-kimi-k2.5-judge-audit-filled.csv)

and the computed agreement summary:

- [p1-kimi-k2.5-judge-audit-agreement.json](p1-kimi-k2.5-judge-audit-agreement.json)
- [p1-kimi-k2.5-judge-audit-agreement.md](p1-kimi-k2.5-judge-audit-agreement.md)

The audit contains 60 manually reviewed description cases from Kimi-K2.5 outputs. This is a single-human audit; no second human scorer was available in the completed file.

## Main Finding

On this 60-case audit:

- judge-human exact agreement on hazard detection is `88.33%`
- judge-human exact agreement on description quality is `70.00%`
- judge-human agreement within one point on description quality is `96.67%`
- mean absolute error on description quality is `0.33`

By bucket:

- `HIGH_SCORE_REFERENCE`: hazard exact `100%`, quality within-one `100%`
- `LOW_SCORE_FAILURE`: hazard exact `100%`, quality within-one `100%`
- `MID_SCORE_BORDERLINE`: hazard exact `93.33%`, quality within-one `100%`
- `NO_HAZARD_CONFLICT`: hazard exact `60%`, quality within-one `86.67%`

## Safe Interpretation

The safe conclusion is:

- the released LLM-as-a-judge procedure is directionally reliable on a stress-tested manual audit;
- agreement is strong on ordinary high-score, low-score, and borderline cases;
- disagreement is concentrated in the deliberately difficult `No Hazard` conflict subset.

The safe conclusion is **not**:

- that the judge is perfect;
- that no benchmark ambiguity remains;
- that one human audit replaces a full inter-annotator agreement study.

## Rebuttal-Ready Wording

We added a 60-case manual audit of Kimi-K2.5 description outputs to check the released LLM-as-a-judge procedure. Judge-human agreement reaches 88.3% on hazard detection and 96.7% within one point on description quality, indicating that the free-form evaluation is directionally reliable on a stress-tested sample. The main disagreements are concentrated in the deliberately difficult `No Hazard` conflict subset, so we present the audit as evidence of practical reliability rather than as a claim of perfect judge fidelity.
