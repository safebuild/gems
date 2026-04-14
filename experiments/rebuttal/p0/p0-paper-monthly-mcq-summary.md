# P0 Monthly MCQ Analysis

Fixed-model monthly slice analysis on the released MCQ benchmark.

- Benchmark: paper-aligned mixed MCQ benchmark (`2200` items; source path omitted in public release)
- Stable-category threshold: at least `5` benchmark examples per analyzed month

## Benchmark Month Distribution

| Month | Benchmark N |
| --- | --- |
| 2025-07 | 953 |
| 2025-08 | 378 |
| 2025-09 | 245 |
| 2025-10 | 66 |
| 2025-11 | 558 |

## Result File Coverage

| Result File | Rows | Valid Rows | Errors | Row Coverage | Valid Coverage | Overall Accuracy | Accuracy On Valid Only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| InternVL3-8B | 2200 | 2200 | 0 | 100.00% | 100.00% | 38.55% | 38.55% |
| MiniCPM-V-4_5 | 2200 | 2200 | 0 | 100.00% | 100.00% | 33.91% | 33.91% |
| Qwen2.5-VL-7B-Instruct | 2200 | 2198 | 2 | 100.00% | 99.91% | 36.68% | 36.72% |
| Qwen3-VL-4B-Instruct | 2200 | 2200 | 0 | 100.00% | 100.00% | 33.77% | 33.77% |
| Qwen3-VL-8B-Instruct | 2200 | 2200 | 0 | 100.00% | 100.00% | 35.55% | 35.55% |
| claude-sonnet-4-5 | 2200 | 2182 | 18 | 100.00% | 99.18% | 48.32% | 48.72% |
| gemini-3-flash-preview | 2200 | 2197 | 3 | 100.00% | 99.86% | 55.82% | 55.89% |
| gemma-3-12b-it | 2200 | 2188 | 12 | 100.00% | 99.45% | 27.73% | 27.88% |
| glm-4.5v | 2200 | 2197 | 3 | 100.00% | 99.86% | 33.68% | 33.73% |
| glm-4.6v | 2200 | 2200 | 0 | 100.00% | 100.00% | 36.77% | 36.77% |
| gpt-4o | 2200 | 2192 | 8 | 100.00% | 99.64% | 34.32% | 34.44% |
| kimi-k2.5 | 2200 | 2155 | 45 | 100.00% | 97.95% | 48.73% | 49.74% |
| llava-1.5-7b-hf | 2200 | 2200 | 0 | 100.00% | 100.00% | 25.32% | 25.32% |
| qwen3-vl-235b-a22b-instruct | 2200 | 1884 | 316 | 100.00% | 85.64% | 40.55% | 47.35% |
| qwen3-vl-plus | 2200 | 2194 | 6 | 100.00% | 99.73% | 40.27% | 40.38% |

## InternVL3-8B

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 337 | 35.36% | 32.39% to 38.45% | 51.55% |
| 2025-08 | 378 | 378 | 0 | 150 | 39.68% | 34.88% to 44.69% | 53.35% |
| 2025-09 | 245 | 245 | 0 | 92 | 37.55% | 31.72% to 43.76% | 51.02% |
| 2025-10 | 66 | 66 | 0 | 22 | 33.33% | 23.16% to 45.34% | 47.84% |
| 2025-11 | 558 | 558 | 0 | 247 | 44.27% | 40.20% to 48.41% | 51.87% |

## MiniCPM-V-4_5

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 302 | 31.69% | 28.81% to 34.71% | 42.27% |
| 2025-08 | 378 | 378 | 0 | 133 | 35.19% | 30.54% to 40.13% | 43.77% |
| 2025-09 | 245 | 245 | 0 | 91 | 37.14% | 31.33% to 43.35% | 42.12% |
| 2025-10 | 66 | 66 | 0 | 18 | 27.27% | 18.00% to 39.04% | 33.81% |
| 2025-11 | 558 | 558 | 0 | 202 | 36.20% | 32.32% to 40.27% | 39.50% |

## Qwen2.5-VL-7B-Instruct

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 339 | 35.57% | 32.60% to 38.66% | 48.76% |
| 2025-08 | 378 | 377 | 1 | 135 | 35.71% | 31.05% to 40.67% | 47.35% |
| 2025-09 | 245 | 245 | 0 | 86 | 35.10% | 29.40% to 41.27% | 47.17% |
| 2025-10 | 66 | 66 | 0 | 20 | 30.30% | 20.55% to 42.22% | 47.11% |
| 2025-11 | 558 | 557 | 1 | 227 | 40.68% | 36.68% to 44.81% | 45.68% |

## Qwen3-VL-4B-Instruct

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 297 | 31.16% | 28.30% to 34.18% | 42.87% |
| 2025-08 | 378 | 378 | 0 | 137 | 36.24% | 31.56% to 41.21% | 44.25% |
| 2025-09 | 245 | 245 | 0 | 82 | 33.47% | 27.86% to 39.59% | 40.91% |
| 2025-10 | 66 | 66 | 0 | 22 | 33.33% | 23.16% to 45.34% | 42.38% |
| 2025-11 | 558 | 558 | 0 | 205 | 36.74% | 32.84% to 40.82% | 43.13% |

## Qwen3-VL-8B-Instruct

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 316 | 33.16% | 30.24% to 36.21% | 44.87% |
| 2025-08 | 378 | 378 | 0 | 144 | 38.10% | 33.34% to 43.09% | 46.59% |
| 2025-09 | 245 | 245 | 0 | 89 | 36.33% | 30.56% to 42.52% | 42.99% |
| 2025-10 | 66 | 66 | 0 | 16 | 24.24% | 15.51% to 35.81% | 37.14% |
| 2025-11 | 558 | 558 | 0 | 217 | 38.89% | 34.93% to 43.00% | 44.94% |

## claude-sonnet-4-5

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 940 | 13 | 442 | 46.38% | 43.23% to 49.55% | 50.16% |
| 2025-08 | 378 | 377 | 1 | 196 | 51.85% | 46.82% to 56.84% | 54.83% |
| 2025-09 | 245 | 244 | 1 | 125 | 51.02% | 44.79% to 57.22% | 49.73% |
| 2025-10 | 66 | 66 | 0 | 36 | 54.55% | 42.61% to 65.98% | 52.10% |
| 2025-11 | 558 | 555 | 3 | 264 | 47.31% | 43.20% to 51.46% | 52.23% |

## gemini-3-flash-preview

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 951 | 2 | 497 | 52.15% | 48.98% to 55.31% | 53.98% |
| 2025-08 | 378 | 378 | 0 | 227 | 60.05% | 55.04% to 64.87% | 58.76% |
| 2025-09 | 245 | 245 | 0 | 153 | 62.45% | 56.24% to 68.28% | 58.45% |
| 2025-10 | 66 | 66 | 0 | 40 | 60.61% | 48.55% to 71.50% | 56.33% |
| 2025-11 | 558 | 557 | 1 | 311 | 55.73% | 51.59% to 59.80% | 57.86% |

## gemma-3-12b-it

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 949 | 4 | 247 | 25.92% | 23.24% to 28.79% | 36.92% |
| 2025-08 | 378 | 376 | 2 | 106 | 28.04% | 23.75% to 32.77% | 37.12% |
| 2025-09 | 245 | 245 | 0 | 76 | 31.02% | 25.56% to 37.07% | 35.01% |
| 2025-10 | 66 | 66 | 0 | 13 | 19.70% | 11.89% to 30.84% | 30.00% |
| 2025-11 | 558 | 552 | 6 | 168 | 30.11% | 26.45% to 34.04% | 36.00% |

## glm-4.5v

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 952 | 1 | 291 | 30.54% | 27.69% to 33.53% | 43.54% |
| 2025-08 | 378 | 377 | 1 | 133 | 35.19% | 30.54% to 40.13% | 44.97% |
| 2025-09 | 245 | 245 | 0 | 87 | 35.51% | 29.78% to 41.68% | 40.86% |
| 2025-10 | 66 | 66 | 0 | 19 | 28.79% | 19.27% to 40.64% | 43.33% |
| 2025-11 | 558 | 557 | 1 | 211 | 37.81% | 33.89% to 41.91% | 43.51% |

## glm-4.6v

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 322 | 33.79% | 30.86% to 36.85% | 45.73% |
| 2025-08 | 378 | 378 | 0 | 139 | 36.77% | 32.07% to 41.74% | 47.17% |
| 2025-09 | 245 | 245 | 0 | 97 | 39.59% | 33.67% to 45.83% | 46.52% |
| 2025-10 | 66 | 66 | 0 | 17 | 25.76% | 16.75% to 37.43% | 40.95% |
| 2025-11 | 558 | 558 | 0 | 234 | 41.94% | 37.91% to 46.07% | 45.85% |

## gpt-4o

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 947 | 6 | 287 | 30.12% | 27.29% to 33.10% | 41.75% |
| 2025-08 | 378 | 377 | 1 | 143 | 37.83% | 33.09% to 42.82% | 45.72% |
| 2025-09 | 245 | 245 | 0 | 98 | 40.00% | 34.07% to 46.24% | 44.30% |
| 2025-10 | 66 | 65 | 1 | 18 | 27.27% | 18.00% to 39.04% | 44.51% |
| 2025-11 | 558 | 558 | 0 | 209 | 37.46% | 33.54% to 41.54% | 43.08% |

## kimi-k2.5

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 929 | 24 | 435 | 45.65% | 42.51% to 48.82% | 49.73% |
| 2025-08 | 378 | 372 | 6 | 194 | 51.32% | 46.30% to 56.32% | 52.44% |
| 2025-09 | 245 | 240 | 5 | 132 | 53.88% | 47.62% to 60.01% | 53.53% |
| 2025-10 | 66 | 65 | 1 | 33 | 50.00% | 38.27% to 61.73% | 53.57% |
| 2025-11 | 558 | 549 | 9 | 278 | 49.82% | 45.69% to 53.96% | 52.23% |

## llava-1.5-7b-hf

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 953 | 0 | 215 | 22.56% | 20.02% to 25.32% | 33.35% |
| 2025-08 | 378 | 378 | 0 | 104 | 27.51% | 23.25% to 32.22% | 37.70% |
| 2025-09 | 245 | 245 | 0 | 75 | 30.61% | 25.18% to 36.65% | 39.42% |
| 2025-10 | 66 | 66 | 0 | 14 | 21.21% | 13.08% to 32.51% | 30.95% |
| 2025-11 | 558 | 558 | 0 | 149 | 26.70% | 23.20% to 30.52% | 37.17% |

## qwen3-vl-235b-a22b-instruct

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 802 | 151 | 369 | 38.72% | 35.68% to 41.85% | 48.99% |
| 2025-08 | 378 | 326 | 52 | 160 | 42.33% | 37.45% to 47.36% | 51.11% |
| 2025-09 | 245 | 212 | 33 | 107 | 43.67% | 37.61% to 49.93% | 49.99% |
| 2025-10 | 66 | 56 | 10 | 28 | 42.42% | 31.24% to 54.44% | 50.63% |
| 2025-11 | 558 | 488 | 70 | 228 | 40.86% | 36.86% to 44.99% | 50.30% |

## qwen3-vl-plus

Stable categories used for category-controlled macro accuracy: `00, 01, 02, 20, 21`.

| Month | Benchmark N | Valid N | Errors | Correct | Accuracy | 95% Wilson CI | Stable Macro Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-07 | 953 | 948 | 5 | 351 | 36.83% | 33.83% to 39.94% | 48.62% |
| 2025-08 | 378 | 377 | 1 | 157 | 41.53% | 36.68% to 46.56% | 51.71% |
| 2025-09 | 245 | 245 | 0 | 100 | 40.82% | 34.85% to 47.07% | 45.11% |
| 2025-10 | 66 | 66 | 0 | 22 | 33.33% | 23.16% to 45.34% | 47.62% |
| 2025-11 | 558 | 558 | 0 | 256 | 45.88% | 41.79% to 50.03% | 48.33% |
