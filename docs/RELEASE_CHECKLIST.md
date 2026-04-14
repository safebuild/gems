# Release Checklist

## Dataset

- [ ] Export public image assets
- [x] Rewrite dataset image fields to relative paths
- [ ] Verify JSONL row counts and field schema
- [ ] Confirm no private mount paths remain

## Benchmark code

- [ ] Install dependencies from `benchmark/requirements.txt`
- [ ] Run one MCQ smoke test
- [ ] Run one description-eval smoke test
- [ ] Verify output paths in `benchmark/score/`

## GEMS code

- [ ] Verify core scripts import cleanly
- [ ] Confirm config paths in `gems/configs/`
- [ ] Check that no local-only checkpoint path is documented as mandatory

## Results and experiments

- [ ] Verify `benchmark/score/` is complete
- [ ] Verify rebuttal packages under `experiments/rebuttal/`
- [ ] Confirm analysis figures open correctly

## Repo hygiene

- [x] Add license placeholder
- [ ] Add citation / BibTeX
- [ ] Add model/API dependency disclosure
- [ ] Final scan for secrets, private paths, and personal notes
