# Experiments Package

This folder organizes experiment outputs into:

- `rebuttal/p0/`: month-stratified MCQ temporal analysis
- `rebuttal/p1/`: two-human judge audit package
- `rebuttal/p2/`: hard-case ambiguity audit package
- `rebuttal/p3/`: light GEMS subset-composition analysis

Regular experiment outputs are primarily stored under:

- [`../benchmark/score/`](../benchmark/score/)
- [`../benchmark/analysis_outputs/`](../benchmark/analysis_outputs/)

Raw benchmark generations were intentionally moved out of the git tree to keep the public repository smaller and cleaner. If needed, they can be released later as a separate artifact bundle.

This separation is intentional:

- benchmark-facing released results stay with the benchmark package
- rebuttal-only analyses stay grouped under `rebuttal/`

If you later want a stricter paper artifact layout, you can split this into `paper_main/` and `rebuttal/`, but the current structure is already publication-ready.
