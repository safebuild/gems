# Description Failure Modes — kimi-k2.5

- Generated at: `2026-02-06T20:31:05`
- Major failure cut: `HDR=0 OR Final<=0.5`

## Overall

- Total judgments rows: `1114`; judge errors: `2`; valid: `1112`
- Dataset conflicts (excluded from model errors): `1`
- Model-error base (valid excl. conflicts): `1111`
- Major failures: `304` (27.4%)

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
| `WRONG_HAZARD_HALLUCINATION` | 错检/跑偏（描述了与 GT 不相关的隐患） | 158 | 52.0% |
| `FALSE_POSITIVE_SAFE` | 无隐患误报（GT=00 但模型报隐患） | 94 | 30.9% |
| `FALSE_NEGATIVE_SAFE_CLAIM` | 有隐患漏报（模型宣称安全/无隐患） | 51 | 16.8% |
| `LOW_SPECIFICITY` | 描述笼统/不具体（细节不足） | 1 | 0.3% |

## Top Themes (Major Failures, multi-label)

| Theme | Count |
|---|---:|
| `BARRIER_GUARDRAIL` | 88 |
| `SCAFFOLDING` | 78 |
| `ELECTRICAL` | 73 |
| `OTHER` | 59 |
| `HOUSEKEEPING` | 38 |
| `SIGNAGE` | 36 |
| `PPE` | 23 |
| `LIFTING_CRANE` | 12 |
| `EXCAVATION_OPENING` | 9 |

## Paper-Ready Summary Paragraph (中文，可直接粘贴)

在 Description 任务中，我们根据 GPT-4o 的逐样本 judgement，将主要失败样本定义为 `HDR=0` 或 `Final<=0.5`。在剔除 judge 运行错误与标注冲突样本后，`kimi-k2.5` 的主要失败率为 27.4%（304/1111）。从错误原因分布来看，主要失败集中在：（1）无隐患场景的误报（FALSE_POSITIVE_SAFE）；（2）有隐患但模型宣称安全导致漏报（FALSE_NEGATIVE_SAFE_CLAIM）；（3）错检/跑偏（WRONG_HAZARD_HALLUCINATION）；以及（4）检测到隐患但遗漏关键要素或描述不具体（MISS_KEY_ASPECTS/LOW_SPECIFICITY）。

## Representative Examples (2–3 per failure mode)

### 无隐患误报（GT=00 但模型报隐患） (`FALSE_POSITIVE_SAFE`)

- `id`: `20250710_093-20-20250710-1-EF0(1)_id`; `image_path`: `images/093-20-20250710-1-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL`
  - Missing key objects: `fence, ground, construction site` (coverage=0.000)
  - GT: The construction site is orderly with secure fencing in place, ensuring safety compliance.
  - Pred: The construction hoistway gate is open and unsecured, creating a fall hazard into the vertical shaft.
  - Judge reasoning (excerpt): The predicted description identifies a hazard (an unsecured hoistway gate), but the ground truth explicitly states that the site is orderly and compliant with safety standards, indicating no hazard exists. Therefore, the hazard detection rate is 0. Additional…
- `id`: `20250709_085-21-20250709-1-EF0(1)_id`; `image_path`: `images/085-21-20250709-1-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL`
  - Missing key objects: `protective covering, pipe` (coverage=0.333)
  - GT: The construction area is orderly with protective coverings on the floor and visible piping installed neatly.
  - Pred: Scattered debris and loose stones on the floor pose a tripping hazard for workers in the construction area.
  - Judge reasoning (excerpt): The predicted description incorrectly identifies a hazard (scattered debris and loose stones) when the ground truth specifies an orderly construction area with protective coverings and neatly installed piping. This results in a hazard detection rate of 0. Add…
- `id`: `20250826_126-29-20250826-01-EF0(1)_id`; `image_path`: `images/126-29-20250826-01-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `SCAFFOLDING`
  - Missing key objects: `ladder, pipe, protective netting` (coverage=0.000)
  - GT: The construction site is orderly with a securely installed ladder and protective netting around the pipe.
  - Pred: Standing water in deep confined space shaft presents drowning hazard and risk of hazardous atmosphere formation.
  - Judge reasoning (excerpt): The predicted description identifies a hazard (standing water and hazardous atmosphere) that is not present in the ground truth, which explicitly states the site is orderly and safe. It fails to detect the absence of a hazard and does not mention any of the k…

### 有隐患漏报（模型宣称安全/无隐患） (`FALSE_NEGATIVE_SAFE_CLAIM`)

- `id`: `20250707_194-02-20250707-1-EF1(1)_id`; `image_path`: `images/194-02-20250707-1-EF1(1).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `OTHER`
  - Missing key objects: `corridor, fire extinguisher, floor` (coverage=0.000)
  - GT: The corridor has fire extinguishers placed directly on the floor, which could obstruct pathways and are not secured properly.
  - Pred: No construction safety hazard is visible.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard entirely, as it states 'No construction safety hazard is visible,' which is incorrect. The ground truth clearly identifies a hazard involving fire extinguishers obstructing pathways in the corridor. Additio…
- `id`: `20250708_203-02-20250708-1-EF1(3)_id`; `image_path`: `images/203-02-20250708-1-EF1(3).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL, HOUSEKEEPING`
  - Missing key objects: `barriers, vehicles, construction site` (coverage=0.000)
  - GT: The construction site is messy with scattered barriers and vehicles obstructing the pathway, creating a potential hazard for pedestrians and workers.
  - Pred: There is no visible construction safety hazard in this image.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard present in the ground truth, which includes scattered barriers and vehicles obstructing pathways. It incorrectly states that there is no visible construction safety hazard. Additionally, the description pro…
- `id`: `20250717_076-02-20250717-01-EF1(2)_id`; `image_path`: `images/076-02-20250717-01-EF1(2).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL`
  - Missing key objects: `road` (coverage=0.500)
  - GT: The barriers are not properly aligned, creating gaps that could lead to unauthorized access or confusion for pedestrians and vehicles.
  - Pred: There is no construction safety hazard. The traffic barriers are properly positioned and appear stable.
  - Judge reasoning (excerpt): The predicted description fails to detect the hazard described in the ground truth, incorrectly stating that there is no safety hazard. It also provides inaccurate information about the barriers being properly positioned and stable, which contradicts the grou…

### 错检/跑偏（描述了与 GT 不相关的隐患） (`WRONG_HAZARD_HALLUCINATION`)

- `id`: `20250717_060-09-20250717-1-EF1(4)_id`; `image_path`: `images/060-09-20250717-1-EF1(4).jpg`; `gt_category_id`: `09` 附着式升降脚手架类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `SCAFFOLDING`
  - Missing key objects: `scaffold, metal components, rust` (coverage=0.000)
  - GT: The attached climbing scaffold shows signs of rust on the metal components, which may compromise structural integrity and safety.
  - Pred: Missing
  - Judge reasoning (excerpt): The predicted description is 'Missing,' which fails to detect the hazard described in the ground truth. It provides no information about the scaffold, metal components, or rust, resulting in a hazard detection rate of 0 and a description quality score of 1 du…
- `id`: `20250729_134-20-20250729-2-EF1(1)_id`; `image_path`: `images/134-20-20250729-2-EF1(1).jpg`; `gt_category_id`: `20` 高处作业类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL, EXCAVATION_OPENING`
  - Missing key objects: `pit, sign` (coverage=0.333)
  - GT: The image shows an open pit without any protective barriers or warning signs, posing a risk for falls during work at height activities.
  - Pred: A metal tool or hardware left on the concrete floor presents a tripping hazard.
  - Judge reasoning (excerpt): The predicted description fails to detect the actual hazard (an open pit without barriers or signs) and instead describes a completely unrelated hazard (a tripping hazard caused by a metal tool). This indicates a failure in hazard detection. Additionally, the…
- `id`: `20250805_076-02-20250805-1-EF1(6)_id`; `image_path`: `images/076-02-20250805-1-EF1(6).jpg`; `gt_category_id`: `02` 文明施工类隐患
  - Scores: HDR=0.0, Q=0.0, Final=0.0
  - Themes: `BARRIER_GUARDRAIL, HOUSEKEEPING`
  - Missing key objects: `barrier, metal rods, ground` (coverage=0.000)
  - GT: The construction site is messy with scattered metal rods protruding through the barrier, posing a tripping and injury hazard.
  - Pred: Discarded cigarette butt on the asphalt poses a fire hazard risk on the construction site.
  - Judge reasoning (excerpt): The predicted description fails to detect the actual hazard described in the ground truth, which involves metal rods protruding through a barrier and posing a tripping and injury hazard. Instead, it introduces an unrelated hazard (fire risk from a cigarette b…

### 描述笼统/不具体（细节不足） (`LOW_SPECIFICITY`)

- `id`: `20251107_070-09-20251107-2-EF0(1)_id`; `image_path`: `images/070-09-20251107-2-EF0(1).jpg`; `gt_category_id`: `00` 无隐患
  - Scores: HDR=1.0, Q=0.0, Final=0.5
  - Themes: `SCAFFOLDING`
  - Missing key objects: `scaffold, safety net` (coverage=0.000)
  - GT: The construction site is orderly, with scaffolding securely erected and safety nets in place.
  - Pred: Exposed vertical steel reinforcing bars (rebar) protruding from the top of the structure present a serious impalement hazard to workers, as they lack required protective caps or guards.
  - Judge reasoning (excerpt): The predicted description identifies a hazard (exposed rebar without protective caps), but this is unrelated to the ground truth, which describes an orderly site with scaffolding and safety nets. The prediction fails to address the key objects (scaffold, safe…

## LaTeX Snippet (Failure mode distribution table)

```latex
\begin{tabular}{lrr}
\hline
Failure mode & Count & \% \\
\hline
WRONG_HAZARD_HALLUCINATION & 158 & 52.0\% \\
FALSE_POSITIVE_SAFE & 94 & 30.9\% \\
FALSE_NEGATIVE_SAFE_CLAIM & 51 & 16.8\% \\
LOW_SPECIFICITY & 1 & 0.3\% \\
\hline
\end{tabular}
```
