#!/bin/bash
set -euo pipefail

MODEL_NAME="${MODEL_NAME:-openai/gpt-4o}"
SAVE_NAME="${SAVE_NAME:-gpt-4o}"

python src/generate.py \
  --model "$MODEL_NAME" \
  --task description \
  --save "$SAVE_NAME" \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --max-workers 4

python src/generate.py \
  --model "$MODEL_NAME" \
  --task mcq \
  --save "$SAVE_NAME" \
  --data data/unisafe_benchmark_golden.jsonl \
  --max-workers 4
