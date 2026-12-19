# v15: pilot run, ResNet-50, 1 seed, 3 epochs

| | |
|---|---|
| Kaggle notebook version | 15 (`madhab452/land-cover-recognition-without-optical-imagery`) |
| Run date | Not recorded. The output files are time-stamped 2026-12-11 09:02; pulled and pushed to GitHub on 2026-12-19 |
| Hardware | Kaggle CPU, 4 data workers. The log says `Device: cpu` (PyTorch 2.11.0+cpu); no GPU was used. Mixed precision is a no-op on CPU |
| Notebook | `land_cover.ipynb` in this folder (the exact Kaggle v15 source) |
| Output | `artifacts/` in this folder (figures, CSVs, `metrics.json`, `RESULTS.md`) |
| Local run of the same experiment | [`../v15_local/`](../v15_local/VERSION_NOTE.md); side by side in [`../v15_local/COMPARISON.md`](../v15_local/COMPARISON.md) |
| Not stored in git | `runs/` (checkpoints and test probabilities; kept locally in `kaggle_output_v15/`, which is git-ignored), `*.npy`, `sample_patch_ids.csv` |

## Goal of this version

Run the full experiment once on every patch of the 20% archive: ResNet-50 on optical, radar and fused inputs. This checks that the whole pipeline works from data loading to the hypothesis scorecard.

## What changed from the previous version

Compared with [v14](../v14/VERSION_NOTE.md), the experiment setting is the same (1 seed, 3 epochs, batch 32). The notebook code was cleaned up:

- removed `sample_fraction` and `archive_fraction`; the notebook always uses the full archive;
- removed `max_train`, `max_val` and `max_test`;
- removed the 600-patch probe references;
- each local run now gets its own timestamped artifacts folder.

All scores (micro-F1, macro-F1, mAP) and best epochs are identical to v14. Only the training times differ.

## Settings

| Setting | Value |
|---|---|
| data | 96,007 patches: 47,573 train / 24,469 validation / 23,965 test, 19 classes |
| model | torchvision ResNet-50, ImageNet weights, first convolution adapted to 10 / 2 / 12 channels |
| seeds | 42 (one seed) |
| epochs | 3 (early stopping and learning-rate drop cannot trigger) |
| batch size | 32 |
| optimiser | AdamW, lr 1e-3, weight decay 1e-4 |
| threshold | 0.5 for every class |
| bootstrap | 1,000 resamples over test patches |

## Results

| Input | Micro-F1 | Macro-F1 | mAP | Train time |
|---|---|---|---|---|
| Optical (S2) | 0.7228 | 0.5737 | 0.6455 | 3.1 h (11,078 s) |
| Radar (S1) | 0.6589 | 0.4996 | 0.5694 | 2.9 h (10,396 s) |
| Fused (S1 + S2) | 0.7243 | 0.5699 | 0.6439 | 3.3 h (11,701 s) |

Hypothesis scorecard (from `artifacts/hypothesis_scorecard.csv`):

- **H1** (optical beats radar): supported. Macro-F1 difference +0.0741, 95% interval [+0.0617, +0.0864].
- **H2** (fused beats both): not supported. Fused vs optical: -0.0038, interval [-0.0121, +0.0072], so no clear difference. Fused vs radar: +0.0703.
- **H3** (crops, pasture, shrub lose most without optical; water and built-up lose least): not supported. Only Pastures and Permanent crops hit the predicted top 5. The most robust classes include Industrial or commercial units, Marine waters and Urban fabric, which matches the prediction for water and built-up.

Radar reached its best epoch at 2, not 3.

## What we learned

- Optical is clearly better than radar, and the pipeline works end to end.
- Three epochs are too few. Fused should not be worse than optical once it has converged, so the H2 result is probably a training-length effect.
- Rare classes stay very weak. Beaches, dunes and sands (30 test patches) has F1 of 0.00 (optical), 0.00 (radar) and 0.06 (fused). Coastal wetlands (23 test patches) has F1 of 0.34 (optical), 0.06 (radar) and 0.38 (fused). The fixed 0.5 threshold and class imbalance probably contribute.
- With one seed there is no seed-to-seed variance. The intervals cover test patches only.

## Known limits

- Pilot only. Do not report these as final scores.
- Reduced settings are described in `SETTINGS.md`.
- Only ResNet-50. There is no custom CNN, confusion matrix, classification report, Grad-CAM or ROC curve yet.

## Next version

v16 (cancelled): `seeds = (42, 1337, 2026)`, `epochs = 30`, `batch_size = 128`, planned for a GPU. The times in this note are CPU times, so a real GPU should be much faster. First make sure the GPU is actually used. Then per-class validation thresholds and `pos_weight` (see `todo_note.pdf`).
