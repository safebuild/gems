#!/bin/bash
set -euo pipefail

# --- 1. Configuration ---
INPUT_JSONL="${INPUT_JSONL:-}"
IMAGE_ROOT=""
MODEL_PATH="${MODEL_PATH:-Qwen/Qwen3-VL-Embedding-2B}"

OUTPUT_DIR="${OUTPUT_DIR:-../artifacts/november_8k_selection}"
OUTPUT_NPY="${OUTPUT_NPY:-$OUTPUT_DIR/llava_final_embeddings.npy}"
OUTPUT_JSONL="${OUTPUT_JSONL:-$OUTPUT_DIR/llava_final_valid.jsonl}"

# 并行配置
NUM_GPUS=4
BATCH_SIZE=8
CHUNK_SIZE=1000

# ✅ 新增：DataLoader / AMP 配置（建议）
NUM_WORKERS=4          # 每进程 workers；2卡一般 4~8 都行
PREFETCH_FACTOR=4      # 预取倍数（workers>0 才生效）
AMP_DTYPE="fp16"       # none|fp16|bf16（建议 fp16；A100/H100 可 bf16）

if [[ -z "$INPUT_JSONL" ]]; then
  echo "Set INPUT_JSONL to the raw November JSONL before running this script."
  exit 1
fi


# --- 4. 执行合并 (Merge) ---
echo "--------------------------------------------------------"
echo "🔄 Starting Merge process..."

python -u stage1_transformers_checkpoint_dp.py \
  --input_jsonl "$INPUT_JSONL" \
  --output_npy "$OUTPUT_NPY" \
  --output_jsonl "$OUTPUT_JSONL" \
  --qwen_model_path "$MODEL_PATH" \
  --chunk_size_samples "$CHUNK_SIZE" \
  --merge_only

echo "========================================================"
echo "🎉 Stage 1 Complete!"
echo "   Embeddings saved to: $OUTPUT_NPY"
echo "========================================================"
