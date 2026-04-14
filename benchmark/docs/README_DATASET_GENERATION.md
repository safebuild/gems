# SafeBuild_Bench Dataset Generation

The public release already includes the final benchmark metadata under `benchmark/data/`, so most users do not need to regenerate the mixed dataset.

If you want to inspect or rerun the mixing logic:

```bash
python src/create_dataset.py --help
```

The generator merges the July-October and November benchmark sources, deduplicates by ID, and produces mixed MCQ and description subsets with translated category labels and confusion-based option construction.

Use [dataset_generation.md](dataset_generation.md) for the method-level notes. Treat the generated mixed files as optional derived artifacts rather than required entry points for the public benchmark release.
