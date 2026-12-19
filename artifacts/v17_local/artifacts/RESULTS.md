# Land-Cover Recognition When Optical Imagery Is Unavailable

**Group 24 — Lumbini Bros** · Madhab Acharya, Paras Ayer

BigEarthNet v2.0 · ResNet-50 · optical-only vs radar-only vs fused · 1 seed(s)

## Configuration

```json
{
  "data_root": "/Users/madhab/Code/potsdam/jupiter/land-cover/data_20pct",
  "sample_fraction": 0.01,
  "sample_seed": 42,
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
  "num_workers": 0,
  "stats_max_samples": 512,
  "bootstrap_n": 1000,
  "resume": true,
  "resume_from": null,
  "mixed_precision": true,
  "artifacts_dir": "artifacts-2026-12-19_190310"
}
```

## Overall test performance

|    | model         | micro_f1        | macro_f1        | mAP             |
|---:|:--------------|:----------------|:----------------|:----------------|
|  0 | Optical (S2)  | 0.5035 ± 0.0000 | 0.3185 ± 0.0000 | 0.4644 ± 0.0000 |
|  1 | Radar (S1)    | 0.4252 ± 0.0000 | 0.2445 ± 0.0000 | 0.3962 ± 0.0000 |
|  2 | Fused (S1+S2) | 0.4816 ± 0.0000 | 0.3163 ± 0.0000 | 0.4067 ± 0.0000 |

### Bootstrap 95 % intervals (seed-averaged predictions)

|    | model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|---:|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
|  0 | Optical (S2)  |     0.5035 |     0.4673 |     0.54   |     0.3185 |     0.2874 |     0.349  | 0.4644 |
|  1 | Radar (S1)    |     0.4252 |     0.3845 |     0.4667 |     0.2445 |     0.2226 |     0.2638 | 0.3962 |
|  2 | Fused (S1+S2) |     0.4816 |     0.4452 |     0.5175 |     0.3163 |     0.2815 |     0.3449 | 0.4067 |

## Per-class F1 (mean over seeds)

|    | class                                                                                  |   Optical (S2) |   Radar (S1) |   Fused (S1+S2) |
|---:|:---------------------------------------------------------------------------------------|---------------:|-------------:|----------------:|
|  0 | Agro-forestry areas                                                                    |          0.444 |        0     |           0.214 |
|  1 | Arable land                                                                            |          0.568 |        0.432 |           0.599 |
|  2 | Beaches, dunes, sands                                                                  |          0     |        0     |           0     |
|  3 | Broad-leaved forest                                                                    |          0.519 |        0.259 |           0.534 |
|  4 | Coastal wetlands                                                                       |          0     |        0     |           0     |
|  5 | Complex cultivation patterns                                                           |          0.246 |        0.039 |           0.322 |
|  6 | Coniferous forest                                                                      |          0.646 |        0.598 |           0.564 |
|  7 | Industrial or commercial units                                                         |          0     |        0     |           0     |
|  8 | Inland waters                                                                          |          0.59  |        0.691 |           0.78  |
|  9 | Inland wetlands                                                                        |          0     |        0     |           0     |
| 10 | Land principally occupied by agriculture, with significant areas of natural vegetation |          0.162 |        0.03  |           0.306 |
| 11 | Marine waters                                                                          |          0.8   |        0.93  |           0.698 |
| 12 | Mixed forest                                                                           |          0.625 |        0.601 |           0.523 |
| 13 | Moors, heathland and sclerophyllous vegetation                                         |          0     |        0     |           0     |
| 14 | Natural grassland and sparsely vegetated areas                                         |          0     |        0     |           0     |
| 15 | Pastures                                                                               |          0.667 |        0.314 |           0.537 |
| 16 | Permanent crops                                                                        |          0.154 |        0     |           0.3   |
| 17 | Transitional woodland, shrub                                                           |          0.345 |        0.286 |           0.41  |
| 18 | Urban fabric                                                                           |          0.286 |        0.465 |           0.222 |

## Classes ranked by loss of optical data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   rank_without_optical |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|-----------------------:|
|  0 | Permanent crops                                                                        |        12 |        0.154 |      0     |      0.3   |                  0.3   |                      1 |
|  1 | Complex cultivation patterns                                                           |        47 |        0.246 |      0.039 |      0.322 |                  0.283 |                      2 |
|  2 | Land principally occupied by agriculture, with significant areas of natural vegetation |        65 |        0.162 |      0.03  |      0.306 |                  0.276 |                      3 |
|  3 | Broad-leaved forest                                                                    |        63 |        0.519 |      0.259 |      0.534 |                  0.276 |                      4 |
|  4 | Pastures                                                                               |        56 |        0.667 |      0.314 |      0.537 |                  0.222 |                      5 |
|  5 | Agro-forestry areas                                                                    |        23 |        0.444 |      0     |      0.214 |                  0.214 |                      6 |
|  6 | Arable land                                                                            |       103 |        0.568 |      0.432 |      0.599 |                  0.167 |                      7 |
|  7 | Transitional woodland, shrub                                                           |        78 |        0.345 |      0.286 |      0.41  |                  0.125 |                      8 |
|  8 | Inland waters                                                                          |        34 |        0.59  |      0.691 |      0.78  |                  0.089 |                      9 |
|  9 | Moors, heathland and sclerophyllous vegetation                                         |         8 |        0     |      0     |      0     |                  0     |                     10 |
| 10 | Natural grassland and sparsely vegetated areas                                         |         5 |        0     |      0     |      0     |                  0     |                     10 |
| 11 | Inland wetlands                                                                        |         8 |        0     |      0     |      0     |                  0     |                     10 |
| 12 | Industrial or commercial units                                                         |         4 |        0     |      0     |      0     |                  0     |                     10 |
| 13 | Coastal wetlands                                                                       |         1 |        0     |      0     |      0     |                  0     |                     10 |
| 14 | Beaches, dunes, sands                                                                  |         1 |        0     |      0     |      0     |                  0     |                     10 |
| 15 | Coniferous forest                                                                      |        91 |        0.646 |      0.598 |      0.564 |                 -0.034 |                     16 |
| 16 | Mixed forest                                                                           |        90 |        0.625 |      0.601 |      0.523 |                 -0.078 |                     17 |
| 17 | Marine waters                                                                          |        23 |        0.8   |      0.93  |      0.698 |                 -0.233 |                     18 |
| 18 | Urban fabric                                                                           |        27 |        0.286 |      0.465 |      0.222 |                 -0.243 |                     19 |

## Classes ranked by loss of radar data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_radar |   rank_without_radar |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|---------------------:|---------------------:|
|  0 | Inland waters                                                                          |        34 |        0.59  |      0.691 |      0.78  |                0.189 |                    1 |
|  1 | Permanent crops                                                                        |        12 |        0.154 |      0     |      0.3   |                0.146 |                    2 |
|  2 | Land principally occupied by agriculture, with significant areas of natural vegetation |        65 |        0.162 |      0.03  |      0.306 |                0.144 |                    3 |
|  3 | Complex cultivation patterns                                                           |        47 |        0.246 |      0.039 |      0.322 |                0.076 |                    4 |
|  4 | Transitional woodland, shrub                                                           |        78 |        0.345 |      0.286 |      0.41  |                0.065 |                    5 |
|  5 | Arable land                                                                            |       103 |        0.568 |      0.432 |      0.599 |                0.031 |                    6 |
|  6 | Broad-leaved forest                                                                    |        63 |        0.519 |      0.259 |      0.534 |                0.016 |                    7 |
|  7 | Inland wetlands                                                                        |         8 |        0     |      0     |      0     |                0     |                    8 |
|  8 | Beaches, dunes, sands                                                                  |         1 |        0     |      0     |      0     |                0     |                    8 |
|  9 | Coastal wetlands                                                                       |         1 |        0     |      0     |      0     |                0     |                    8 |
| 10 | Industrial or commercial units                                                         |         4 |        0     |      0     |      0     |                0     |                    8 |
| 11 | Moors, heathland and sclerophyllous vegetation                                         |         8 |        0     |      0     |      0     |                0     |                    8 |
| 12 | Natural grassland and sparsely vegetated areas                                         |         5 |        0     |      0     |      0     |                0     |                    8 |
| 13 | Urban fabric                                                                           |        27 |        0.286 |      0.465 |      0.222 |               -0.063 |                   14 |
| 14 | Coniferous forest                                                                      |        91 |        0.646 |      0.598 |      0.564 |               -0.083 |                   15 |
| 15 | Mixed forest                                                                           |        90 |        0.625 |      0.601 |      0.523 |               -0.102 |                   16 |
| 16 | Marine waters                                                                          |        23 |        0.8   |      0.93  |      0.698 |               -0.102 |                   17 |
| 17 | Pastures                                                                               |        56 |        0.667 |      0.314 |      0.537 |               -0.13  |                   18 |
| 18 | Agro-forestry areas                                                                    |        23 |        0.444 |      0     |      0.214 |               -0.23  |                   19 |

## Paired differences (95 % bootstrap interval)

|    | comparison          | metric   |   delta |      lo |     hi |
|---:|:--------------------|:---------|--------:|--------:|-------:|
|  0 | optical_minus_radar | micro    |  0.0783 |  0.0336 | 0.1209 |
|  1 | optical_minus_radar | macro    |  0.074  |  0.0379 | 0.1104 |
|  2 | fused_minus_optical | micro    | -0.0219 | -0.0675 | 0.0242 |
|  3 | fused_minus_optical | macro    | -0.0022 | -0.0365 | 0.0323 |
|  4 | fused_minus_radar   | micro    |  0.0564 |  0.0043 | 0.1033 |
|  5 | fused_minus_radar   | macro    |  0.0718 |  0.0363 | 0.1073 |

## Hypothesis scorecard

|    | hypothesis                                                                      | evidence                                                                                                           | verdict       |
|---:|:--------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------|:--------------|
|  0 | H1: optical-only > radar-only                                                   | macro-F1 Δ = +0.0740 [+0.0379, +0.1104]                                                                            | supported     |
|  1 | H2: fused > both single sensors                                                 | vs optical Δ = -0.0022 [-0.0365, +0.0323]; vs radar Δ = +0.0718 [+0.0363, +0.1073]                                 | not supported |
|  2 | H3: crops/pasture/shrub most hurt, water/built-up least hurt by missing optical | top-5 hits: Complex cultivation patterns, Pastures, Permanent crops; most robust hits: Marine waters, Urban fabric | supported     |

## Artefacts

- `sample_patch_ids.csv` — the O1 sample (patch_id, split, labels, country)
- `runs/<data-mode>/<sensor>_seed<seed>/` — record, history, per-class table, best checkpoint, test probabilities
- `class_sensor_loss.csv`, `class_sensor_loss_ci.csv` — RQ2 rankings
- `ci_overall.csv`, `runs.csv`, `per_class_mean.csv` — aggregate metrics
- `figures/` — dataset overview, patch examples, training curves, overall metrics, per-class F1, ranking, scatter, heatmap
