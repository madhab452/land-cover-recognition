# Versions (the `artifacts/` folder)

`land_cover.ipynb` here is the current notebook. Each `vNN` folder below is one run.

One folder per run. Each folder holds the notebook that ran, the small outputs, and a `VERSION_NOTE.md` that says what we did and what we learned.

| Version | Setting | Micro-F1 (optical / radar / fused) | Note |
|---|---|---|---|
| [v14](v14/VERSION_NOTE.md) | ResNet-50, all 96,007 patches, 1 seed, 3 epochs, Kaggle CPU | 0.7228 / 0.6589 / 0.7243 | Run before v15. Same scores as v15. Not on `main`. |
| [v15](v15/VERSION_NOTE.md) | ResNet-50, all 96,007 patches, 1 seed, 3 epochs, Kaggle CPU | 0.7228 / 0.6589 / 0.7243 | Pilot. Released as `v15`. |
| [v15_local](v15_local/VERSION_NOTE.md) | same experiment, Mac CPU | 0.7162 / 0.6380 / 0.7182 | Local run. [Compared with v15](v15_local/COMPARISON.md). |
| [v17_local](v17_local/VERSION_NOTE.md) | 1% of archive (960 patches), 1 seed, 3 epochs, Mac CPU | 0.5035 / 0.4252 / 0.4816 | Test of the `sample_fraction` setting. [Compared with Kaggle v17](v17_local/COMPARISON.md). Not on `main`. |
| [v17](v17/VERSION_NOTE.md) | 1% of archive (960 patches), 1 seed, 3 epochs, Kaggle CPU | 0.5326 / 0.4545 / 0.5257 | Same notebook as v17_local. Not on `main`. |

This is the `v17-comparison` branch (a draft PR, for reference only). It has the runs that were removed from `main`: v14, v17 and v17_local. v16 was cancelled before it finished.

## How to add a version

1. `kaggle kernels output <owner>/<kernel>/<N> -p <tmp>` and `kaggle kernels pull <owner>/<kernel>/<N> -p <tmp> -m`.
2. Create `artifacts/vNN/`. Copy in the pulled notebook as `land_cover.ipynb` and `kernel-metadata.json`.
3. Copy the output to `artifacts/vNN/artifacts/`. Leave out `runs/`, `*.npy` and `sample_patch_ids.csv` (they are large and git-ignored).
4. Copy `_TEMPLATE.md` to `artifacts/vNN/VERSION_NOTE.md` and fill it in.
5. Add a row to the table above.
