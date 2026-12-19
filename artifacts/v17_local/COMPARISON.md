# v17 (Kaggle CPU) vs v17_local (Mac CPU)

Same notebook, same 960 patches (`sample_patch_ids.csv` is byte-identical), same seed 42, 3 epochs, batch size 32. Both ran on a CPU: PyTorch reported `Device: cpu` in both logs. This is a cleaner comparison than v15, because the notebook is exactly the same on both sides.

| | Kaggle (v17) | Local (v17_local) |
|---|---|---|
| Hardware | Kaggle CPU (no GPU was used) | Mac CPU |
| PyTorch | 2.11.0 (CPU build) | 2.15.0 |
| Data workers | 4 | 0 |
| Output | `../v17/artifacts/` | `artifacts/` (this folder) |
| Notes | `../v17/VERSION_NOTE.md` | `VERSION_NOTE.md` (this folder) |

## Overall scores (240 test patches)

| Input | Micro-F1 local | Micro-F1 Kaggle | Δ | Macro-F1 local | Macro-F1 Kaggle | Δ | mAP local | mAP Kaggle | Δ |
|---|---|---|---|---|---|---|---|---|---|
| Optical (S2) | 0.5035 | 0.5326 | +0.0291 | 0.3185 | 0.3286 | +0.0101 | 0.4644 | 0.4172 | -0.0473 |
| Radar (S1) | 0.4252 | 0.4545 | +0.0293 | 0.2445 | 0.2490 | +0.0045 | 0.3962 | 0.3873 | -0.0089 |
| Fused (S1 + S2) | 0.4816 | 0.5257 | +0.0440 | 0.3163 | 0.3295 | +0.0133 | 0.4067 | 0.4359 | +0.0292 |

Δ = Kaggle minus local.

## Training time (3 epochs)

| Input | Local | Kaggle |
|---|---|---|
| Optical (S2) | 784 s | 153 s |
| Radar (S1) | 109 s | 121 s |
| Fused (S1 + S2) | 118 s | 121 s |
| Total | 1011 s | 394 s |

The optical run on the Mac took 784 s against 109 s for radar. On Kaggle, optical took 153 s. The slow local optical run was most likely a cold first read of the archive from disk.

## Per-class F1: largest differences

Mean absolute difference over all 57 values (19 classes × 3 inputs): 0.089. 20 of the 57 values are identical, and all 20 are 0 in both runs.

| Input | Class | Test positives | Local | Kaggle | Δ |
|---|---|---|---|---|---|
| Radar (S1) | Marine waters | 23 | 0.930 | 0.414 | -0.516 |
| Radar (S1) | Land principally occupied by agriculture, with significant areas of natural vegetation | 65 | 0.030 | 0.347 | +0.317 |
| Optical (S2) | Inland waters | 34 | 0.590 | 0.280 | -0.310 |
| Fused (S1 + S2) | Permanent crops | 12 | 0.300 | 0.000 | -0.300 |
| Radar (S1) | Urban fabric | 27 | 0.465 | 0.194 | -0.272 |
| Fused (S1 + S2) | Inland waters | 34 | 0.780 | 0.511 | -0.269 |
| Radar (S1) | Arable land | 103 | 0.432 | 0.693 | +0.261 |
| Radar (S1) | Broad-leaved forest | 63 | 0.259 | 0.516 | +0.257 |

## Hypotheses

| | v17_local | v17 (Kaggle) |
|---|---|---|
| H1 optical > radar | supported | supported |
| H2 fused > both | not supported | not supported |
| H3 crops / pasture / shrub most hurt | supported | not supported |

H3 flips between the two runs. The top-5 list differs by one class (Permanent crops in the local run, Transitional woodland and shrub in the Kaggle run). With 240 test patches and a few positives per class, this verdict is not stable.

## Reading

- The settings and the data are identical, yet the scores differ: micro-F1 is higher on Kaggle for all three inputs (by +0.03 for optical, +0.03 for radar and +0.04 for fused), and macro-F1 is higher on Kaggle by +0.010 (optical), +0.005 (radar) and +0.013 (fused). On mAP, Kaggle is lower for optical (-0.047) and radar (-0.009) and higher for fused (+0.029).
- So run-to-run differences of a few points can come from the machine alone (different PyTorch version, thread scheduling, data-loading workers) even with the same seed. Differences of this size between two inputs in a 1-seed run should not be read as real effects.
- Per-class F1 moves a lot: the mean absolute difference is 0.089, and the largest is 0.516 (radar, Marine waters: 0.930 locally, 0.414 on Kaggle). Classes with few test positives are the most unstable.
- The ranking is the same in both: optical and fused close together, radar clearly lower.
- This is a reason to use several seeds and a larger sample before trusting any ordering that is close.
