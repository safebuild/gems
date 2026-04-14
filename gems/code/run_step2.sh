#!/bin/bash
set -euo pipefail

# ================= Configuration =================
INPUT_JSONL="${INPUT_JSONL:-../artifacts/november_8k_selection/llava_final_valid.jsonl}"

OUTPUT_NPY="${OUTPUT_NPY:-../artifacts/november_8k_selection/llava_final_embeddings_scores.npy}"
MODEL_PATH="${MODEL_PATH:-Qwen/Qwen2.5-VL-3B-Instruct}"

NUM_GPUS="${NUM_GPUS:-4}"
BATCH_SIZE="${BATCH_SIZE:-8}"

# 日志目录
LOG_DIR="${LOG_DIR:-logs_step2}"
mkdir -p "$LOG_DIR"
mkdir -p "$(dirname "$OUTPUT_NPY")"

# ===========================================

echo "========================================================"
echo "🚀 Start Step 2: Uncertainty Scoring (Robust Multi-GPU)"
echo "   Input:  $INPUT_JSONL"
echo "   Output: $OUTPUT_NPY"
echo "   Model:  $MODEL_PATH"
echo "   GPUs:   $NUM_GPUS"
echo "========================================================"

# 设置 PyTorch 显存优化参数，防止碎片化 OOM
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"

# 运行 Python 脚本
# 注意：这里不需要用 & 后台并行，因为你的 Python 脚本内部已经使用了 mp.Process 进行多进程管理
# 我们直接运行主进程即可，它会自己 spawn 出 8 个子进程

python step2_calc_uncertainty.py \
    --input_jsonl "$INPUT_JSONL" \
    --output_npy "$OUTPUT_NPY" \
    --model_path "$MODEL_PATH" \
    --batch_size "$BATCH_SIZE" \
    --num_gpus "$NUM_GPUS" \
    2>&1 | tee "$LOG_DIR/step2_execution.log"

echo "========================================================"
if [ -f "$OUTPUT_NPY" ]; then
    echo "✅ Step 2 Completed Successfully!"
    echo "   Scores saved to: $OUTPUT_NPY"
else
    echo "❌ Step 2 Failed! Check logs at $LOG_DIR/step2_execution.log"
fi
echo "========================================================"
