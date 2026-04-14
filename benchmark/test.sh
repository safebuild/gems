#!/bin/bash
set -euo pipefail

# Example 1: hosted API smoke test
python src/generate.py \
  --model openai/gpt-4o \
  --task mcq \
  --save smoke_gpt4o \
  --data data/unisafe_benchmark_golden_test.jsonl \
  --limit 3 \
  --max-workers 4

# Example 2: local or hosted vLLM smoke test
# In another terminal:
#   export VLLM_BASE_URL=http://localhost:8000/v1
#   export VLLM_API_KEY=EMPTY
#   vllm serve --model /path/to/model --port 8000 --served-model-name Qwen3-VL-32B-Instruct
python src/generate.py \
  --model hosted_vllm/Qwen3-VL-32B-Instruct \
  --task mcq \
  --save smoke_qwen3vl32b \
  --data data/unisafe_benchmark_golden_test.jsonl \
  --limit 3 \
  --max-workers 4

# Example 3: judge-based description evaluation
python src/generate.py \
  --model hosted_vllm/Qwen2.5-VL-7B-Instruct \
  --task description \
  --save smoke_qwen25vl7b \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --limit 3 \
  --max-workers 4

python src/eval.py \
  --model smoke_qwen25vl7b \
  --task description \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --judge-model openai/gpt-4o \
  --max-workers 8
