#!/bin/bash
set -euo pipefail

MODEL_NAME="${MODEL_NAME:-hosted_vllm/InternVL3-8B}"
SAVE_NAME="${SAVE_NAME:-InternVL3-8B}"

python src/generate.py \
  --model "$MODEL_NAME" \
  --task description \
  --save "$SAVE_NAME" \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --max-workers 4

python src/eval.py \
  --model "$SAVE_NAME" \
  --task description \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --judge-model openai/gpt-4o \
  --max-workers 8

python src/generate.py \
  --model "$MODEL_NAME" \
  --task mcq \
  --save "$SAVE_NAME" \
  --data data/unisafe_benchmark_golden.jsonl \
  --max-workers 4

python src/eval.py \
  --model "$SAVE_NAME" \
  --task mcq \
  --data data/unisafe_benchmark_golden.jsonl \
  --max-workers 8
