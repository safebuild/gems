# Dataset Notes

Included files:

- `unisafe_benchmark_golden.jsonl`
- `unisafe_benchmark_golden_nov.jsonl`
- `unisafe_benchmark_golden_test.jsonl`
- `category.txt`

Current status:

- these JSONL files preserve the benchmark metadata and annotations;
- image-related fields have been normalized to release-relative placeholders such as `images/...`, `images/orig/...`, and `images/boxed/...`;
- image files are not bundled in this workspace yet.

To finalize the dataset release:

1. export the allowed image assets into the matching public relative directories, for example `images/`, `images/orig/`, and `images/boxed/`
2. spot-check several rows and re-run the benchmark loader
3. use [../../scripts/rewrite_dataset_paths.py](../../scripts/rewrite_dataset_paths.py) again if you regenerate the source metadata from the private workspace

Do not publish the current JSONL as a fully runnable dataset until the corresponding image files are uploaded.
