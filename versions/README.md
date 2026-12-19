# Versions

One folder per Kaggle run. Each folder holds the exact notebook that ran, the small output files, and a `VERSION_NOTE.md` that says what we did and what we learned.

| Version | Date | Setting | Micro-F1 (optical / radar / fused) | Note |
|---|---|---|---|---|
| [v14](v14/VERSION_NOTE.md) | output downloaded 2026-12-10 | ResNet-50, 1 seed, 3 epochs, Kaggle CPU | 0.7228 / 0.6589 / 0.7243 | First full-archive run. |
| [v15](v15/VERSION_NOTE.md) | pushed 2026-12-19 | ResNet-50, 1 seed, 3 epochs, Kaggle CPU | 0.7228 / 0.6589 / 0.7243 | Pilot. First version on GitHub. |
| [v15_local](v15_local/VERSION_NOTE.md) | 2026-12-09 to 12-10 | same experiment as v15, Mac CPU | 0.7162 / 0.6380 / 0.7182 | Local run. [Compared with v15](v15_local/COMPARISON.md). |
| [v17_local](v17_local/VERSION_NOTE.md) | 2026-12-19 | 1% of archive (960 patches), 1 seed, 3 epochs, Mac CPU | 0.5035 / 0.4252 / 0.4816 | Tests the restored `sample_fraction`. [Compared with Kaggle v17](v17_local/COMPARISON.md). |
| [v17](v17/VERSION_NOTE.md) | 2026-12-19 | 1% of archive (960 patches), 1 seed, 3 epochs, Kaggle CPU | 0.5326 / 0.4545 / 0.5257 | Same notebook as v17_local. |
| v16 | cancelled | planned: 3 seeds, 30 epochs, batch 128 | — | Cancelled before it finished (estimated 276 h at the CPU speed we really had). Kaggle numbers it 16, so the next push became v17. |

## How to add a version

1. `kaggle kernels output <owner>/<kernel>/<N> -p <tmp>` and `kaggle kernels pull <owner>/<kernel>/<N> -p <tmp> -m`.
2. Create `versions/vNN/`. Copy in the pulled notebook as `land_cover.ipynb` and `kernel-metadata.json`.
3. Copy the output to `versions/vNN/artifacts/`. Leave out `runs/`, `*.npy` and `sample_patch_ids.csv` (they are large and git-ignored).
4. Copy `_TEMPLATE.md` to `versions/vNN/VERSION_NOTE.md` and fill it in.
5. Add a row to the table above.
