# v14: first full-archive run, ResNet-50, 1 seed, 3 epochs

| | |
|---|---|
| Kaggle notebook version | 14 (`madhab452/land-cover-recognition-without-optical-imagery`) |
| Run date | Not recorded. The output files are time-stamped 2026-12-10 08:15 |
| Hardware | Kaggle CPU, 4 data workers. The log says `Device: cpu` (PyTorch 2.11.0+cpu); no GPU was used. Mixed precision is a no-op on CPU |
| Total run time | 37,232 s (10.3 h), from the Kaggle log |
| Notebook | `land_cover.ipynb` in this folder (the exact Kaggle v14 source) |
| Output | `artifacts/` in this folder |
| Not stored in git | `runs/` (checkpoints and test probabilities), `*.npy`, `sample_patch_ids.csv` |

## Goal of this version

Run the full experiment once on every patch of the 20% archive, on Kaggle (CPU): ResNet-50 on optical, radar and fused inputs. This is the first run of the whole pipeline on all 96,007 patches.

## What changed from the previous version

Earlier versions produced no results (only v3, a small smoke test, did) and are not kept here. For v14 the notebook still has the sampling settings that v15 removes:

- `sample_fraction = 1.0` and `archive_fraction = 0.2`, so "1.0" means the whole 20% archive;
- `max_train`, `max_val` and `max_test` (all `None`, so no cap);
- text and comments that still refer to the 600-patch local probe.

## Settings

| Setting | Value |
|---|---|
| data | 96,007 patches: 47,573 train / 24,469 validation / 23,965 test, 19 classes |
| model | torchvision ResNet-50, ImageNet weights, first convolution adapted to 10 / 2 / 12 channels |
| seeds | 42 (one seed) |
| epochs | 3 |
| batch size | 32 |
| optimiser | AdamW, lr 1e-3, weight decay 1e-4 |
| threshold | 0.5 for every class |
| bootstrap | 1,000 resamples over test patches |

## Results

| Input | Micro-F1 | Macro-F1 | mAP | Train time |
|---|---|---|---|---|
| Optical (S2) | 0.7228 | 0.5737 | 0.6455 | 3.2 h (11,568 s) |
| Radar (S1) | 0.6589 | 0.4996 | 0.5694 | 3.1 h (11,003 s) |
| Fused (S1 + S2) | 0.7243 | 0.5699 | 0.6439 | 3.3 h (11,983 s) |

Hypothesis scorecard: H1 supported (macro-F1 +0.0741, interval [+0.0617, +0.0864]). H2 not supported (fused vs optical -0.0038, interval [-0.0121, +0.0072]). H3 not supported. Same verdicts as v15.

## What we learned

- This run gave the same picture as v15, so the result does not depend on the code clean-up.
- Radar reached its best epoch at 2 of 3.

## Known limits

- Pilot only: 1 seed, 3 epochs. See v15 for the full list.

## Next version

v15: code clean-up only, same setting.
