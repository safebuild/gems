# GEMS Package

This folder contains the public-facing **GEMS** subset-construction package used to build SafeBuild-Bench.

## What GEMS does

GEMS is a graph-enhanced multimodal selection pipeline for mining an informational core from large, redundant industrial image-text streams. In this release, the pipeline is exposed as three stages:

1. multimodal embedding extraction
2. proxy-model uncertainty scoring
3. graph-based subset selection

The released package is intended to make the benchmark-construction logic inspectable and partially reproducible without shipping every internal training artifact.

## Contents

- `code/`: core pipeline code and shell entry points
- `configs/`: training and fine-tuning configs referenced in the project
- `data/`: releaseable mining metadata, selected subsets, and summary files
- `artifacts/november_8k_selection/`: cached November `8.2K` mining-pool artifacts used in paper and rebuttal analyses

## Key entry points

- `code/run_step1.sh`: stage 1 wrapper for multimodal embedding extraction
- `code/run_step2.sh`: stage 2 wrapper for proxy uncertainty scoring
- `code/step3_selection.py`: stage 3 graph-based subset selection
- `code/build_fused.py`: fused multimodal embedding preparation
- `code/selection.py`: selection utilities used by the pipeline

## Minimal workflow

Stage 1: build embeddings

```bash
cd gems/code
INPUT_JSONL=/path/to/SafeBuild_records_unimax_8k_Jul2Oct.json \
OUTPUT_DIR=../artifacts/november_8k_selection \
MODEL_PATH=Qwen/Qwen3-VL-Embedding-2B \
bash run_step1.sh
```

Stage 2: compute uncertainty scores

```bash
cd gems/code
INPUT_JSONL=../artifacts/november_8k_selection/llava_final_valid.jsonl \
OUTPUT_NPY=../artifacts/november_8k_selection/llava_final_embeddings_scores.npy \
MODEL_PATH=Qwen/Qwen2.5-VL-3B-Instruct \
bash run_step2.sh
```

Stage 3: run subset selection

```bash
cd gems/code
python step3_selection.py \
  --emb_path /path/to/llava_final_embeddings.npy \
  --score_path ../artifacts/november_8k_selection/llava_final_embeddings_scores.npy \
  --jsonl_path ../artifacts/november_8k_selection/llava_final_valid.jsonl \
  --output_path ../data/unimax_selected_llava_nov_10.json \
  --ratio 0.1
```

## Data and release notes

- Image-related fields inside `data/` have already been normalized to relative placeholders such as `images/...`, `images/orig/...`, and `images/boxed/...`.
- The actual image assets are still expected to be released separately.
- The package keeps the artifacts needed to understand and inspect the released mining path, not every intermediate checkpoint from the original working directory.
- The largest Jul-Oct mining JSON and full embedding matrix were intentionally moved out of the git tree; if you need them for end-to-end reruns, publish them later as release assets or point users to a separate download.

## Deliberately excluded

- large training checkpoints under internal fine-tuning directories
- internal logs and temporary debug scripts
- local caches and desktop artifacts

## Release status

Already suitable for publication:

- core GEMS code path
- public configs
- mining metadata and selected subsets
- November `8.2K` cached artifacts used in follow-up analysis

Still worth checking before final publication:

1. add a dedicated dependency note for FAISS, SciPy, and PyTorch if you want fully reproducible setup instructions
2. review shell defaults for your preferred public hardware assumptions
3. do a final pass on comments and bilingual log strings if you want a more polished public code style
