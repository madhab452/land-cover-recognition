# v20: ResNet-50, 2 seeds, 5 epochs, Kaggle GPU, plus extra evaluation

| | |
|---|---|
| Kaggle notebook version | 20 |
| Run date | 2026-12-21 (download of the run) |
| Hardware | Kaggle Tesla T4 GPU |
| Notebook | `land_cover.ipynb` in the repository root (the extra evaluation cells were added after the run) |
| Output | `artifacts/` in this folder |

## Goal of this version

First GPU run with all patches (96,007), 2 seeds and 5 epochs, with the fit check (training vs validation).

## What changed from the previous version

Training: GPU, batch 128, 2 seeds, 5 epochs, fit check added.
Evaluation (added later, computed on this machine from the saved `test_probs.npy` and `best.pt` of v20, no retraining): classification report, subset and Hamming accuracy, confusion matrices (2 × 2 per class and 19 × 19), ROC curves, error analysis, Grad-CAM.

## Settings

| Setting | Value |
|---|---|
| seeds | 42, 1337 |
| epochs | 5 |
| batch size | 128 |
| learning rate | 1e-3 (AdamW) |

## Results

Test scores, mean ± std over 2 seeds:

| Input | Micro-F1 | Macro-F1 | mAP |
|---|---|---|---|
| Optical (S2) | 0.7407 ± 0.0012 | 0.6081 ± 0.0164 | 0.6769 ± 0.0201 |
| Radar (S1) | 0.6661 ± 0.0042 | 0.5154 ± 0.0135 | 0.5920 ± 0.0006 |
| Fused (S1 + S2) | 0.7394 ± 0.0044 | 0.6010 ± 0.0032 | 0.6789 ± 0.0033 |

H1 supported. H2 not supported. H3 supported. Full tables and figures: `artifacts/RESULTS.md`, `artifacts/figures/`.

## What we learned

Four of six runs were still improving at epoch 5, so more epochs should help. Subset accuracy is low for all inputs (0.24 to 0.30), because a patch counts only if all labels are right.

## Known limits

Only 2 seeds and 5 epochs. Not the final run. No from-scratch CNN (dropped from the plan).

## Next version

Final run with more epochs and 3 seeds; re-run the notebook on Kaggle so that the new cells run there too.
