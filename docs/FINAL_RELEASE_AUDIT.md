# Final Release Audit

Date: 2026-04-12

## Decision

Current recommendation: **this repository is publishable in its current lightweight form**.

The previous blockers have been resolved:

1. the placeholder citation block in `README.md` was removed
2. provider-side raw error payloads in released result and score artifacts were normalized
3. leaked raw `<think>` traces in `benchmark/result/MiniCPM-V-4_5/mcq.jsonl` were removed before the raw generations were moved out of the git tree

There is no remaining release blocker in the staged repository.

## What was checked

The final audit confirmed the following:

- no absolute local filesystem paths remain
- no `author1`, `autosave`, or other internal-progress filenames remain
- no `__pycache__`, `.pyc`, or `.DS_Store` remain
- benchmark and GEMS entry-point docs are public-facing
- benchmark utility imports are complete under `benchmark/src/utils/`
- raw provider error strings such as `413 Request Entity Too Large`, `APIError`, and rate-limit text are no longer present in public artifacts
- raw `<think>` traces are no longer present in public artifacts

## Recommended public set

These are appropriate to keep in the first public GitHub release:

- `benchmark/data/`
- `benchmark/src/`
- `benchmark/scripts/`
- `benchmark/score/`
- `benchmark/analysis_outputs/`
- `benchmark/README.md`
- `benchmark/requirements.txt`
- `gems/code/`
- `gems/configs/`
- `gems/data/`
- `gems/artifacts/november_8k_selection/`
- `gems/README.md`
- `experiments/rebuttal/p0/`
- `experiments/rebuttal/p1/`
- `experiments/rebuttal/p2/`
- `experiments/rebuttal/p3/`
- `docs/`
- `scripts/`

## Size choices already applied

The repository is now about `90 MB`. The following items were intentionally moved out of the git tree into a local external-assets archive:

- raw benchmark generations under `benchmark/result/` (`14 MB`)
- `gems/artifacts/november_8k_selection/llava_final_embeddings.npy` (`64 MB`)
- `gems/data/SafeBuild_records_unimax_8k_Jul2Oct.json` (`26 MB`)
- `benchmark/score/` (`21 MB`)

This leaves the benchmark scores, analysis outputs, rebuttal packages, and lightweight GEMS artifacts inside the main repository.

If you later want to publish the omitted large assets, release them as separate downloadable files rather than adding them to the main git history.

## Remaining non-blocking caveat

Images are still referenced through normalized repo-relative placeholders such as `images/...`, but the image assets themselves are not yet included in this staged repository. This is acceptable for a code-first public release as long as the top-level README and dataset docs continue to state that images will be uploaded separately.

## Final recommendation

Publish now if your goal is to release the code, benchmark metadata, released scores, and experiment artifacts.

If you later want a fuller artifact release, the cleanest follow-ups are:

1. publish raw benchmark generations as a release asset bundle
2. publish the `64 MB` embedding matrix as a release asset
3. publish the `26 MB` Jul-Oct mining JSON as a release asset

## Bottom line

This staged repository is now clean enough for a public GitHub release, and the heaviest optional files have already been moved out of the main repo.
