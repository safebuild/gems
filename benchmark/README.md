# Benchmark Package

This folder contains the public benchmark release for SafeBuild-Bench.

## Contents

- `data/`: benchmark JSONL metadata and category definitions
- `src/`: generation, evaluation, dataset-construction, and cleanup code
- `score/`: released evaluation outputs
- `analysis_outputs/`: released plots, tables, and summaries
- `scripts/`: helper analysis scripts
- `docs/`: benchmark notes copied and cleaned from the working tree

Raw per-model generations are not tracked in this lightweight git release. If you later want to publish them, release them as a separate downloadable artifact rather than committing them into the main repository history.

## Dataset files

Main metadata files:

- `data/unisafe_benchmark_golden.jsonl`: main MCQ benchmark release
- `data/unisafe_benchmark_golden_nov.jsonl`: November description-oriented benchmark release
- `data/unisafe_benchmark_golden_test.jsonl`: additional test split metadata
- `data/category.txt`: category definitions

All image references have already been normalized to repo-relative paths such as:

- `images/<file>`
- `images/orig/<file>`
- `images/boxed/<file>`

The image assets themselves still need to be copied into the repository before a full public release.

## Environment setup

Install dependencies:

```bash
cd benchmark
pip install -r requirements.txt
```

The runner uses API-backed inference. Depending on the provider, you may need keys such as:

- `OPENAI_API_KEY`
- `DASHSCOPE_API_KEY`
- `VLLM_API_KEY`

## Benchmark runner entry points

- Generation: `src/generate.py`
- Evaluation: `src/eval.py`
- Dataset creation: `src/create_dataset.py`
- Duplicate cleanup: `src/cleanup_results.py`
- Config and prompts: `src/config.py`

## Minimal examples

Run MCQ generation:

```bash
cd benchmark
python src/generate.py \
  --model openai/gpt-4o \
  --task mcq \
  --save gpt-4o \
  --data data/unisafe_benchmark_golden.jsonl
```

Run MCQ evaluation:

```bash
cd benchmark
python src/eval.py \
  --model gpt-4o \
  --task mcq \
  --data data/unisafe_benchmark_golden.jsonl
```

Run description generation and evaluation:

```bash
cd benchmark
python src/generate.py \
  --model openai/gpt-4o \
  --task description \
  --save gpt-4o \
  --data data/unisafe_benchmark_golden_nov.jsonl

python src/eval.py \
  --model gpt-4o \
  --task description \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --judge-model openai/gpt-4o
```

You can also use the bundled shell wrappers:

- `run_openai.sh`
- `run_eval.sh`

## Release status

Already public-ready:

- benchmark metadata
- benchmark runner code
- released scores
- analysis outputs

Still pending before final publication:

1. copy cleaned public images into the expected `data/images/` folders
2. run a smoke test after the image release is in place
3. review docs for final wording, license, and usage constraints

If you refresh metadata from private sources, use [../scripts/rewrite_dataset_paths.py](../scripts/rewrite_dataset_paths.py) to normalize paths again.
