# P1 Rebuttal Package

## What P1 measures

P1 is a manual audit of the free-form description judge. It does not redefine the benchmark score. It checks whether the released LLM-as-a-judge pipeline is directionally reliable on a stress-tested sample.

This package includes:

- a single-human Kimi-K2.5 description audit
- a merged two-human audit on the same 60 cases
- agreement summaries and rebuttal-ready findings
- a local audit UI for reproducing the manual review workflow

## Main result to cite

The strongest result is the two-human audit on the same 60 Kimi-K2.5 description cases.

- judge-human hazard exact agreement: `90.00%`
- judge-human description-quality exact agreement: `65.00%`
- judge-human description-quality within-one agreement: `90.00%`
- description-quality mean absolute error: `0.50`

Human-human agreement:

- hazard exact agreement: `88.33%`
- description-quality exact agreement: `70.00%`
- description-quality within-one agreement: `96.67%`

This supports a practical reliability claim for the released judge, not a perfect-fidelity claim.

## Files to keep

- `p1-kimi-k2.5-judge-audit-filled.csv`: single-review filled audit sheet
- `p1-kimi-k2.5-judge-audit-agreement.json`
- `p1-kimi-k2.5-judge-audit-agreement.md`
- `p1-kimi-k2.5-judge-audit-findings.md`
- `p1-kimi-k2.5-judge-audit-two-human-filled.csv`
- `p1-kimi-k2.5-judge-audit-two-human-agreement.json`
- `p1-kimi-k2.5-judge-audit-two-human-agreement.md`
- `p1-kimi-k2.5-two-human-findings.md`
- `p1_score_judge_audit.py`
- `audit_ui.html`
- `build_audit_ui.py`

## Recommended rebuttal wording

We added a 60-case two-human audit of Kimi-K2.5 description outputs. Across the two human reviewers, judge-human agreement is 88.3%-90.0% on hazard detection and 90.0%-96.7% within one point on description quality, while human-human agreement reaches 88.3% and 96.7%, respectively. This indicates that the released free-form evaluation is directionally reliable on a stress-tested sample, with disagreements concentrated in deliberately difficult cases rather than spread uniformly across the benchmark.
