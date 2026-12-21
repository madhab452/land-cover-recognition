# Land-cover recognition when optical imagery is unavailable

Group 24 (Lumbini Bros) · BigEarthNet v2.0 · ResNet-50 · 3 seed(s) · 96,007 patches (100.0% of the archive)

## Settings

```json
{
  "data_root": "/kaggle/input/ben-v2-20pct-packed",
  "sample_fraction": 1.0,
  "sample_seed": 42,
  "sensors": [
    "optical",
    "radar",
    "fused"
  ],
  "seeds": [
    42,
    1337,
    2026
  ],
  "epochs": 15,
  "batch_size": 128,
  "lr": 0.001,
  "weight_decay": 0.0001,
  "lr_patience": 3,
  "early_stopping_patience": 7,
  "pretrained": true,
  "mixed_precision": true,
  "threshold": 0.5,
  "bootstrap_n": 1000,
  "num_workers": 4,
  "stats_max_samples": 512,
  "resume": true,
  "artifacts_dir": "/kaggle/working/artifacts"
}
```

## Fit check (training vs validation)

| sensor   |   seed |   epochs_completed |   best_epoch |   gap_micro_f1 | fit_flag        |
|:---------|-------:|-------------------:|-------------:|---------------:|:----------------|
| optical  |     42 |                 15 |           15 |         0.1105 | still improving |
| radar    |     42 |                 15 |           11 |         0.0735 | overfitting     |
| fused    |     42 |                 15 |           15 |         0.1249 | still improving |
| optical  |   1337 |                 15 |           15 |         0.129  | still improving |
| radar    |   1337 |                 15 |           11 |         0.0865 | overfitting     |
| fused    |   1337 |                 15 |           15 |         0.1228 | still improving |
| optical  |   2026 |                 15 |           15 |         0.1248 | still improving |
| radar    |   2026 |                 15 |           15 |         0.1169 | still improving |
| fused    |   2026 |                 15 |           13 |         0.1104 | overfitting     |

`gap_micro_f1` is micro-F1 on a fixed 2,000-patch slice of the training split minus validation micro-F1, at the best epoch. A large gap means overfitting. `fit_flag` is `overfitting` (validation loss rose for 2 epochs while training loss fell), `still improving` (the best epoch was the last one allowed) or `ok`.

## Test scores (mean ± std over seeds)

| model         | micro_f1        | macro_f1        | mAP             |
|:--------------|:----------------|:----------------|:----------------|
| Optical (S2)  | 0.7516 ± 0.0064 | 0.6325 ± 0.0128 | 0.6906 ± 0.0136 |
| Radar (S1)    | 0.6992 ± 0.0046 | 0.5692 ± 0.0043 | 0.6196 ± 0.0048 |
| Fused (S1+S2) | 0.7561 ± 0.0015 | 0.6397 ± 0.0038 | 0.6980 ± 0.0031 |

## Ensemble scores with 95 % bootstrap intervals

| model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
| Optical (S2)  |     0.7662 |     0.7638 |     0.7685 |     0.6517 |     0.6376 |     0.6648 | 0.7176 |
| Radar (S1)    |     0.7115 |     0.7087 |     0.7142 |     0.579  |     0.5657 |     0.5904 | 0.6412 |
| Fused (S1+S2) |     0.7684 |     0.7659 |     0.7708 |     0.652  |     0.6388 |     0.6634 | 0.7198 |

## Per-class results (ensemble over seeds)

| class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   loss_without_optical_lo |   loss_without_optical_hi |   loss_without_radar |
|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|--------------------------:|--------------------------:|---------------------:|
| Permanent crops                                                                        |      1126 |        0.515 |      0.319 |      0.523 |                  0.204 |                     0.171 |                     0.237 |                0.008 |
| Natural grassland and sparsely vegetated areas                                         |       445 |        0.366 |      0.2   |      0.374 |                  0.174 |                     0.127 |                     0.223 |                0.008 |
| Coastal wetlands                                                                       |        23 |        0.514 |      0.345 |      0.514 |                  0.169 |                    -0.013 |                     0.365 |                0     |
| Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.511 |      0.45  |      0.569 |                  0.119 |                     0.081 |                     0.156 |                0.058 |
| Broad-leaved forest                                                                    |      7305 |        0.771 |      0.698 |      0.779 |                  0.081 |                     0.073 |                     0.089 |                0.008 |
| Inland wetlands                                                                        |       899 |        0.535 |      0.483 |      0.549 |                  0.066 |                     0.037 |                     0.096 |                0.014 |
| Pastures                                                                               |      5410 |        0.75  |      0.691 |      0.756 |                  0.065 |                     0.056 |                     0.074 |                0.006 |
| Transitional woodland, shrub                                                           |      8128 |        0.685 |      0.614 |      0.679 |                  0.065 |                     0.057 |                     0.074 |               -0.007 |
| Coniferous forest                                                                      |      7776 |        0.856 |      0.798 |      0.859 |                  0.061 |                     0.055 |                     0.068 |                0.003 |
| Mixed forest                                                                           |      8720 |        0.823 |      0.768 |      0.825 |                  0.057 |                     0.051 |                     0.063 |                0.002 |
| Industrial or commercial units                                                         |       403 |        0.511 |      0.422 |      0.474 |                  0.051 |                     0.011 |                     0.092 |               -0.038 |
| Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.636 |      0.583 |      0.634 |                  0.051 |                     0.041 |                     0.061 |               -0.002 |
| Arable land                                                                            |      9939 |        0.84  |      0.797 |      0.842 |                  0.045 |                     0.039 |                     0.05  |                0.002 |
| Agro-forestry areas                                                                    |      2005 |        0.763 |      0.723 |      0.768 |                  0.045 |                     0.031 |                     0.059 |                0.006 |
| Complex cultivation patterns                                                           |      4358 |        0.649 |      0.6   |      0.645 |                  0.044 |                     0.033 |                     0.056 |               -0.005 |
| Urban fabric                                                                           |      2554 |        0.762 |      0.727 |      0.76  |                  0.032 |                     0.021 |                     0.044 |               -0.002 |
| Inland waters                                                                          |      3370 |        0.854 |      0.827 |      0.859 |                  0.032 |                     0.023 |                     0.04  |                0.005 |
| Marine waters                                                                          |      2370 |        0.978 |      0.956 |      0.98  |                  0.024 |                     0.019 |                     0.029 |                0.002 |
| Beaches, dunes, sands                                                                  |        30 |        0.065 |      0     |      0     |                  0     |                     0     |                     0     |               -0.065 |

## Hypotheses

| hypothesis                                                               | evidence                                                                   | verdict       |
|:-------------------------------------------------------------------------|:---------------------------------------------------------------------------|:--------------|
| H1: optical-only > radar-only                                            | macro-F1 delta +0.0728 [+0.0611, +0.0856]                                  | supported     |
| H2: fused > both single inputs                                           | vs optical +0.0002 [-0.0103, +0.0097]; vs radar +0.0730 [+0.0625, +0.0842] | not supported |
| H3: crops/pasture/shrub lose most, water/built-up least, without optical | sensitive classes proven 1/5, robust classes proven 3/4                    | not supported |

### H3 class by class (median loss without optical over all classes: +0.057)

| class                          | expected   |   support |   loss_without_optical |    lo |    hi | verdict      |
|:-------------------------------|:-----------|----------:|-----------------------:|------:|------:|:-------------|
| Arable land                    | sensitive  |      9939 |                  0.045 | 0.039 | 0.05  | contradicted |
| Permanent crops                | sensitive  |      1126 |                  0.204 | 0.171 | 0.237 | proven       |
| Pastures                       | sensitive  |      5410 |                  0.065 | 0.056 | 0.074 | not proven   |
| Complex cultivation patterns   | sensitive  |      4358 |                  0.044 | 0.033 | 0.056 | contradicted |
| Transitional woodland, shrub   | sensitive  |      8128 |                  0.065 | 0.057 | 0.074 | not proven   |
| Inland waters                  | robust     |      3370 |                  0.032 | 0.023 | 0.04  | proven       |
| Marine waters                  | robust     |      2370 |                  0.024 | 0.019 | 0.029 | proven       |
| Urban fabric                   | robust     |      2554 |                  0.032 | 0.021 | 0.044 | proven       |
| Industrial or commercial units | robust     |       403 |                  0.051 | 0.011 | 0.092 | not proven   |

## Classification report

Per class, at threshold 0.5. Full table: `classification_report.csv`.

| input         | average   |   precision |   recall |     f1 |   support |
|:--------------|:----------|------------:|---------:|-------:|----------:|
| Optical (S2)  | micro     |      0.805  |   0.731  | 0.7662 |     71601 |
| Optical (S2)  | macro     |      0.779  |   0.601  | 0.6517 |     71601 |
| Optical (S2)  | weighted  |      0.802  |   0.731  | 0.7622 |     71601 |
| Radar (S1)    | micro     |      0.7709 |   0.6606 | 0.7115 |     71601 |
| Radar (S1)    | macro     |      0.6813 |   0.5248 | 0.579  |     71601 |
| Radar (S1)    | weighted  |      0.7636 |   0.6606 | 0.7054 |     71601 |
| Fused (S1+S2) | micro     |      0.8051 |   0.735  | 0.7684 |     71601 |
| Fused (S1+S2) | macro     |      0.7249 |   0.6062 | 0.652  |     71601 |
| Fused (S1+S2) | weighted  |      0.8007 |   0.735  | 0.7642 |     71601 |

## Subset and Hamming accuracy

| input         |   subset_accuracy |   hamming_accuracy |   micro_f1 |   macro_f1 |
|:--------------|------------------:|-------------------:|-----------:|-----------:|
| Optical (S2)  |            0.317  |             0.9299 |     0.7662 |     0.6517 |
| Radar (S1)    |            0.2619 |             0.9158 |     0.7115 |     0.579  |
| Fused (S1+S2) |            0.3167 |             0.9303 |     0.7684 |     0.652  |

`subset_accuracy` counts a patch as right only if all 19 labels are right. `hamming_accuracy` is the share of single label decisions that are right.

## ROC-AUC (macro over classes)

| input         |   macro_auc |
|:--------------|------------:|
| Optical (S2)  |      0.944  |
| Radar (S1)    |      0.921  |
| Fused (S1+S2) |      0.9476 |

## Error analysis

Most frequent confusions: a patch where the first class was missed and the second class was predicted although absent.

| input         | missed_class                                                                           | predicted_instead                                                                      |   patches |   share_of_missed |
|:--------------|:---------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------|----------:|------------------:|
| Optical (S2)  | Transitional woodland, shrub                                                           | Land principally occupied by agriculture, with significant areas of natural vegetation |       305 |             0.104 |
| Optical (S2)  | Pastures                                                                               | Arable land                                                                            |       305 |             0.178 |
| Optical (S2)  | Land principally occupied by agriculture, with significant areas of natural vegetation | Transitional woodland, shrub                                                           |       290 |             0.118 |
| Optical (S2)  | Transitional woodland, shrub                                                           | Mixed forest                                                                           |       263 |             0.089 |
| Optical (S2)  | Transitional woodland, shrub                                                           | Complex cultivation patterns                                                           |       245 |             0.083 |
| Radar (S1)    | Mixed forest                                                                           | Broad-leaved forest                                                                    |       451 |             0.212 |
| Radar (S1)    | Coniferous forest                                                                      | Broad-leaved forest                                                                    |       443 |             0.231 |
| Radar (S1)    | Pastures                                                                               | Arable land                                                                            |       422 |             0.191 |
| Radar (S1)    | Transitional woodland, shrub                                                           | Arable land                                                                            |       419 |             0.116 |
| Radar (S1)    | Transitional woodland, shrub                                                           | Broad-leaved forest                                                                    |       379 |             0.105 |
| Fused (S1+S2) | Transitional woodland, shrub                                                           | Land principally occupied by agriculture, with significant areas of natural vegetation |       313 |             0.102 |
| Fused (S1+S2) | Transitional woodland, shrub                                                           | Mixed forest                                                                           |       302 |             0.099 |
| Fused (S1+S2) | Pastures                                                                               | Arable land                                                                            |       279 |             0.172 |
| Fused (S1+S2) | Land principally occupied by agriculture, with significant areas of natural vegetation | Transitional woodland, shrub                                                           |       264 |             0.106 |
| Fused (S1+S2) | Transitional woodland, shrub                                                           | Broad-leaved forest                                                                    |       256 |             0.084 |

Scores by number of true labels per patch:

| input         | true_labels   |   patches |   micro_f1 |   subset_accuracy |   empty_prediction |
|:--------------|:--------------|----------:|-----------:|------------------:|-------------------:|
| Optical (S2)  | 1             |      3669 |      0.918 |             0.871 |              0.001 |
| Optical (S2)  | 2             |      5164 |      0.782 |             0.38  |              0     |
| Optical (S2)  | 3             |      6882 |      0.77  |             0.243 |              0     |
| Optical (S2)  | 4+            |      8250 |      0.74  |             0.094 |              0     |
| Radar (S1)    | 1             |      3669 |      0.881 |             0.836 |              0.004 |
| Radar (S1)    | 2             |      5164 |      0.724 |             0.264 |              0.004 |
| Radar (S1)    | 3             |      6882 |      0.722 |             0.186 |              0.001 |
| Radar (S1)    | 4+            |      8250 |      0.68  |             0.068 |              0.001 |
| Fused (S1+S2) | 1             |      3669 |      0.918 |             0.867 |              0.002 |
| Fused (S1+S2) | 2             |      5164 |      0.783 |             0.378 |              0     |
| Fused (S1+S2) | 3             |      6882 |      0.77  |             0.239 |              0     |
| Fused (S1+S2) | 4+            |      8250 |      0.745 |             0.099 |              0     |

## Files

- `sample_patch_ids.csv`: the patches used
- `runs/<input>_seed<seed>/`: record, history, per-class table, best weights, test probabilities
- `classification_report.csv`, `classification_report_summary.csv`, `accuracy_extra.csv`, `confusion_19x19_<input>.csv`, `roc_auc.csv`, `error_confusions.csv`, `error_by_label_count.csv`
- `runs.csv`, `ci_overall.csv`, `class_sensor_loss.csv`, `hypothesis_scorecard.csv`, `hypothesis_classes.csv`
- `figures/`
