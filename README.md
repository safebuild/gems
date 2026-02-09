# GEMS: Graph-based Efficient Multimodal Data Selection

A three-stage pipeline for intelligent subset selection from large-scale multimodal (image + text) datasets. GEMS combines vision-language model embeddings, uncertainty estimation, and graph-based submodular optimization to select the most informative and diverse training samples.

## Pipeline Overview

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│   Step 1: Embed     │────▶│  Step 2: Uncertainty │────▶│  Step 3: Selection  │
│  Multimodal Fusion  │     │   Scoring (NLL)      │     │  Graph-based CELF   │
└─────────────────────┘     └─────────────────────┘     └─────────────────────┘
  Input JSONL + Images        Valid JSONL from S1         Embeddings + Scores
  ──▶ Fused Embeddings        ──▶ Per-sample NLL          ──▶ Selected Subset
       (.npy + .jsonl)             scores (.npy)               (.json)
```

### Step 1 — Multimodal Feature Extraction

Encodes each (image, text) sample into a fused embedding vector using a vision-language model. Supports multi-GPU parallel processing via chunk-based data parallelism with automatic checkpointing and merging.

**Supported encoders:**
- `qwen2vl` — Qwen2.5-VL (mean-pooled hidden states from separate image/text forward passes)
- `qwen3vl_embed` — Qwen3-VL-Embedding (single forward pass producing a unified embedding)
- `dummy` — Random vectors for testing

**Key script:** `stage1_transformers_checkpoint_dp.py`

### Step 2 — Uncertainty Scoring

Computes per-sample uncertainty by measuring the negative log-likelihood (NLL) of a VL model's response given each image–text pair. Higher NLL indicates the model is less certain about the sample, suggesting it carries more novel or challenging information.

**Key script:** `step2_calc_uncertainty.py`

### Step 3 — Graph-based Subset Selection (UniMax + CELF)

Builds a k-NN similarity graph over the embeddings using FAISS, then runs a submodular maximization algorithm (CELF / Lazy Greedy) that balances:
- **Diversity** — spreading influence across the graph to cover different regions of the data distribution
- **Informativeness** — prioritizing samples with higher uncertainty scores

**Key script:** `step3_selection.py`

## File Structure

| File | Description |
|------|-------------|
| `stage1_transformers_checkpoint_dp.py` | Step 1: chunk-based distributed embedding extraction with checkpoint/resume |
| `step2_calc_uncertainty.py` | Step 2: multi-GPU NLL uncertainty scoring |
| `step3_selection.py` | Step 3: UniMax graph-based CELF selection |
| `build_fused.py` | DataLoader-based fused embedding builder with AMP support |
| `encoders.py` | Multimodal encoder implementations (Qwen2.5-VL, Qwen3-VL-Embedding, Dummy) |
| `qwen3_vl_embedding.py` | Qwen3-VL-Embedding model and embedder class |
| `data_utils.py` | JSONL I/O utilities and `Sample` type definition |
| `graph_utils.py` | UniMax-style graph builder and influence/uncertainty scoring |
| `selection.py` | Greedy selection with per-class quota constraints |
| `run_step1.sh` | Launch Step 1 with multi-GPU parallelism |
| `run_step1_single.sh` | Launch Step 1 on a single GPU |
| `run_step1_merge.sh` | Merge Step 1 chunk outputs only |
| `run_step2.sh` | Launch Step 2 uncertainty scoring |

## Requirements

- Python 3.8+
- PyTorch (with CUDA)
- [Transformers](https://github.com/huggingface/transformers) (with Qwen2.5-VL / Qwen3-VL support)
- `qwen-vl-utils`
- NumPy, SciPy, FAISS (`faiss-gpu` recommended), Pillow, tqdm

## Usage

### Step 1 — Extract Embeddings

**Multi-GPU (4 GPUs):**

```bash
bash run_step1.sh
```

**Single GPU:**

```bash
bash run_step1_single.sh
```

Edit the configuration section at the top of each script to set paths and parameters:

```bash
INPUT_JSONL="path/to/your/data.jsonl"
IMAGE_ROOT=""                          # optional image root prefix
MODEL_PATH="Qwen/Qwen3-VL-Embedding-2B"
OUTPUT_NPY="features/embeddings.npy"
OUTPUT_JSONL="features/valid.jsonl"
NUM_GPUS=4
BATCH_SIZE=8
CHUNK_SIZE=1000
AMP_DTYPE="fp16"                       # none | fp16 | bf16
```

**Merge only** (if extraction already finished across multiple workers):

```bash
bash run_step1_merge.sh
```

### Step 2 — Compute Uncertainty Scores

```bash
bash run_step2.sh
```

Key parameters:

```bash
INPUT_JSONL="features/valid.jsonl"       # from Step 1
OUTPUT_NPY="features/scores.npy"
MODEL_PATH="Qwen/Qwen2.5-VL-3B-Instruct"
NUM_GPUS=4
BATCH_SIZE=8
```

### Step 3 — Run Selection

```bash
python step3_selection.py \
    --emb_path   features/embeddings.npy \
    --score_path features/scores.npy \
    --jsonl_path features/valid.jsonl \
    --output_path selected_data.json \
    --ratio 0.1 \
    --threshold 2.0
```

| Argument | Description | Default |
|----------|-------------|---------|
| `--emb_path` | Path to embeddings `.npy` from Step 1 | — |
| `--score_path` | Path to uncertainty scores `.npy` from Step 2 | — |
| `--jsonl_path` | Path to valid samples `.jsonl` from Step 1 | — |
| `--output_path` | Output JSON file with selected samples | — |
| `--ratio` | Fraction of data to select (e.g., `0.1` = 10%) | `0.1` |
| `--threshold` | Information saturation threshold for submodular gain | `2.0` |

## Input Data Format

Each line of the input JSONL file should be a JSON object containing at minimum:

```json
{
  "orig_image_path": "/absolute/path/to/image.jpg",
  "description": "A worker on scaffolding without a safety harness.",
  "rule": "GB 50484-2024 Section 8.3.1",
  "hazard_desc": "Worker at height without fall protection",
  "hazard_category": "fall_protection"
}
```

## Performance Notes

- **Step 1** uses `persistent_workers`, `pin_memory`, `prefetch_factor`, and AMP (fp16/bf16) for optimal GPU utilization.
- **Step 2** spawns one process per GPU via `torch.multiprocessing` and merges results with index-based sorting for correctness.
- **Step 3** uses FAISS GPU for fast k-NN graph construction and the CELF (Cost-Effective Lazy Forward) algorithm for near-linear submodular optimization.
- Chunk-based checkpointing in Step 1 enables fault-tolerant resumption — existing chunk files are automatically skipped on restart.

