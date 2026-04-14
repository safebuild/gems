# P1 Kimi-K2.5 Two-Human Audit Findings

## Inputs

- single-review audit sheet: [p1-kimi-k2.5-judge-audit-filled.csv](p1-kimi-k2.5-judge-audit-filled.csv)
- merged two-human audit sheet: [p1-kimi-k2.5-judge-audit-two-human-filled.csv](p1-kimi-k2.5-judge-audit-two-human-filled.csv)
- combined agreement: [p1-kimi-k2.5-judge-audit-two-human-agreement.json](p1-kimi-k2.5-judge-audit-two-human-agreement.json)

## Main Result

This audit contains two human reviewers on the same 60 Kimi-K2.5 description cases.

Using the merged two-human audit sheet:

- judge-human hazard exact agreement: `90.0%`
- judge-human description-quality exact agreement: `65.0%`
- judge-human description-quality within-one agreement: `90.0%`
- judge-human description-quality mean absolute error: `0.50`

Human-human agreement:

- hazard exact agreement: `88.33%`
- description-quality exact agreement: `70.0%`
- description-quality within-one agreement: `96.67%`

For reference, the earlier single-review judge-human audit gave:

- hazard exact agreement: `88.33%`
- description-quality within-one agreement: `96.67%`

## Safe Interpretation

The safest summary is:

- a 60-case two-human audit supports that the released judge is directionally reliable;
- judge-human hazard agreement is close to human-human hazard agreement;
- the strongest discrepancies are still concentrated in the deliberately difficult conflict subset rather than spread uniformly across all cases.

This supports a practical reliability claim, not a perfect-fidelity claim.
