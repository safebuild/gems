# Description Failure Modes — Qwen3-VL-4B-Instruct

- Generated at: `2026-02-06T20:31:06`
- Major failure cut: `HDR=0 OR Final<=0.5`

## Overall

- Total judgments rows: `1114`; judge errors: `0`; valid: `1114`
- Dataset conflicts (excluded from model errors): `0`
- Model-error base (valid excl. conflicts): `1114`
- Major failures: `495` (44.4%)

## Failure Mode Definitions (中文 + English tag)

- `EMPTY_PRED`：输出缺失/为空
- `FALSE_POSITIVE_SAFE`：无隐患误报（GT=00 但模型报隐患）
- `FALSE_NEGATIVE_SAFE_CLAIM`：有隐患漏报（模型宣称安全/无隐患）
- `WRONG_HAZARD_HALLUCINATION`：错检/跑偏（描述了与 GT 不相关的隐患）
- `MISS_KEY_ASPECTS`：检测到隐患但遗漏关键要素（不够全面）
- `LOW_SPECIFICITY`：描述笼统/不具体（细节不足）

## Failure Mode Distribution (Major Failures)

| Failure mode (EN) | 中文 | Count | % of major failures |
|---|---:|---:|---:|
| `FALSE_NEGATIVE_SAFE_CLAIM` | 有隐患漏报（模型宣称安全/无隐患） | 350 | 70.7% |
| `WRONG_HAZARD_HALLUCINATION` | 错检/跑偏（描述了与 GT 不相关的隐患） | 104 | 21.0% |
| `FALSE_POSITIVE_SAFE` | 无隐患误报（GT=00 但模型报隐患） | 39 | 7.9% |
| `LOW_SPECIFICITY` | 描述笼统/不具体（细节不足） | 2 | 0.4% |

## Top Themes (Major Failures, multi-label)

| Theme | Count |
|---|---:|
| `ELECTRICAL` | 147 |
| `SCAFFOLDING` | 145 |
| `BARRIER_GUARDRAIL` | 130 |
| `HOUSEKEEPING` | 125 |
| `SIGNAGE` | 113 |
| `OTHER` | 47 |
| `LIFTING_CRANE` | 28 |
| `EXCAVATION_OPENING` | 27 |
| `PPE` | 22 |

## Paper-Ready Summary Paragraph (中文，可直接粘贴)

在 Description 任务中，我们根据 GPT-4o 的逐样本 judgement，将主要失败样本定义为 `HDR=0` 或 `Final<=0.5`。在剔除 judge 运行错误与标注冲突样本后，`Qwen3-VL-4B-Instruct` 的主要失败率为 44.4%（495/1114）。从错误原因分布来看，主要失败集中在：（1）无隐患场景的误报（FALSE_POSITIVE_SAFE）；（2）有隐患但模型宣称安全导致漏报（FALSE_NEGATIVE_SAFE_CLAIM）；（3）错检/跑偏（WRONG_HAZARD_HALLUCINATION）；以及（4）检测到隐患但遗漏关键要素或描述不具体（MISS_KEY_ASPECTS/LOW_SPECIFICITY）。

## Representative Examples (2–3 per failure mode)

### 无隐患误报（GT=00 但模型报隐患） (`FALSE_POSITIVE_SAFE`)

- `id`: `20250720_062-02-20250720-10-EF0(1)_id`; `image_path`: `images/062-02-20250720-10-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `OTHER`
  - Missing key objects: `safety gate, pipe, wall` (coverage=0.000)
  - GT: The construction site is orderly with a safety gate in place, indicating compliance with safety measures.
  - Pred: Water is present on the floor, creating a slip hazard.
  - Judge reasoning (excerpt): The predicted description incorrectly identifies a hazard (water on the floor causing a slip hazard) when the ground truth specifies no hazard exists and highlights compliance with safety measures. Additionally, the predicted description does not mention any…
- `id`: `20251103_016-01-20251103-3-EF0(1)_id`; `image_path`: `images/016-01-20251103-3-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL, SCAFFOLDING, PPE`
  - Missing key objects: `helmet, scaffold, guardrail, safety net` (coverage=0.200)
  - GT: The construction site is orderly. Workers are wearing helmets and the scaffolding is securely erected with guardrails and safety nets in place.
  - Pred: The walkway is wet and slippery, posing a slip hazard for workers.
  - Judge reasoning (excerpt): The ground truth describes a safe construction site with no hazards, while the predicted description incorrectly identifies a slip hazard. This results in a hazard detection rate of 0. Additionally, the predicted description does not mention any of the key ob…
- `id`: `20250730_009-02-20250730-1-EF0(1)_id`; `image_path`: `images/009-02-20250730-1-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL`
  - Missing key objects: `walkway, guardrail` (coverage=0.000)
  - GT: The construction site is orderly with guardrails securely in place along the walkway.
  - Pred: The wet, muddy floor presents a slip hazard for workers and visitors.
  - Judge reasoning (excerpt): The predicted description identifies a slip hazard due to a wet, muddy floor, which is unrelated to the ground truth. The ground truth specifies an orderly site with guardrails securely in place along the walkway, indicating no hazard. The prediction incorrec…

### 有隐患漏报（模型宣称安全/无隐患） (`FALSE_NEGATIVE_SAFE_CLAIM`)

- `id`: `20250711_112-02-20250711-2-EF1(10)_id`; `image_path`: `images/112-02-20250711-2-EF1(10).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `HOUSEKEEPING`
  - Missing key objects: `cigarette butt, ground` (coverage=0.000)
  - GT: The site is messy with a cigarette butt discarded on the ground, indicating poor housekeeping practices.
  - Pred: No hazard present.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard entirely, incorrectly stating that no hazard is present despite the ground truth indicating poor housekeeping practices due to the discarded cigarette butt. The description provides no useful information or…
- `id`: `20250717_128-01-20250717-1-EF1(2)_id`; `image_path`: `images/128-01-20250717-1-EF1(2).jpg`; `gt_category_id`: `01` 安全管理类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `SIGNAGE`
  - Missing key objects: `flooring, gaps, equipment, barrels` (coverage=0.000)
  - GT: The area lacks appropriate safety signage to warn workers of potential hazards, and there are exposed gaps in the flooring that could lead to trips or falls.
  - Pred: There is no hazard.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard entirely, as it incorrectly states 'There is no hazard' despite the ground truth identifying clear hazards (lack of safety signage and exposed gaps in flooring). The description provides no useful or accura…
- `id`: `20250729_061-02-20250729-1-EF1(1)_id`; `image_path`: `images/061-02-20250729-1-EF1(1).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `HOUSEKEEPING`
  - Missing key objects: `debris, materials, floor` (coverage=0.000)
  - GT: The construction site is cluttered with scattered debris and materials, creating a tripping hazard and obstructing safe passage.
  - Pred: There is no hazard.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard entirely, as it incorrectly states 'There is no hazard' despite the ground truth describing a clear tripping hazard caused by debris and materials. The description provides no useful or accurate information…

### 错检/跑偏（描述了与 GT 不相关的隐患） (`WRONG_HAZARD_HALLUCINATION`)

- `id`: `20250709_009-01-20250709-2-EF1(1)_id`; `image_path`: `images/009-01-20250709-2-EF1(1).jpg`; `gt_category_id`: `01` 安全管理类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `SIGNAGE, ELECTRICAL`
  - Missing key objects: `power box, stairs, cables` (coverage=0.000)
  - GT: The power box lacks proper signage indicating electrical hazards, posing a safety risk to workers in the area.
  - Pred: The concrete floor has visible debris and stains, posing a slip hazard.
  - Judge reasoning (excerpt): The predicted description fails to detect the actual hazard related to the power box and electrical signage, instead describing an unrelated slip hazard involving debris on the concrete floor. This demonstrates a complete mismatch with the ground truth hazard…
- `id`: `20250924_168-10-20250924-2-EF1(1)_id`; `image_path`: `images/168-10-20250924-2-EF1(1).jpg`; `gt_category_id`: `10` 高处作业吊篮类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `ELECTRICAL, SCAFFOLDING`
  - Missing key objects: `cable, platform, building` (coverage=0.000)
  - GT: The cable securing the suspended platform is frayed, indicating potential structural weakness and risk of failure.
  - Pred: The concrete edge is rough and uneven, posing a slipping hazard for workers.
  - Judge reasoning (excerpt): The predicted description fails to detect the actual hazard involving the frayed cable and the suspended platform. Instead, it describes an unrelated hazard (rough and uneven concrete edge) that is not mentioned in the ground truth. This makes the hazard dete…
- `id`: `20250923_135-01-20250923-1-EF1(2)_id`; `image_path`: `images/135-01-20250923-1-EF1(2).jpg`; `gt_category_id`: `01` 安全管理类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `LIFTING_CRANE`
  - Missing key objects: `crane, stabilizer, ground` (coverage=0.000)
  - GT: The crane's stabilizer is placed on uneven and loose ground, which can compromise stability and safety during operation.
  - Pred: Slippery wet concrete and loose gravel on the floor pose a slip and fall hazard.
  - Judge reasoning (excerpt): The predicted description fails to detect the specific hazard described in the ground truth, which involves the crane's stabilizer on uneven and loose ground. Instead, it mentions a slip and fall hazard related to wet concrete and loose gravel, which is unrel…

### 描述笼统/不具体（细节不足） (`LOW_SPECIFICITY`)

- `id`: `20251112_005-21-20251112-10-EF1(5)_id`; `image_path`: `images/005-21-20251112-10-EF1(5).jpg`; `gt_category_id`: `21` 施工用电类隐患
  - Scores: HDR=1.0, Q=0.0, Final=0.5
  - Themes: `ELECTRICAL`
  - Missing key objects: `cement bags, electrical box, cable` (coverage=0.000)
  - GT: The construction site is orderly with materials neatly stacked and electrical equipment properly placed.
  - Pred: No hazard observed.
  - Judge reasoning (excerpt): The predicted description correctly identifies that no hazard exists, aligning with the ground truth. However, it provides no specific details about the construction site, key objects, or context, which significantly reduces its quality. It lacks any mention…
- `id`: `20251120_005-01-20251120-2-EF0(1)_id`; `image_path`: `images/005-01-20251120-2-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=1.0, Q=0.0, Final=0.5
  - Themes: `OTHER`
  - Missing key objects: `fire extinguisher, gauge` (coverage=0.000)
  - GT: The fire extinguisher appears to be in good condition, with the gauge indicating it is properly charged.
  - Pred: No hazard identified.
  - Judge reasoning (excerpt): The predicted description correctly identifies that there is no hazard, matching the ground truth. However, it provides no details about the key objects (fire extinguisher, gauge) or their condition, making it minimally useful and lacking in specificity.

## LaTeX Snippet (Failure mode distribution table)

```latex
\begin{tabular}{lrr}
\hline
Failure mode & Count & \% \\
\hline
FALSE_NEGATIVE_SAFE_CLAIM & 350 & 70.7\% \\
WRONG_HAZARD_HALLUCINATION & 104 & 21.0\% \\
FALSE_POSITIVE_SAFE & 39 & 7.9\% \\
LOW_SPECIFICITY & 2 & 0.4\% \\
\hline
\end{tabular}
```
