# SafeBuild Public Release

This repository stages the public release for **SafeBuild-Bench** and the **GEMS** subset-construction pipeline.

## Project summary

SafeBuild-Bench is a construction-safety benchmark for multimodal large language models, built from expert-verified construction-site imagery with temporal metadata and task-specific annotations. The repository also includes **GEMS**, a graph-enhanced multimodal subset-selection pipeline used to mine high-value candidates from large, redundant industrial image-text streams before expert verification.

The public package is organized so that most users can start from the benchmark, while users interested in benchmark construction can inspect the GEMS pipeline and cached mining artifacts.

## Highlights

- benchmark metadata for MCQ hazard identification and free-form hazard description
- released benchmark scores and analysis outputs
- public benchmark runner for generation and evaluation
- GEMS code for multimodal embedding, proxy uncertainty scoring, and graph-based subset selection
- rebuttal experiment packages (`P0`-`P3-light`) documenting follow-up quantitative analyses

## Repository layout

- `benchmark/`: benchmark metadata, runner code, released scores, and analysis outputs.
- `gems/`: GEMS mining code, configs, cached selection artifacts, and releaseable mining metadata.
- `experiments/`: rebuttal experiment packages (`P0`-`P3-light`) and their scripts/results.
- `docs/`: release notes and a final publication checklist.
- `scripts/`: one-off helper scripts used during release preparation.

## What is already included

- Benchmark JSONL metadata with normalized relative image paths such as `images/...`, `images/orig/...`, and `images/boxed/...`
- Public benchmark runner code for generation and evaluation
- Released benchmark score files under `benchmark/score/`
- Analysis outputs used in the paper and rebuttal
- Public-facing GEMS code and cached subset artifacts

## What is not included yet

- The actual image assets are not in this workspace yet.
- The repository is therefore not fully self-contained until the releaseable image set is copied into `benchmark/data/images/`.
- API-backed benchmarking still requires local environment setup and API keys.
- Large optional artifacts and raw benchmark generations are intentionally kept out of this git tree and can be published later as separate release assets if needed.

## Quick start

1. Read [benchmark/README.md](benchmark/README.md) for benchmark setup and execution.
2. Read [gems/README.md](gems/README.md) for the GEMS pipeline layout.
3. Read [experiments/README.md](experiments/README.md) for rebuttal experiment artifacts.
4. Review [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) before publishing.

## Suggested release flow

1. Copy cleaned public images into `benchmark/data/images/`, `benchmark/data/images/orig/`, and `benchmark/data/images/boxed/` as needed.
2. Install benchmark dependencies from `benchmark/requirements.txt`.
3. Run a small end-to-end benchmark smoke test.
4. Verify that sample dataset rows resolve image paths correctly.
5. Do a final pass on licensing, model access notes, and dataset release constraints.

## Notes

- Dataset paths have already been rewritten to repo-relative placeholders. Use [scripts/rewrite_dataset_paths.py](scripts/rewrite_dataset_paths.py) if you regenerate metadata from private sources.
- Large internal checkpoints, local caches, logs, and temporary annotation exports are intentionally excluded.
- The lightweight GitHub release omits raw benchmark generations and the largest cached mining artifacts; those can be attached later as separate downloadable assets if you decide to publish them.
- The benchmark package is the primary public entry point for most users.

## Citation

Citation metadata will be added here once the final paper record is finalized. If you publish this repository before the camera-ready metadata is available, keep this section as a plain note rather than a placeholder BibTeX entry.

## License and notice

See [LICENSE](LICENSE) and [NOTICE](NOTICE). The current release uses a conservative placeholder notice until the final public license and dataset terms are approved.
