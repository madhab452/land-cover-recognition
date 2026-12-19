# Land-Cover Recognition When Optical Imagery Is Unavailable

**Group 24 — Lumbini Bros** · Madhab Acharya, Paras Ayer

BigEarthNet v2.0 · ResNet-50 · optical-only vs radar-only vs fused · 1 seed(s)

## Configuration

```json
{
  "data_root": "/Users/madhab/Code/potsdam/jupiter/land-cover/data_20pct",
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
  "num_workers": 0,
  "stats_max_samples": 512,
  "bootstrap_n": 1000,
  "resume": true,
  "resume_from": null,
  "max_train": null,
  "max_val": null,
  "max_test": null,
  "mixed_precision": true,
  "artifacts_dir": "artifacts"
}
```

## Overall test performance

|    | model         | micro_f1        | macro_f1        | mAP             |
|---:|:--------------|:----------------|:----------------|:----------------|
|  0 | Optical (S2)  | 0.7162 ± 0.0000 | 0.5621 ± 0.0000 | 0.6379 ± 0.0000 |
|  1 | Radar (S1)    | 0.6380 ± 0.0000 | 0.4738 ± 0.0000 | 0.5753 ± 0.0000 |
|  2 | Fused (S1+S2) | 0.7182 ± 0.0000 | 0.5558 ± 0.0000 | 0.6524 ± 0.0000 |

### Bootstrap 95 % intervals (seed-averaged predictions)

|    | model         |   micro_f1 |   micro_lo |   micro_hi |   macro_f1 |   macro_lo |   macro_hi |    mAP |
|---:|:--------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-------:|
|  0 | Optical (S2)  |     0.7162 |     0.7136 |     0.7188 |     0.5621 |     0.5539 |     0.5723 | 0.6379 |
|  1 | Radar (S1)    |     0.638  |     0.6349 |     0.641  |     0.4738 |     0.4687 |     0.4783 | 0.5753 |
|  2 | Fused (S1+S2) |     0.7182 |     0.7154 |     0.7209 |     0.5558 |     0.5456 |     0.5665 | 0.6524 |

## Per-class F1 (mean over seeds)

|    | class                                                                                  |   Optical (S2) |   Radar (S1) |   Fused (S1+S2) |
|---:|:---------------------------------------------------------------------------------------|---------------:|-------------:|----------------:|
|  0 | Agro-forestry areas                                                                    |          0.735 |        0.635 |           0.666 |
|  1 | Arable land                                                                            |          0.792 |        0.713 |           0.819 |
|  2 | Beaches, dunes, sands                                                                  |          0     |        0     |           0     |
|  3 | Broad-leaved forest                                                                    |          0.729 |        0.577 |           0.733 |
|  4 | Coastal wetlands                                                                       |          0.083 |        0     |           0.143 |
|  5 | Complex cultivation patterns                                                           |          0.598 |        0.434 |           0.541 |
|  6 | Coniferous forest                                                                      |          0.836 |        0.777 |           0.836 |
|  7 | Industrial or commercial units                                                         |          0.336 |        0.407 |           0.36  |
|  8 | Inland waters                                                                          |          0.805 |        0.785 |           0.787 |
|  9 | Inland wetlands                                                                        |          0.523 |        0.358 |           0.494 |
| 10 | Land principally occupied by agriculture, with significant areas of natural vegetation |          0.584 |        0.381 |           0.581 |
| 11 | Marine waters                                                                          |          0.945 |        0.936 |           0.951 |
| 12 | Mixed forest                                                                           |          0.773 |        0.697 |           0.783 |
| 13 | Moors, heathland and sclerophyllous vegetation                                         |          0.404 |        0.151 |           0.311 |
| 14 | Natural grassland and sparsely vegetated areas                                         |          0.169 |        0.149 |           0.168 |
| 15 | Pastures                                                                               |          0.718 |        0.659 |           0.696 |
| 16 | Permanent crops                                                                        |          0.362 |        0.09  |           0.462 |
| 17 | Transitional woodland, shrub                                                           |          0.584 |        0.581 |           0.623 |
| 18 | Urban fabric                                                                           |          0.704 |        0.672 |           0.606 |

## Classes ranked by loss of optical data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_optical |   rank_without_optical |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|-----------------------:|-----------------------:|
|  0 | Permanent crops                                                                        |      1126 |        0.362 |      0.09  |      0.462 |                  0.372 |                      1 |
|  1 | Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.584 |      0.381 |      0.581 |                  0.2   |                      2 |
|  2 | Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.404 |      0.151 |      0.311 |                  0.16  |                      3 |
|  3 | Broad-leaved forest                                                                    |      7305 |        0.729 |      0.577 |      0.733 |                  0.156 |                      4 |
|  4 | Coastal wetlands                                                                       |        23 |        0.083 |      0     |      0.143 |                  0.143 |                      5 |
|  5 | Inland wetlands                                                                        |       899 |        0.523 |      0.358 |      0.494 |                  0.136 |                      6 |
|  6 | Complex cultivation patterns                                                           |      4358 |        0.598 |      0.434 |      0.541 |                  0.107 |                      7 |
|  7 | Arable land                                                                            |      9939 |        0.792 |      0.713 |      0.819 |                  0.106 |                      8 |
|  8 | Mixed forest                                                                           |      8720 |        0.773 |      0.697 |      0.783 |                  0.086 |                      9 |
|  9 | Coniferous forest                                                                      |      7776 |        0.836 |      0.777 |      0.836 |                  0.059 |                     10 |
| 10 | Transitional woodland, shrub                                                           |      8128 |        0.584 |      0.581 |      0.623 |                  0.043 |                     11 |
| 11 | Pastures                                                                               |      5410 |        0.718 |      0.659 |      0.696 |                  0.037 |                     12 |
| 12 | Agro-forestry areas                                                                    |      2005 |        0.735 |      0.635 |      0.666 |                  0.031 |                     13 |
| 13 | Natural grassland and sparsely vegetated areas                                         |       445 |        0.169 |      0.149 |      0.168 |                  0.02  |                     14 |
| 14 | Marine waters                                                                          |      2370 |        0.945 |      0.936 |      0.951 |                  0.014 |                     15 |
| 15 | Inland waters                                                                          |      3370 |        0.805 |      0.785 |      0.787 |                  0.003 |                     16 |
| 16 | Beaches, dunes, sands                                                                  |        30 |        0     |      0     |      0     |                  0     |                     17 |
| 17 | Industrial or commercial units                                                         |       403 |        0.336 |      0.407 |      0.36  |                 -0.047 |                     18 |
| 18 | Urban fabric                                                                           |      2554 |        0.704 |      0.672 |      0.606 |                 -0.065 |                     19 |

## Classes ranked by loss of radar data

|    | class                                                                                  |   support |   f1_optical |   f1_radar |   f1_fused |   loss_without_radar |   rank_without_radar |
|---:|:---------------------------------------------------------------------------------------|----------:|-------------:|-----------:|-----------:|---------------------:|---------------------:|
|  0 | Permanent crops                                                                        |      1126 |        0.362 |      0.09  |      0.462 |                0.1   |                    1 |
|  1 | Coastal wetlands                                                                       |        23 |        0.083 |      0     |      0.143 |                0.06  |                    2 |
|  2 | Transitional woodland, shrub                                                           |      8128 |        0.584 |      0.581 |      0.623 |                0.039 |                    3 |
|  3 | Arable land                                                                            |      9939 |        0.792 |      0.713 |      0.819 |                0.027 |                    4 |
|  4 | Industrial or commercial units                                                         |       403 |        0.336 |      0.407 |      0.36  |                0.024 |                    5 |
|  5 | Mixed forest                                                                           |      8720 |        0.773 |      0.697 |      0.783 |                0.01  |                    6 |
|  6 | Marine waters                                                                          |      2370 |        0.945 |      0.936 |      0.951 |                0.006 |                    7 |
|  7 | Broad-leaved forest                                                                    |      7305 |        0.729 |      0.577 |      0.733 |                0.004 |                    8 |
|  8 | Beaches, dunes, sands                                                                  |        30 |        0     |      0     |      0     |                0     |                    9 |
|  9 | Coniferous forest                                                                      |      7776 |        0.836 |      0.777 |      0.836 |               -0     |                   10 |
| 10 | Natural grassland and sparsely vegetated areas                                         |       445 |        0.169 |      0.149 |      0.168 |               -0.001 |                   11 |
| 11 | Land principally occupied by agriculture, with significant areas of natural vegetation |      5983 |        0.584 |      0.381 |      0.581 |               -0.003 |                   12 |
| 12 | Inland waters                                                                          |      3370 |        0.805 |      0.785 |      0.787 |               -0.018 |                   13 |
| 13 | Pastures                                                                               |      5410 |        0.718 |      0.659 |      0.696 |               -0.022 |                   14 |
| 14 | Inland wetlands                                                                        |       899 |        0.523 |      0.358 |      0.494 |               -0.029 |                   15 |
| 15 | Complex cultivation patterns                                                           |      4358 |        0.598 |      0.434 |      0.541 |               -0.057 |                   16 |
| 16 | Agro-forestry areas                                                                    |      2005 |        0.735 |      0.635 |      0.666 |               -0.069 |                   17 |
| 17 | Moors, heathland and sclerophyllous vegetation                                         |       757 |        0.404 |      0.151 |      0.311 |               -0.092 |                   18 |
| 18 | Urban fabric                                                                           |      2554 |        0.704 |      0.672 |      0.606 |               -0.097 |                   19 |

## Paired differences (95 % bootstrap interval)

|    | comparison          | metric   |   delta |      lo |     hi |
|---:|:--------------------|:---------|--------:|--------:|-------:|
|  0 | optical_minus_radar | micro    |  0.0782 |  0.0752 | 0.0812 |
|  1 | optical_minus_radar | macro    |  0.0883 |  0.0801 | 0.0986 |
|  2 | fused_minus_optical | micro    |  0.002  | -0.0002 | 0.0043 |
|  3 | fused_minus_optical | macro    | -0.0063 | -0.0133 | 0.0035 |
|  4 | fused_minus_radar   | micro    |  0.0802 |  0.0774 | 0.083  |
|  5 | fused_minus_radar   | macro    |  0.0821 |  0.0715 | 0.0936 |

## Hypothesis scorecard

|    | hypothesis                                                                      | evidence                                                                                                   | verdict       |
|---:|:--------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------|:--------------|
|  0 | H1: optical-only > radar-only                                                   | macro-F1 Δ = +0.0883 [+0.0801, +0.0986]                                                                    | supported     |
|  1 | H2: fused > both single sensors                                                 | vs optical Δ = -0.0063 [-0.0133, +0.0035]; vs radar Δ = +0.0821 [+0.0715, +0.0936]                         | not supported |
|  2 | H3: crops/pasture/shrub most hurt, water/built-up least hurt by missing optical | top-5 hits: Permanent crops; most robust hits: Industrial or commercial units, Inland waters, Urban fabric | not supported |

## Artefacts

- `sample_patch_ids.csv` — the O1 sample (patch_id, split, labels, country)
- `runs/<data-mode>/<sensor>_seed<seed>/` — record, history, per-class table, best checkpoint, test probabilities
- `class_sensor_loss.csv`, `class_sensor_loss_ci.csv` — RQ2 rankings
- `ci_overall.csv`, `runs.csv`, `per_class_mean.csv` — aggregate metrics
- `figures/` — dataset overview, patch examples, training curves, overall metrics, per-class F1, ranking, scatter, heatmap
