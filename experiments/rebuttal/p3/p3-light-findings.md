# P3-light Findings

## Main Result

On the cached November mining pool (`8200` items) at a matched `10%` budget (`820` items), full GEMS differs materially from simple uncertainty-only ranking.

Most importantly:

- GEMS has much lower within-subset redundancy than uncertainty-only  
  mean nearest-neighbor cosine: `0.825` vs `0.926`
- GEMS keeps far higher regulation diversity than uncertainty-only  
  unique regulation references: `305` vs `80`
- GEMS also produces a more balanced category mix than uncertainty-only  
  top-3 category share: `0.559` vs `0.666`

Compared with `100` matched-size random draws:

- GEMS still has lower redundancy  
  `0.825` vs `0.887 ± 0.003`
- GEMS also has slightly better category balance  
  top-3 category share `0.559` vs `0.592 ± 0.015`
- regulation diversity is essentially preserved at random level  
  `305` vs `304 ± 7`

## Safe Interpretation

The safe takeaway is:

- GEMS is not equivalent to uncertainty-only ranking
- on the available cached mining pool, GEMS achieves a better balance between informativeness and diversity than the simplest baselines
- this strengthens the data-selection part of the benchmark-construction story

What this does **not** show:

- a full end-to-end superiority claim for the final benchmark
- a July-November temporal coverage result
- a complete ablation over every possible baseline

## Rebuttal-Ready Sentence

One safe sentence is:

“On a cached November-only mining pool of 8.2K items at a matched 10% budget, full GEMS shows much lower within-subset redundancy than uncertainty-only ranking (0.825 vs 0.926 mean nearest-neighbor cosine), while preserving substantially broader regulation diversity (305 vs 80 unique regulation references) and a more balanced category mix (top-3 category share 0.559 vs 0.666). Relative to 100 matched-size random draws, GEMS also remains less redundant (0.825 vs 0.887 ± 0.003) with slightly better category balance.” 
