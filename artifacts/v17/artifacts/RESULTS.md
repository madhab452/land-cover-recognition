# Land-Cover Recognition When Optical Imagery Is Unavailable

**Group 24 — Lumbini Bros** · Madhab Acharya, Paras Ayer

BigEarthNet v2.0 · ResNet-50 · optical-only vs radar-only vs fused · 1 seed(s)

## Configuration

```json
{
  "data_root": "/kaggle/input/ben-v2-20pct-packed",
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
  "num_workers": 4,
  "stats_max_samples": 512,
  "bootstrap_n": 1000,
  "resume": true,
  "resume_from": null,
  "mixed_precision": true,
  "artifacts_dir": "/kaggle/working/artifacts"
}
```

## Overall test performance

|    | model         | micro_f1        | macro_f1        | mAP             |
|---:|:--------------|:----------------|:----------------|:----------------|
|  0 | Optical (S2)  | 0.5326 ± 0.0000 | 0.3286 ± 0.0000 | 0.4172 ± 0.0000 |
|  1 | Radar (S1)    | 0.4545 ± 0.0000 | 0.2490 ± 0.0000 | 0.3873 ± 0.0000 |
|  2 | Fused (S1+S2) | 0.5257 ± 0.0000 | 0.3295 ± 0.0000 | 0.4359 ± 0.0000 |

### Bootstrap 95 % intervals (seed-averaged predictions)

|    | model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|---:|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
|  0 | Optical (S2)  |     0.5326 |     0.4973 |     0.5705 |     0.3286 |     0.2962 |     0.3562 | 0.4172 |
|  1 | Radar (S1)    |     0.4545 |     0.4121 |     0.4969 |     0.249  |     0.2195 |     0.2744 | 0.3873 |
|  2 | Fused (S1+S2) |     0.5257 |     0.491  |     0.5646 |     0.3295 |     0.3046 |     0.3531 | 0.4359 |

## Per-class F1 (mean over seeds)

|    | class                                                                                  |   Optical (S2) |   Radar (S1) |   Fused (S1+S2) |
|---:|:---------------------------------------------------------------------------------------|---------------:|-------------:|----------------:|
|  0 | Agro-forestry areas                                                                    |          0.586 |        0     |           0.457 |
|  1 | Arable land                                                                            |          0.681 |        0.693 |           0.648 |
|  2 | Beaches, dunes, sands                                                                  |          0     |        0     |           0     |
|  3 | Broad-leaved forest                                                                    |          0.518 |        0.516 |           0.536 |
|  4 | Coastal wetlands                                                                       |          0     |        0     |           0     |
|  5 | Complex cultivation patterns                                                           |          0.161 |        0.156 |           0.265 |
|  6 | Coniferous forest                                                                      |          0.571 |        0.543 |           0.609 |
|  7 | Industrial or commercial units                                                         |          0     |        0     |           0     |
|  8 | Inland waters                                                                          |          0.28  |        0.604 |           0.511 |
|  9 | Inland wetlands                                                                        |          0     |        0     |           0     |
| 10 | Land principally occupied by agriculture, with significant areas of natural vegetation |          0.265 |        0.347 |           0.292 |
| 11 | Marine waters                                                                          |          0.933 |        0.414 |           0.955 |
| 12 | Mixed forest                                                                           |          0.632 |        0.511 |           0.558 |
| 13 | Moors, heathland and sclerophyllous vegetation                                         |          0     |        0     |           0     |
| 14 | Natural grassland and sparsely vegetated areas                                         |          0     |        0     |           0     |
| 15 | Pastures                                                                               |          0.659 |        0.524 |           0.627 |
| 16 | Permanent crops                                                                        |          0.154 |        0     |           0     |
| 17 | Transitional woodland, shrub                                                           |          0.597 |        0.229 |           0.588 |
| 18 | Urban fabric                                                                           |          0.205 |        0.194 |           0.216 |

## Classes ranked by loss of optical data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   rank_without_optical |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|-----------------------:|
|  0 | Marine waters                                                                          |        23 |        0.933 |      0.414 |      0.955 |                  0.541 |                      1 |
|  1 | Agro-forestry areas                                                                    |        23 |        0.586 |      0     |      0.457 |                  0.457 |                      2 |
|  2 | Transitional woodland, shrub                                                           |        78 |        0.597 |      0.229 |      0.588 |                  0.359 |                      3 |
|  3 | Complex cultivation patterns                                                           |        47 |        0.161 |      0.156 |      0.265 |                  0.109 |                      4 |
|  4 | Pastures                                                                               |        56 |        0.659 |      0.524 |      0.627 |                  0.104 |                      5 |
|  5 | Coniferous forest                                                                      |        91 |        0.571 |      0.543 |      0.609 |                  0.066 |                      6 |
|  6 | Mixed forest                                                                           |        90 |        0.632 |      0.511 |      0.558 |                  0.047 |                      7 |
|  7 | Urban fabric                                                                           |        27 |        0.205 |      0.194 |      0.216 |                  0.023 |                      8 |
|  8 | Broad-leaved forest                                                                    |        63 |        0.518 |      0.516 |      0.536 |                  0.02  |                      9 |
|  9 | Coastal wetlands                                                                       |         1 |        0     |      0     |      0     |                  0     |                     10 |
| 10 | Beaches, dunes, sands                                                                  |         1 |        0     |      0     |      0     |                  0     |                     10 |
| 11 | Natural grassland and sparsely vegetated areas                                         |         5 |        0     |      0     |      0     |                  0     |                     10 |
| 12 | Moors, heathland and sclerophyllous vegetation                                         |         8 |        0     |      0     |      0     |                  0     |                     10 |
| 13 | Inland wetlands                                                                        |         8 |        0     |      0     |      0     |                  0     |                     10 |
| 14 | Industrial or commercial units                                                         |         4 |        0     |      0     |      0     |                  0     |                     10 |
| 15 | Permanent crops                                                                        |        12 |        0.154 |      0     |      0     |                  0     |                     10 |
| 16 | Arable land                                                                            |       103 |        0.681 |      0.693 |      0.648 |                 -0.045 |                     17 |
| 17 | Land principally occupied by agriculture, with significant areas of natural vegetation |        65 |        0.265 |      0.347 |      0.292 |                 -0.055 |                     18 |
| 18 | Inland waters                                                                          |        34 |        0.28  |      0.604 |      0.511 |                 -0.093 |                     19 |

## Classes ranked by loss of radar data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_radar |   rank_without_radar |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|---------------------:|---------------------:|
|  0 | Inland waters                                                                          |        34 |        0.28  |      0.604 |      0.511 |                0.231 |                    1 |
|  1 | Complex cultivation patterns                                                           |        47 |        0.161 |      0.156 |      0.265 |                0.104 |                    2 |
|  2 | Coniferous forest                                                                      |        91 |        0.571 |      0.543 |      0.609 |                0.037 |                    3 |
|  3 | Land principally occupied by agriculture, with significant areas of natural vegetation |        65 |        0.265 |      0.347 |      0.292 |                0.027 |                    4 |
|  4 | Marine waters                                                                          |        23 |        0.933 |      0.414 |      0.955 |                0.021 |                    5 |
|  5 | Broad-leaved forest                                                                    |        63 |        0.518 |      0.516 |      0.536 |                0.018 |                    6 |
|  6 | Urban fabric                                                                           |        27 |        0.205 |      0.194 |      0.216 |                0.011 |                    7 |
|  7 | Industrial or commercial units                                                         |         4 |        0     |      0     |      0     |                0     |                    8 |
|  8 | Inland wetlands                                                                        |         8 |        0     |      0     |      0     |                0     |                    8 |
|  9 | Coastal wetlands                                                                       |         1 |        0     |      0     |      0     |                0     |                    8 |
| 10 | Beaches, dunes, sands                                                                  |         1 |        0     |      0     |      0     |                0     |                    8 |
| 11 | Natural grassland and sparsely vegetated areas                                         |         5 |        0     |      0     |      0     |                0     |                    8 |
| 12 | Moors, heathland and sclerophyllous vegetation                                         |         8 |        0     |      0     |      0     |                0     |                    8 |
| 13 | Transitional woodland, shrub                                                           |        78 |        0.597 |      0.229 |      0.588 |               -0.008 |                   14 |
| 14 | Pastures                                                                               |        56 |        0.659 |      0.524 |      0.627 |               -0.032 |                   15 |
| 15 | Arable land                                                                            |       103 |        0.681 |      0.693 |      0.648 |               -0.033 |                   16 |
| 16 | Mixed forest                                                                           |        90 |        0.632 |      0.511 |      0.558 |               -0.074 |                   17 |
| 17 | Agro-forestry areas                                                                    |        23 |        0.586 |      0     |      0.457 |               -0.129 |                   18 |
| 18 | Permanent crops                                                                        |        12 |        0.154 |      0     |      0     |               -0.154 |                   19 |

## Paired differences (95 % bootstrap interval)

|    | comparison          | metric   |   delta |      lo |     hi |
|---:|:--------------------|:---------|--------:|--------:|-------:|
|  0 | optical_minus_radar | micro    |  0.0781 |  0.0349 | 0.12   |
|  1 | optical_minus_radar | macro    |  0.0796 |  0.0485 | 0.1129 |
|  2 | fused_minus_optical | micro    | -0.007  | -0.041  | 0.0265 |
|  3 | fused_minus_optical | macro    |  0.001  | -0.0295 | 0.0313 |
|  4 | fused_minus_radar   | micro    |  0.0711 |  0.0272 | 0.1156 |
|  5 | fused_minus_radar   | macro    |  0.0806 |  0.0514 | 0.1107 |

## Hypothesis scorecard

|    | hypothesis                                                                      | evidence                                                                                                          | verdict       |
|---:|:--------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------|:--------------|
|  0 | H1: optical-only > radar-only                                                   | macro-F1 Δ = +0.0796 [+0.0485, +0.1129]                                                                           | supported     |
|  1 | H2: fused > both single sensors                                                 | vs optical Δ = +0.0010 [-0.0295, +0.0313]; vs radar Δ = +0.0806 [+0.0514, +0.1107]                                | not supported |
|  2 | H3: crops/pasture/shrub most hurt, water/built-up least hurt by missing optical | top-5 hits: Complex cultivation patterns, Pastures, Transitional woodland, shrub; most robust hits: Inland waters | not supported |

## Artefacts

- `sample_patch_ids.csv` — the O1 sample (patch_id, split, labels, country)
- `runs/<data-mode>/<sensor>_seed<seed>/` — record, history, per-class table, best checkpoint, test probabilities
- `class_sensor_loss.csv`, `class_sensor_loss_ci.csv` — RQ2 rankings
- `ci_overall.csv`, `runs.csv`, `per_class_mean.csv` — aggregate metrics
- `figures/` — dataset overview, patch examples, training curves, overall metrics, per-class F1, ranking, scatter, heatmap
