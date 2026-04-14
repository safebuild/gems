# Description Failure Modes — Compare

- Generated at: `2026-02-06T20:31:06`
- Major failure cut: `HDR=0 OR Final<=0.5` (excluding judge errors & dataset conflicts)

## Overall (major failure rate)

| Model | Base | Major failures | Major failure rate |
|---|---:|---:|---:|
| `kimi-k2.5` | 1111 | 304 | 27.4% |
| `Qwen3-VL-4B-Instruct` | 1114 | 495 | 44.4% |

## Top Failure Modes (within major failures)

### `kimi-k2.5`
- `WRONG_HAZARD_HALLUCINATION`：158 (52.0%) — 错检/跑偏（描述了与 GT 不相关的隐患）
- `FALSE_POSITIVE_SAFE`：94 (30.9%) — 无隐患误报（GT=00 但模型报隐患）
- `FALSE_NEGATIVE_SAFE_CLAIM`：51 (16.8%) — 有隐患漏报（模型宣称安全/无隐患）

### `Qwen3-VL-4B-Instruct`
- `FALSE_NEGATIVE_SAFE_CLAIM`：350 (70.7%) — 有隐患漏报（模型宣称安全/无隐患）
- `WRONG_HAZARD_HALLUCINATION`：104 (21.0%) — 错检/跑偏（描述了与 GT 不相关的隐患）
- `FALSE_POSITIVE_SAFE`：39 (7.9%) — 无隐患误报（GT=00 但模型报隐患）
