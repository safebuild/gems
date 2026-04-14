# Public Release Notes

## What this staging area solves

The original workspace mixed together:

- benchmark runner code
- benchmark JSONL assets
- released model outputs and scores
- GEMS construction code and mining artifacts
- rebuttal-only experiment packages
- local logs, caches, and heavyweight training checkpoints

This staging area separates the public-facing components from the internal ones.

## What is included

- benchmark code and docs
- benchmark JSONL metadata
- benchmark results, scores, and analysis outputs
- GEMS core code and selected mining artifacts
- rebuttal experiment packages `P0-P3-light`

## What is intentionally excluded

- local logs
- `.DS_Store`
- `__pycache__`
- training checkpoints under `llamafactory/saves/`
- private image storage not present in this workspace
- the rebuttal workspace itself

## Remaining manual work before publication

1. Export the benchmark image set to a publishable relative path.
2. Upload the image assets into the expected relative layout (`images/`, `images/orig/`, `images/boxed/`) now referenced by the dataset metadata.
3. Re-run a smoke test of benchmark generation/evaluation on the rewritten dataset.
4. Add license, citation, and model-provider disclosure text if not already present in your target repo.
5. Do a final scan for private identifiers in configs, shell scripts, and docs.
