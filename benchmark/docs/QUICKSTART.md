# SafeBuild_Bench Quickstart

## Install

From the `benchmark/` directory:

```bash
pip install -r requirements.txt
```

## API setup

Set the provider credentials you need before running generation or judge-based evaluation:

```bash
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
export DASHSCOPE_API_KEY=...
```

## MCQ smoke test

```bash
python src/generate.py \
  --model openai/gpt-4o \
  --task mcq \
  --save smoke_gpt4o \
  --data data/unisafe_benchmark_golden_test.jsonl \
  --limit 3 \
  --max-workers 4

python src/eval.py \
  --model smoke_gpt4o \
  --task mcq \
  --data data/unisafe_benchmark_golden_test.jsonl \
  --max-workers 4
```

## Description smoke test

```bash
python src/generate.py \
  --model openai/gpt-4o \
  --task description \
  --save smoke_gpt4o_desc \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --limit 3 \
  --max-workers 4

python src/eval.py \
  --model smoke_gpt4o_desc \
  --task description \
  --data data/unisafe_benchmark_golden_nov.jsonl \
  --judge-model openai/gpt-4o \
  --max-workers 4
```

## Local vLLM example

In another terminal:

```bash
export VLLM_BASE_URL=http://localhost:8000/v1
export VLLM_API_KEY=EMPTY
vllm serve --model /path/to/model --port 8000 --served-model-name Qwen3-VL-32B-Instruct
```

Then run:

```bash
python src/generate.py \
  --model hosted_vllm/Qwen3-VL-32B-Instruct \
  --task mcq \
  --save smoke_qwen3vl32b \
  --data data/unisafe_benchmark_golden_test.jsonl \
  --limit 3 \
  --max-workers 4
```

## Outputs

- Predictions are written under `result/<save_name>/`
- Scores are written under `score/`

## Notes

- The release package includes metadata JSONL files but not the image assets themselves.
- Image paths already use repo-relative placeholders such as `images/...`.
- Upload the actual images under `data/images/`, `data/images/orig/`, and `data/images/boxed/` before expecting a fully runnable dataset release.
