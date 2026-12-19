# Land-Cover Recognition When Optical Imagery Is Unavailable

**Group 24 — Lumbini Bros** · Madhab Acharya, Paras Ayer

BigEarthNet v2.0 · ResNet-50 · optical-only vs radar-only vs fused · 1 seed(s)

## Configuration

```json
{
  "data_root": "/kaggle/input/ben-v2-20pct-packed",
  "sample_fraction": 1.0,
  "archive_fraction": 0.2,
  "verify_files": "probe",
  "sensors": [
    "optical",
    "radar",
    "fused"
  ],
  "seeds": [
    42
  ],
  "epochs": 3,
  "batch_size": 32,
  "lr": 0.001,
  "weight_decay": 0.0001,
  "lr_patience": 3,
  "early_stopping_patience": 7,
  "pretrained": true,
  "threshold": 0.5,
  "num_workers": 4,
  "stats_max_samples": 512,
  "bootstrap_n": 1000,
  "resume": true,
  "resume_from": null,
  "max_train": null,
  "max_val": null,
  "max_test": null,
  "mixed_precision": true,
  "artifacts_dir": "/kaggle/working/artifacts"
}
```

## Overall test performance

|    | model         | micro_f1        | macro_f1        | mAP             |
|---:|:--------------|:----------------|:----------------|:----------------|
|  0 | Optical (S2)  | 0.7228 ± 0.0000 | 0.5737 ± 0.0000 | 0.6455 ± 0.0000 |
|  1 | Radar (S1)    | 0.6589 ± 0.0000 | 0.4996 ± 0.0000 | 0.5694 ± 0.0000 |
|  2 | Fused (S1+S2) | 0.7243 ± 0.0000 | 0.5699 ± 0.0000 | 0.6439 ± 0.0000 |

### Bootstrap 95 % intervals (seed-averaged predictions)

|    | model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|---:|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
|  0 | Optical (S2)  |     0.7228 |     0.7204 |     0.7254 |     0.5737 |     0.5601 |     0.5858 | 0.6455 |
|  1 | Radar (S1)    |     0.6589 |     0.6558 |     0.6619 |     0.4996 |     0.493  |     0.5068 | 0.5694 |
|  2 | Fused (S1+S2) |     0.7243 |     0.7217 |     0.7268 |     0.5699 |     0.5556 |     0.5816 | 0.6439 |

## Per-class F1 (mean over seeds)

|    | class                                                                                  |   Optical (S2) |   Radar (S1) |   Fused (S1+S2) |
|---:|:---------------------------------------------------------------------------------------|---------------:|-------------:|----------------:|
|  0 | Agro-forestry areas                                                                    |          0.717 |        0.633 |           0.693 |
|  1 | Arable land                                                                            |          0.832 |        0.761 |           0.818 |
|  2 | Beaches, dunes, sands                                                                  |          0     |        0     |           0.057 |
|  3 | Broad-leaved forest                                                                    |          0.703 |        0.641 |           0.732 |
|  4 | Coastal wetlands                                                                       |          0.345 |        0.057 |           0.375 |
|  5 | Complex cultivation patterns                                                           |          0.581 |        0.539 |           0.583 |
|  6 | Coniferous forest                                                                      |          0.838 |        0.775 |           0.827 |
|  7 | Industrial or commercial units                                                         |          0.364 |        0.419 |           0.228 |
|  8 | Inland waters                                                                          |          0.789 |        0.749 |           0.805 |
|  9 | Inland wetlands                                                                        |          0.477 |        0.336 |           0.429 |
| 10 | Land principally occupied by agriculture, with significant areas of natural vegetation |          0.596 |        0.534 |           0.582 |
| 11 | Marine waters                                                                          |          0.942 |        0.914 |           0.942 |
| 12 | Mixed forest                                                                           |          0.788 |        0.732 |           0.802 |
| 13 | Moors, heathland and sclerophyllous vegetation                                         |          0.218 |        0.365 |           0.516 |
| 14 | Natural grassland and sparsely vegetated areas                                         |          0.284 |        0.108 |           0.073 |
| 15 | Pastures                                                                               |          0.688 |        0.545 |           0.667 |
| 16 | Permanent crops                                                                        |          0.405 |        0.121 |           0.343 |
| 17 | Transitional woodland, shrub                                                           |          0.614 |        0.561 |           0.624 |
| 18 | Urban fabric                                                                           |          0.719 |        0.702 |           0.732 |

## Classes ranked by loss of optical data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   rank_without_optical |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|-----------------------:|
|  0 | Coastal wetlands                                                                       |        23 |        0.345 |      0.057 |      0.375 |                  0.318 |                      1 |
|  1 | Permanent crops                                                                        |      1126 |        0.405 |      0.121 |      0.343 |                  0.222 |                      2 |
|  2 | Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.218 |      0.365 |      0.516 |                  0.151 |                      3 |
|  3 | Pastures                                                                               |      5410 |        0.688 |      0.545 |      0.667 |                  0.122 |                      4 |
|  4 | Inland wetlands                                                                        |       899 |        0.477 |      0.336 |      0.429 |                  0.093 |                      5 |
|  5 | Broad-leaved forest                                                                    |      7305 |        0.703 |      0.641 |      0.732 |                  0.091 |                      6 |
|  6 | Mixed forest                                                                           |      8720 |        0.788 |      0.732 |      0.802 |                  0.07  |                      7 |
|  7 | Transitional woodland, shrub                                                           |      8128 |        0.614 |      0.561 |      0.624 |                  0.063 |                      8 |
|  8 | Agro-forestry areas                                                                    |      2005 |        0.717 |      0.633 |      0.693 |                  0.06  |                      9 |
|  9 | Arable land                                                                            |      9939 |        0.832 |      0.761 |      0.818 |                  0.057 |                     10 |
| 10 | Beaches, dunes, sands                                                                  |        30 |        0     |      0     |      0.057 |                  0.057 |                     11 |
| 11 | Inland waters                                                                          |      3370 |        0.789 |      0.749 |      0.805 |                  0.056 |                     12 |
| 12 | Coniferous forest                                                                      |      7776 |        0.838 |      0.775 |      0.827 |                  0.052 |                     13 |
| 13 | Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.596 |      0.534 |      0.582 |                  0.048 |                     14 |
| 14 | Complex cultivation patterns                                                           |      4358 |        0.581 |      0.539 |      0.583 |                  0.044 |                     15 |
| 15 | Urban fabric                                                                           |      2554 |        0.719 |      0.702 |      0.732 |                  0.03  |                     16 |
| 16 | Marine waters                                                                          |      2370 |        0.942 |      0.914 |      0.942 |                  0.028 |                     17 |
| 17 | Natural grassland and sparsely vegetated areas                                         |       445 |        0.284 |      0.108 |      0.073 |                 -0.035 |                     18 |
| 18 | Industrial or commercial units                                                         |       403 |        0.364 |      0.419 |      0.228 |                 -0.191 |                     19 |

## Classes ranked by loss of radar data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_radar |   rank_without_radar |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|---------------------:|---------------------:|
|  0 | Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.218 |      0.365 |      0.516 |                0.298 |                    1 |
|  1 | Beaches, dunes, sands                                                                  |        30 |        0     |      0     |      0.057 |                0.057 |                    2 |
|  2 | Coastal wetlands                                                                       |        23 |        0.345 |      0.057 |      0.375 |                0.03  |                    3 |
|  3 | Broad-leaved forest                                                                    |      7305 |        0.703 |      0.641 |      0.732 |                0.03  |                    4 |
|  4 | Inland waters                                                                          |      3370 |        0.789 |      0.749 |      0.805 |                0.016 |                    5 |
|  5 | Mixed forest                                                                           |      8720 |        0.788 |      0.732 |      0.802 |                0.014 |                    6 |
|  6 | Urban fabric                                                                           |      2554 |        0.719 |      0.702 |      0.732 |                0.013 |                    7 |
|  7 | Transitional woodland, shrub                                                           |      8128 |        0.614 |      0.561 |      0.624 |                0.01  |                    8 |
|  8 | Complex cultivation patterns                                                           |      4358 |        0.581 |      0.539 |      0.583 |                0.002 |                    9 |
|  9 | Marine waters                                                                          |      2370 |        0.942 |      0.914 |      0.942 |               -0     |                   10 |
| 10 | Coniferous forest                                                                      |      7776 |        0.838 |      0.775 |      0.827 |               -0.011 |                   11 |
| 11 | Arable land                                                                            |      9939 |        0.832 |      0.761 |      0.818 |               -0.013 |                   12 |
| 12 | Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.596 |      0.534 |      0.582 |               -0.014 |                   13 |
| 13 | Pastures                                                                               |      5410 |        0.688 |      0.545 |      0.667 |               -0.021 |                   14 |
| 14 | Agro-forestry areas                                                                    |      2005 |        0.717 |      0.633 |      0.693 |               -0.024 |                   15 |
| 15 | Inland wetlands                                                                        |       899 |        0.477 |      0.336 |      0.429 |               -0.048 |                   16 |
| 16 | Permanent crops                                                                        |      1126 |        0.405 |      0.121 |      0.343 |               -0.062 |                   17 |
| 17 | Industrial or commercial units                                                         |       403 |        0.364 |      0.419 |      0.228 |               -0.136 |                   18 |
| 18 | Natural grassland and sparsely vegetated areas                                         |       445 |        0.284 |      0.108 |      0.073 |               -0.211 |                   19 |

## Paired differences (95 % bootstrap interval)

|    | comparison          | metric   |   delta |      lo |     hi |
|---:|:--------------------|:---------|--------:|--------:|-------:|
|  0 | optical_minus_radar | micro    |  0.0639 |  0.061  | 0.0667 |
|  1 | optical_minus_radar | macro    |  0.0741 |  0.0617 | 0.0864 |
|  2 | fused_minus_optical | micro    |  0.0015 | -0.0007 | 0.0035 |
|  3 | fused_minus_optical | macro    | -0.0038 | -0.0121 | 0.0072 |
|  4 | fused_minus_radar   | micro    |  0.0654 |  0.0625 | 0.0683 |
|  5 | fused_minus_radar   | macro    |  0.0703 |  0.0558 | 0.084  |

## Hypothesis scorecard

|    | hypothesis                                                                      | evidence                                                                                                             | verdict       |
|---:|:--------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------|:--------------|
|  0 | H1: optical-only > radar-only                                                   | macro-F1 Δ = +0.0741 [+0.0617, +0.0864]                                                                              | supported     |
|  1 | H2: fused > both single sensors                                                 | vs optical Δ = -0.0038 [-0.0121, +0.0072]; vs radar Δ = +0.0703 [+0.0558, +0.0840]                                   | not supported |
|  2 | H3: crops/pasture/shrub most hurt, water/built-up least hurt by missing optical | top-5 hits: Pastures, Permanent crops; most robust hits: Industrial or commercial units, Marine waters, Urban fabric | not supported |

## Artefacts

- `sample_patch_ids.csv` — the O1 sample (patch_id, split, labels, country)
- `runs/<data-mode>/<sensor>_seed<seed>/` — record, history, per-class table, best checkpoint, test probabilities
- `class_sensor_loss.csv`, `class_sensor_loss_ci.csv` — RQ2 rankings
- `ci_overall.csv`, `runs.csv`, `per_class_mean.csv` — aggregate metrics
- `figures/` — dataset overview, patch examples, training curves, overall metrics, per-class F1, ranking, scatter, heatmap
