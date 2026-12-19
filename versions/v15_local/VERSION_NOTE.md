# v15_local: the same experiment run on a Mac CPU (before the Kaggle versions)

Compare with the Kaggle output in [`COMPARISON.md`](COMPARISON.md) and the Kaggle output in [`../v15/`](../v15/VERSION_NOTE.md).

| | |
|---|---|
| Where it ran | Local machine, CPU only, no data workers (`num_workers = 0`) |
| Run dates | Checkpoints dated 2026-12-09 (optical, radar) and 2026-12-10 (fused) |
| Total time | 93,820 s of training (26.1 h) |
| Notebook | Not stored here. The code was an earlier form of `land_cover.ipynb` (the repository's first commit called it `land_cover_small_patches.ipynb`), and we can no longer tell which exact version ran |
| Output | `artifacts/` in this folder, restored from the original repository history (figures, CSVs, `metrics.json`, `RESULTS.md`) |
| Not stored in git | `artifacts/runs/` (checkpoints and test probabilities, kept on the local disk) |

## Goal

Run the whole experiment once on every patch of the 20% archive: ResNet-50 on optical, radar and fused inputs. This was the first complete run.

## Settings

Same experiment as Kaggle v15 (and v14): all 96,007 patches (47,573 / 24,469 / 23,965), seed 42, 3 epochs, batch size 32, AdamW lr 1e-3, threshold 0.5, ImageNet weights.

## Results

| Input | Micro-F1 | Macro-F1 | mAP | Train time |
|---|---|---|---|---|
| Optical (S2) | 0.7162 | 0.5621 | 0.6379 | 6.3 h (22,636 s) |
| Radar (S1) | 0.6380 | 0.4738 | 0.5753 | 6.6 h (23,934 s) |
| Fused (S1 + S2) | 0.7182 | 0.5558 | 0.6524 | 13.1 h (47,250 s) |

Hypothesis scorecard: H1 supported (macro-F1 +0.0883, interval [+0.0801, +0.0986]). H2 not supported (fused vs optical -0.0063, interval [-0.0133, +0.0035]). H3 not supported (only Permanent crops in the predicted top 5). Same verdicts as v14 and v15.

## What we learned

- The Mac run and the Kaggle run (also on a CPU) agree on the ranking (optical close to fused, radar clearly lower), but the numbers differ slightly. The runs use different hardware and mixed-precision paths, so they are not bit-for-bit repeatable.
- The Kaggle CPU was 2.8 times faster than this Mac for the same work in total (9.2 h against 26.1 h), and 4 times faster for the fused input. Neither run used a GPU.

## Known limits

Pilot only: 1 seed, 3 epochs.
