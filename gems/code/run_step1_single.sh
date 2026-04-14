#!/bin/bash
set -euo pipefail

# --- 1. Configuration ---
INPUT_JSONL="${INPUT_JSONL:-}"
IMAGE_ROOT=""

MODEL_PATH="${MODEL_PATH:-Qwen/Qwen3-VL-Embedding-2B}"

OUTPUT_DIR="${OUTPUT_DIR:-../artifacts/november_8k_selection}"
OUTPUT_NPY="${OUTPUT_NPY:-$OUTPUT_DIR/llava_final_embeddings.npy}"
OUTPUT_JSONL="${OUTPUT_JSONL:-$OUTPUT_DIR/llava_final_valid.jsonl}"

# 单卡配置
GPU_ID=0
BATCH_SIZE=4
CHUNK_SIZE=1000

# DataLoader / AMP
NUM_WORKERS=8
PREFETCH_FACTOR=4
AMP_DTYPE="fp16"     # none|fp16|bf16

# 是否启用 flash-attn2（你环境装了就开）
USE_FLASH_ATTN=1     # 0/1

# 日志目录
LOG_DIR="logs_stage1_665_qwen3"
mkdir -p "$LOG_DIR"
mkdir -p "$(dirname "$OUTPUT_NPY")"

if [[ -z "$INPUT_JSONL" ]]; then
  echo "Set INPUT_JSONL to the raw November JSONL before running this script."
  exit 1
fi

echo "========================================================"
echo "🚀 Start Stage 1: Qwen3-VL-Embedding Feature Extraction (Single GPU)"
echo "   Input:  $INPUT_JSONL"
echo "   Root:   $IMAGE_ROOT"
echo "   Model:  $MODEL_PATH"
echo "   GPU:    $GPU_ID"
echo "   BS:     $BATCH_SIZE"
echo "   Chunk:  $CHUNK_SIZE"
echo "   Workers:$NUM_WORKERS"
echo "   Prefetch:$PREFETCH_FACTOR"
echo "   AMP:    $AMP_DTYPE"
echo "   FlashAttn:$USE_FLASH_ATTN"
echo "========================================================"

echo "--------------------------------------------------------"
echo "▶️  Running extraction on GPU $GPU_ID ..."
echo "   Log: $LOG_DIR/worker_${GPU_ID}.log"

CUDA_VISIBLE_DEVICES=$GPU_ID USE_FLASH_ATTN=$USE_FLASH_ATTN \
python -u stage1_transformers_checkpoint_dp.py \
  --input_jsonl "$INPUT_JSONL" \
  --image_root "$IMAGE_ROOT" \
  --output_npy "$OUTPUT_NPY" \
  --output_jsonl "$OUTPUT_JSONL" \
  --qwen_model_path "$MODEL_PATH" \
  --batch_size "$BATCH_SIZE" \
  --chunk_size_samples "$CHUNK_SIZE" \
  --chunk_offset 0 \
  --chunk_stride 1 \
  --encoder_type "qwen3vl_embed" \
  --num_workers "$NUM_WORKERS" \
  --prefetch_factor "$PREFETCH_FACTOR" \
  --amp_dtype "$AMP_DTYPE" \
  > "$LOG_DIR/worker_${GPU_ID}.log" 2>&1

echo "✅ Extraction finished!"

echo "--------------------------------------------------------"
echo "🔄 Starting Merge process..."
python -u stage1_transformers_checkpoint_dp.py \
  --input_jsonl "$INPUT_JSONL" \
  --output_npy "$OUTPUT_NPY" \
  --output_jsonl "$OUTPUT_JSONL" \
  --qwen_model_path "$MODEL_PATH" \
  --chunk_size_samples "$CHUNK_SIZE" \
  --merge_only \
  > "$LOG_DIR/merge.log" 2>&1

echo "========================================================"
echo "🎉 Stage 1 Complete!"
echo "   Embeddings saved to: $OUTPUT_NPY"
echo "   Valid jsonl saved to: $OUTPUT_JSONL"
echo "   Logs: $LOG_DIR"
echo "========================================================"
