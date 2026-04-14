# P3-light Subset Composition

## Scope

- Mining pool: cached November-only pool
- Pool size: `8200`
- GEMS budget: `820`
- Random draws: `100`
- Rare-category threshold: pool share <= `1.50%`

## Key Comparison

| Metric | GEMS | Uncertainty-only | Random mean ± std |
| --- | ---: | ---: | ---: |
| Unique categories | 19.000 | 18.000 | 19.380 ± 0.660 |
| Rare categories present | 8.000 | 7.000 | 8.380 ± 0.660 |
| Rare-item share | 0.072 | 0.077 | 0.071 ± 0.008 |
| Top-3 category share | 0.559 | 0.666 | 0.592 ± 0.015 |
| Normalized category entropy | 0.773 | 0.719 | 0.769 ± 0.012 |
| Unique regulations | 305.000 | 80.000 | 304.230 ± 7.180 |
| Mean uncertainty score | 4.232 | 9.652 | 3.579 ± 0.086 |
| Mean nearest-neighbor cosine | 0.825 | 0.926 | 0.887 ± 0.003 |
| P90 nearest-neighbor cosine | 0.918 | 0.994 | 0.983 ± 0.002 |

## Safe Reading

- GEMS has much lower within-subset redundancy than uncertainty-only (`0.825` vs `0.926` mean nearest-neighbor cosine).
- GEMS also keeps far higher regulation diversity than uncertainty-only (`305` vs `80` unique regulation references).
- Compared with random, GEMS achieves lower redundancy (`0.825` vs `0.887`) and slightly better category balance (`top-3 share 0.559` vs random `0.592`).
- This cached November analysis is best interpreted as subset-composition evidence for benchmark construction, not as an end-to-end benchmark reconstruction.
