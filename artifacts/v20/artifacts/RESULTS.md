# Land-cover recognition when optical imagery is unavailable

Group 24 (Lumbini Bros) · BigEarthNet v2.0 · ResNet-50 · 2 seed(s) · 96,007 patches (100.0% of the archive)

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
    1337
  ],
  "epochs": 5,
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
| optical  |     42 |                  5 |            5 |         0.0497 | still improving |
| radar    |     42 |                  5 |            4 |         0.0426 | ok              |
| fused    |     42 |                  5 |            4 |         0.0377 | ok              |
| optical  |   1337 |                  5 |            5 |         0.0428 | still improving |
| radar    |   1337 |                  5 |            5 |         0.0421 | still improving |
| fused    |   1337 |                  5 |            5 |         0.0432 | still improving |

`gap_micro_f1` is micro-F1 on a fixed 2,000-patch slice of the training split minus validation micro-F1, at the best epoch. A large gap means overfitting. `fit_flag` is `overfitting` (validation loss rose for 2 epochs while training loss fell), `still improving` (the best epoch was the last one allowed) or `ok`.

## Test scores (mean ± std over seeds)

| model         | micro_f1        | macro_f1        | mAP             |
|:--------------|:----------------|:----------------|:----------------|
| Optical (S2)  | 0.7407 ± 0.0012 | 0.6081 ± 0.0164 | 0.6769 ± 0.0201 |
| Radar (S1)    | 0.6661 ± 0.0042 | 0.5154 ± 0.0135 | 0.5920 ± 0.0006 |
| Fused (S1+S2) | 0.7394 ± 0.0044 | 0.6010 ± 0.0032 | 0.6789 ± 0.0033 |

## Ensemble scores with 95 % bootstrap intervals

| model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
| Optical (S2)  |     0.753  |     0.7504 |     0.7555 |     0.6187 |     0.6047 |     0.6316 | 0.701  |
| Radar (S1)    |     0.6763 |     0.6735 |     0.6793 |     0.5279 |     0.5157 |     0.5399 | 0.6112 |
| Fused (S1+S2) |     0.7495 |     0.747  |     0.752  |     0.6085 |     0.594  |     0.6209 | 0.6983 |

## Per-class results (ensemble over seeds)

| class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   loss_without_optical_lo |   loss_without_optical_hi |   loss_without_radar |
|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|--------------------------:|--------------------------:|---------------------:|
| Natural grassland and sparsely vegetated areas                                         |       445 |        0.317 |      0.07  |      0.333 |                  0.263 |                     0.211 |                     0.314 |                0.016 |
| Broad-leaved forest                                                                    |      7305 |        0.77  |      0.579 |      0.77  |                  0.19  |                     0.18  |                     0.2   |               -0.001 |
| Transitional woodland, shrub                                                           |      8128 |        0.652 |      0.501 |      0.667 |                  0.167 |                     0.157 |                     0.177 |                0.015 |
| Permanent crops                                                                        |      1126 |        0.52  |      0.222 |      0.371 |                  0.149 |                     0.111 |                     0.185 |               -0.149 |
| Inland wetlands                                                                        |       899 |        0.523 |      0.396 |      0.531 |                  0.135 |                     0.105 |                     0.167 |                0.009 |
| Pastures                                                                               |      5410 |        0.727 |      0.637 |      0.737 |                  0.101 |                     0.09  |                     0.111 |                0.01  |
| Agro-forestry areas                                                                    |      2005 |        0.755 |      0.662 |      0.762 |                  0.1   |                     0.083 |                     0.116 |                0.006 |
| Coastal wetlands                                                                       |        23 |        0.357 |      0.276 |      0.357 |                  0.081 |                    -0.221 |                     0.381 |                0     |
| Coniferous forest                                                                      |      7776 |        0.854 |      0.796 |      0.854 |                  0.057 |                     0.052 |                     0.063 |               -0     |
| Mixed forest                                                                           |      8720 |        0.813 |      0.752 |      0.808 |                  0.056 |                     0.049 |                     0.063 |               -0.006 |
| Complex cultivation patterns                                                           |      4358 |        0.636 |      0.577 |      0.63  |                  0.053 |                     0.042 |                     0.064 |               -0.006 |
| Urban fabric                                                                           |      2554 |        0.732 |      0.7   |      0.751 |                  0.051 |                     0.038 |                     0.064 |                0.019 |
| Arable land                                                                            |      9939 |        0.825 |      0.783 |      0.821 |                  0.038 |                     0.031 |                     0.043 |               -0.004 |
| Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.632 |      0.547 |      0.569 |                  0.022 |                     0.01  |                     0.033 |               -0.063 |
| Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.455 |      0.36  |      0.378 |                  0.018 |                    -0.029 |                     0.063 |               -0.078 |
| Marine waters                                                                          |      2370 |        0.967 |      0.941 |      0.959 |                  0.018 |                     0.012 |                     0.024 |               -0.009 |
| Inland waters                                                                          |      3370 |        0.835 |      0.824 |      0.841 |                  0.017 |                     0.008 |                     0.026 |                0.006 |
| Industrial or commercial units                                                         |       403 |        0.383 |      0.409 |      0.424 |                  0.015 |                    -0.034 |                     0.062 |                0.041 |
| Beaches, dunes, sands                                                                  |        30 |        0     |      0     |      0     |                  0     |                     0     |                     0     |                0     |

## Hypotheses

| hypothesis                                                               | evidence                                                                   | verdict       |
|:-------------------------------------------------------------------------|:---------------------------------------------------------------------------|:--------------|
| H1: optical-only > radar-only                                            | macro-F1 delta +0.0907 [+0.0736, +0.1077]                                  | supported     |
| H2: fused > both single inputs                                           | vs optical -0.0102 [-0.0195, -0.0008]; vs radar +0.0806 [+0.0637, +0.0977] | not supported |
| H3: crops/pasture/shrub lose most, water/built-up least, without optical | sensitive classes proven 3/5, robust classes proven 2/4                    | supported     |

### H3 class by class (median loss without optical over all classes: +0.056)

| class                          | expected   |   support |   loss_without_optical |     lo |    hi | verdict      |
|:-------------------------------|:-----------|----------:|-----------------------:|-------:|------:|:-------------|
| Arable land                    | sensitive  |      9939 |                  0.038 |  0.031 | 0.043 | contradicted |
| Permanent crops                | sensitive  |      1126 |                  0.149 |  0.111 | 0.185 | proven       |
| Pastures                       | sensitive  |      5410 |                  0.101 |  0.09  | 0.111 | proven       |
| Complex cultivation patterns   | sensitive  |      4358 |                  0.053 |  0.042 | 0.064 | not proven   |
| Transitional woodland, shrub   | sensitive  |      8128 |                  0.167 |  0.157 | 0.177 | proven       |
| Inland waters                  | robust     |      3370 |                  0.017 |  0.008 | 0.026 | proven       |
| Marine waters                  | robust     |      2370 |                  0.018 |  0.012 | 0.024 | proven       |
| Urban fabric                   | robust     |      2554 |                  0.051 |  0.038 | 0.064 | not proven   |
| Industrial or commercial units | robust     |       403 |                  0.015 | -0.034 | 0.062 | not proven   |

## Classification report

Per class, at threshold 0.5. Full table: `classification_report.csv`.

| input         | average   |   precision |   recall |     f1 |   support |
|:--------------|:----------|------------:|---------:|-------:|----------:|
| Optical (S2)  | micro     |      0.8051 |   0.7072 | 0.753  |     71601 |
| Optical (S2)  | macro     |      0.7601 |   0.5566 | 0.6187 |     71601 |
| Optical (S2)  | weighted  |      0.8045 |   0.7072 | 0.7478 |     71601 |
| Radar (S1)    | micro     |      0.7643 |   0.6066 | 0.6763 |     71601 |
| Radar (S1)    | macro     |      0.6697 |   0.4653 | 0.5279 |     71601 |
| Radar (S1)    | weighted  |      0.7564 |   0.6066 | 0.6602 |     71601 |
| Fused (S1+S2) | micro     |      0.8052 |   0.701  | 0.7495 |     71601 |
| Fused (S1+S2) | macro     |      0.7482 |   0.55   | 0.6085 |     71601 |
| Fused (S1+S2) | weighted  |      0.8019 |   0.701  | 0.7414 |     71601 |

## Subset and Hamming accuracy

| input         |   subset_accuracy |   hamming_accuracy |   micro_f1 |   macro_f1 |
|:--------------|------------------:|-------------------:|-----------:|-----------:|
| Optical (S2)  |            0.3001 |             0.927  |     0.753  |     0.6187 |
| Radar (S1)    |            0.2438 |             0.9087 |     0.6763 |     0.5279 |
| Fused (S1+S2) |            0.2933 |             0.9263 |     0.7495 |     0.6085 |

`subset_accuracy` counts a patch as right only if all 19 labels are right. `hamming_accuracy` is the share of single label decisions that are right.

## ROC-AUC (macro over classes)

| input         |   macro_auc |
|:--------------|------------:|
| Optical (S2)  |      0.9444 |
| Radar (S1)    |      0.9088 |
| Fused (S1+S2) |      0.9399 |

## Error analysis

Most frequent confusions: a patch where the first class was missed and the second class was predicted although absent.

| input         | missed_class                                                                           | predicted_instead                                                                      |   patches |   share_of_missed |
|:--------------|:---------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------|----------:|------------------:|
| Optical (S2)  | Transitional woodland, shrub                                                           | Land principally occupied by agriculture, with significant areas of natural vegetation |       415 |             0.121 |
| Optical (S2)  | Transitional woodland, shrub                                                           | Mixed forest                                                                           |       357 |             0.104 |
| Optical (S2)  | Transitional woodland, shrub                                                           | Complex cultivation patterns                                                           |       295 |             0.086 |
| Optical (S2)  | Transitional woodland, shrub                                                           | Broad-leaved forest                                                                    |       284 |             0.083 |
| Optical (S2)  | Pastures                                                                               | Arable land                                                                            |       274 |             0.136 |
| Radar (S1)    | Transitional woodland, shrub                                                           | Arable land                                                                            |       878 |             0.174 |
| Radar (S1)    | Pastures                                                                               | Arable land                                                                            |       602 |             0.227 |
| Radar (S1)    | Broad-leaved forest                                                                    | Coniferous forest                                                                      |       585 |             0.147 |
| Radar (S1)    | Transitional woodland, shrub                                                           | Mixed forest                                                                           |       549 |             0.109 |
| Radar (S1)    | Broad-leaved forest                                                                    | Arable land                                                                            |       537 |             0.135 |
| Fused (S1+S2) | Land principally occupied by agriculture, with significant areas of natural vegetation | Transitional woodland, shrub                                                           |       478 |             0.151 |
| Fused (S1+S2) | Land principally occupied by agriculture, with significant areas of natural vegetation | Mixed forest                                                                           |       297 |             0.094 |
| Fused (S1+S2) | Transitional woodland, shrub                                                           | Mixed forest                                                                           |       280 |             0.094 |
| Fused (S1+S2) | Transitional woodland, shrub                                                           | Broad-leaved forest                                                                    |       274 |             0.092 |
| Fused (S1+S2) | Arable land                                                                            | Transitional woodland, shrub                                                           |       270 |             0.112 |

Scores by number of true labels per patch:

| input         | true_labels   |   patches |   micro_f1 |   subset_accuracy |   empty_prediction |
|:--------------|:--------------|----------:|-----------:|------------------:|-------------------:|
| Optical (S2)  | 1             |      3669 |      0.915 |             0.872 |              0.002 |
| Optical (S2)  | 2             |      5164 |      0.767 |             0.331 |              0.001 |
| Optical (S2)  | 3             |      6882 |      0.761 |             0.232 |              0     |
| Optical (S2)  | 4+            |      8250 |      0.724 |             0.083 |              0     |
| Radar (S1)    | 1             |      3669 |      0.87  |             0.824 |              0.006 |
| Radar (S1)    | 2             |      5164 |      0.702 |             0.249 |              0.011 |
| Radar (S1)    | 3             |      6882 |      0.686 |             0.167 |              0.01  |
| Radar (S1)    | 4+            |      8250 |      0.636 |             0.046 |              0.008 |
| Fused (S1+S2) | 1             |      3669 |      0.915 |             0.877 |              0.002 |
| Fused (S1+S2) | 2             |      5164 |      0.763 |             0.307 |              0.001 |
| Fused (S1+S2) | 3             |      6882 |      0.755 |             0.224 |              0     |
| Fused (S1+S2) | 4+            |      8250 |      0.721 |             0.083 |              0.001 |

## Files

- `sample_patch_ids.csv`: the patches used
- `runs/<input>_seed<seed>/`: record, history, per-class table, best weights, test probabilities
- `classification_report.csv`, `classification_report_summary.csv`, `accuracy_extra.csv`, `confusion_19x19_<input>.csv`, `roc_auc.csv`, `error_confusions.csv`, `error_by_label_count.csv`
- `runs.csv`, `ci_overall.csv`, `class_sensor_loss.csv`, `hypothesis_scorecard.csv`, `hypothesis_classes.csv`
- `figures/`
