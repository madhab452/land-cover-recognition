# v15 (Kaggle CPU) vs v15_local (Mac CPU)

Both runs use the same experiment: ResNet-50 with ImageNet weights, all 96,007 patches (47,573 / 24,469 / 23,965), seed 42, 3 epochs, batch size 32, AdamW lr 1e-3, threshold 0.5.

| | Kaggle (v15) | Local |
|---|---|---|
| Hardware | Kaggle CPU (log: `Device: cpu`), 4 data workers | Mac CPU, 0 data workers |
| Output | `../v15/artifacts/` | `artifacts/` (this folder) |
| Notes | `../v15/VERSION_NOTE.md` | `VERSION_NOTE.md` (this folder) |

The local run used an earlier form of the notebook (see `VERSION_NOTE.md` in this folder). The settings are the same; the code may differ in small ways.

## Overall scores (test set, 23,965 patches)

| Input | Micro-F1 local | Micro-F1 Kaggle | Δ | Macro-F1 local | Macro-F1 Kaggle | Δ | mAP local | mAP Kaggle | Δ |
|---|---|---|---|---|---|---|---|---|---|
| Optical (S2) | 0.7162 | 0.7228 | +0.0066 | 0.5621 | 0.5737 | +0.0116 | 0.6379 | 0.6455 | +0.0076 |
| Radar (S1) | 0.6380 | 0.6589 | +0.0209 | 0.4738 | 0.4996 | +0.0258 | 0.5753 | 0.5694 | -0.0060 |
| Fused (S1 + S2) | 0.7182 | 0.7243 | +0.0061 | 0.5558 | 0.5699 | +0.0141 | 0.6524 | 0.6439 | -0.0085 |

Δ = Kaggle minus local. Kaggle is higher on micro-F1 and macro-F1 for all three inputs. On mAP, Kaggle is higher for optical and lower for radar and fused.

## Training time

| Input | Local | Kaggle | Local / Kaggle |
|---|---|---|---|
| Optical (S2) | 6.3 h (22,636 s) | 3.1 h (11,078 s) | 2.0× |
| Radar (S1) | 6.6 h (23,934 s) | 2.9 h (10,396 s) | 2.3× |
| Fused (S1 + S2) | 13.1 h (47,250 s) | 3.3 h (11,701 s) | 4.0× |
| Total | 26.1 h | 9.2 h | 2.8× |

## Per-class F1: largest differences

Mean absolute difference over all 57 values (19 classes × 3 inputs): 0.054. Largest: 0.261.

| Input | Class | Local | Kaggle | Δ |
|---|---|---|---|---|
| Optical (S2) | Coastal wetlands | 0.083 | 0.345 | +0.261 |
| Fused (S1 + S2) | Coastal wetlands | 0.143 | 0.375 | +0.232 |
| Radar (S1) | Moors, heathland and sclerophyllous vegetation | 0.151 | 0.365 | +0.213 |
| Fused (S1 + S2) | Moors, heathland and sclerophyllous vegetation | 0.311 | 0.516 | +0.205 |
| Optical (S2) | Moors, heathland and sclerophyllous vegetation | 0.404 | 0.218 | -0.185 |
| Radar (S1) | Land principally occupied by agriculture, with significant areas of natural vegetation | 0.381 | 0.534 | +0.153 |
| Fused (S1 + S2) | Industrial or commercial units | 0.360 | 0.228 | -0.133 |
| Fused (S1 + S2) | Urban fabric | 0.606 | 0.732 | +0.126 |

## Hypotheses

Both runs give the same verdicts: H1 supported, H2 not supported, H3 not supported. The intervals are in each run's `hypothesis_scorecard.csv`.

## Reading

- The ranking is the same in both runs: optical and fused close together, radar clearly lower.
- The numbers are not identical. The largest gap is radar (micro-F1 +0.0209, macro-F1 +0.0258 on Kaggle).
- Per-class differences are largest for rare classes (Coastal wetlands has 23 test patches), where a few patches change F1 a lot.
- We cannot say from two runs how much of the gap comes from hardware, the data-loading path, or code differences, because the local run used an earlier form of the notebook. A repeat of the same notebook on both machines would separate these.
