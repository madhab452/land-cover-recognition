# v21: ResNet-50, 3 seeds, 15 epochs, Kaggle GPU (final run)

| | |
|---|---|
| Kaggle notebook version | 21 |
| Run date | 2026-12-21 |
| Hardware | Kaggle Tesla T4 GPU (first GPU only) |
| Notebook | `land_cover.ipynb` in this folder (the notebook as pushed to Kaggle; it prints fewer log lines than the notebook in the repository root) |
| Output | `artifacts/` in this folder |

## Goal of this version

Final run: all 96,007 patches, 3 seeds, up to 15 epochs, with the extra evaluation (classification report, subset and Hamming accuracy, confusion matrices, ROC, error analysis, Grad-CAM) run on Kaggle itself.

## What changed from v20

Seeds 2 → 3 (42, 1337, 2026). Epochs 5 → 15 (early stopping, patience 7). The extra evaluation cells now run inside the notebook.

## Results

Test scores, mean ± std over 3 seeds:

| Input | Micro-F1 | Macro-F1 | mAP |
|---|---|---|---|
| Optical (S2) | 0.7516 ± 0.0064 | 0.6325 ± 0.0128 | 0.6906 ± 0.0136 |
| Radar (S1) | 0.6992 ± 0.0046 | 0.5692 ± 0.0043 | 0.6196 ± 0.0048 |
| Fused (S1 + S2) | 0.7561 ± 0.0015 | 0.6397 ± 0.0038 | 0.6980 ± 0.0031 |

Ensemble of the 3 seeds (test, with 95% bootstrap intervals): micro-F1 0.7662 / 0.7115 / 0.7684 and macro-F1 0.6517 / 0.5790 / 0.6520 for optical / radar / fused. Subset accuracy 0.3170 / 0.2619 / 0.3167.

Hypotheses:
- **H1 supported.** Optical − radar macro-F1 = +0.0728, interval [+0.0611, +0.0856].
- **H2 not supported.** Fused vs optical +0.0002 [−0.0103, +0.0097] (no difference). Fused vs radar +0.0730.
- **H3 not supported.** Sensitive classes proven 1 of 5 (only Permanent crops, loss 0.204). Robust classes proven 3 of 4 (Inland waters, Marine waters, Urban fabric).

## Comparison with v20

All scores rose. Radar gained most (macro-F1 +0.054). H1 and H2 keep their verdicts. H3 changed from supported to not supported. With 15 epochs, 2 of 3 radar runs and 1 of 3 fused runs show overfitting (train–validation gap 0.07 to 0.13). Details: [v20](../v20/VERSION_NOTE.md).

## Known limits

Fused is not better than optical, so the value of radar is only when optical is missing. Only 3 seeds. 20% of BigEarthNet. Labels come from CORINE.
