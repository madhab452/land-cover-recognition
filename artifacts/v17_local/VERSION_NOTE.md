# v17_local: 1% of the archive, 1 seed, 3 epochs, Mac CPU

| | |
|---|---|
| Matching Kaggle version | [17](../v17/VERSION_NOTE.md) (same notebook, same 960 patches); side by side in [`COMPARISON.md`](COMPARISON.md) |
| Run date | 2026-12-19, started 19:03, about 17 min including analysis |
| Hardware | Local Mac CPU, no data workers |
| Notebook | `land_cover.ipynb` in this folder, with the outputs of this run |
| Output | `artifacts/` in this folder |
| Not stored in git | `runs/` (checkpoints and test probabilities), `*.npy`, `sample_patch_ids.csv` (kept in the local `artifacts-2026-12-19_190310/` folder) |

## Goal of this version

Test the restored `sample_fraction` setting. Use a small share of the archive so a full run (all three inputs, analysis, figures) finishes in minutes, and see how the results look before spending hours on larger runs.

## What changed from the previous version

- `Config.sample_fraction` is back (it was removed after v14). It is the share of the 96,007-patch archive that is used. `Config.sample_seed = 42` fixes the subset, so every training seed trains on the same patches.
- The subset is stratified by split and rarest class, with at least one patch per cell, so the official geographic split is kept.
- Settings changed for this run: `sample_fraction = 0.01`, `seeds = (42,)`, `epochs = 3`.
- Everything else is as in v15.

## Settings

| Setting | Value |
|---|---|
| data | 960 patches (1.0% of 96,007): 476 train / 244 validation / 240 test, 19 classes |
| model | torchvision ResNet-50, ImageNet weights, first convolution adapted to 10 / 2 / 12 channels |
| seeds | 42 |
| epochs | 3 |
| batch size | 32 (CPU) |
| optimiser | AdamW, lr 1e-3, weight decay 1e-4 |
| threshold | 0.5 |
| bootstrap | 1,000 resamples over the 240 test patches |

## Results

| Input | Micro-F1 | Macro-F1 | mAP | Train time |
|---|---|---|---|---|
| Optical (S2) | 0.5035 | 0.3185 | 0.4644 | 784 s |
| Radar (S1) | 0.4252 | 0.2445 | 0.3962 | 109 s |
| Fused (S1 + S2) | 0.4816 | 0.3163 | 0.4067 | 118 s |

Hypothesis scorecard (95% bootstrap intervals over 240 test patches):

- **H1** supported: optical beats radar, macro-F1 +0.0740, interval [+0.0379, +0.1104].
- **H2** not supported: fused vs optical -0.0022, interval [-0.0365, +0.0323], so no clear difference. Fused vs radar +0.0718.
- **H3** supported in this run: Complex cultivation patterns, Pastures and Permanent crops are in the top 5 for loss without optical, and Marine waters and Urban fabric are among the most robust. The intervals are wide, so treat this with care.

## What we learned

- The pipeline runs end to end with `sample_fraction = 0.01`.
- Scores are far below the full-archive runs (v15 micro-F1 about 0.72). With 476 training patches and 3 epochs this is expected.
- The ranking is the same as in v15: optical and fused close together, radar lower. Fused is not above optical.
- 20 of the 57 per-class F1 values are exactly 0. The test set has only 1 positive patch for Beaches, dunes and sands and for Coastal wetlands, so rare-class results are not meaningful at this size.
- The optical input took 784 s and the other two about 110 s each. This is probably the cost of the first read from the archive on disk, but we did not check.

## Known limits

- 960 patches, 1 seed, 3 epochs. Not a result to report.
- Bootstrap intervals cover only 240 test patches.

## Next version

Kaggle v17 ran the same notebook (also on a CPU). See [`COMPARISON.md`](COMPARISON.md). Then raise `sample_fraction`, `epochs` and `seeds` step by step.
