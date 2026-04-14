# P3-light Rebuttal Package

## P3-light 做了什么

P3-light 是一个基于现有缓存 mining artifacts 的轻量组成分析。

它不重跑训练，也不重建完整 benchmark，而是在同一预算下比较：

- `full GEMS`
- `uncertainty-only`
- `random`

本次分析范围限定为：

- cached November-only mining pool
- pool size: `8200`
- selection budget: `820` (`10%`)

## 当前主要结果

最适合 rebuttal 使用的结果是：

- GEMS 的 within-subset redundancy 明显低于 uncertainty-only  
  `0.825` vs `0.926` mean nearest-neighbor cosine
- GEMS 的 regulation diversity 远高于 uncertainty-only  
  `305` vs `80` unique regulation references
- 与 random 相比，GEMS 也有更低冗余  
  `0.825` vs `0.887 ± 0.003`
- 与 random 相比，GEMS 的类别分布更均衡  
  top-3 category share `0.559` vs `0.592 ± 0.015`

因此，这个版本最稳妥支持的结论是：

- GEMS 不是简单地退化成 uncertainty-only 选样
- 在现有缓存池上，GEMS 确实实现了更好的“信息性与多样性平衡”
- 这个证据适合支持 benchmark-construction subset quality，而不应被写成完整 end-to-end benchmark superiority

## 不该过度表述的地方

- 这是 `November-only` cached pool，不是完整 July-November benchmark reconstruction
- 当前没有包含 diversity-only baseline
- 它是 subset-composition evidence，不是重新训练后的下游性能比较

## 主要文件

- [p3-light-subset-composition.md](p3-light-subset-composition.md)
- [p3-light-subset-composition.json](p3-light-subset-composition.json)
- [p3-light-findings.md](p3-light-findings.md)
