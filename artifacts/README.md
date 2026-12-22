# Versions (the `artifacts/` folder)

Each `vNN` folder below is one run. The current notebook is `land_cover.ipynb` in the repository root.

One folder per run. Each folder holds the notebook that ran, the small outputs, and a `VERSION_NOTE.md` that says what we did and what we learned.

| Version | Setting | Micro-F1 (optical / radar / fused) | Note |
|---|---|---|---|
| [v15](v15/VERSION_NOTE.md) | ResNet-50, all 96,007 patches, 1 seed, 3 epochs, Kaggle CPU | 0.7228 / 0.6589 / 0.7243 | Pilot. Released as `v1.0.0-alpha.1`. |
| [v15_local](v15_local/VERSION_NOTE.md) | same experiment, Mac CPU | 0.7162 / 0.6380 / 0.7182 | Local run. [Compared with v15](v15_local/COMPARISON.md). |
| [v20](v20/VERSION_NOTE.md) | ResNet-50, all 96,007 patches, 2 seeds, 5 epochs, Kaggle GPU | 0.7407 / 0.6661 / 0.7394 (mean of seeds) | Interim. Extra evaluation added. |
| [v21](v21/VERSION_NOTE.md) | ResNet-50, all 96,007 patches, 3 seeds, 15 epochs, Kaggle GPU | 0.7516 / 0.6992 / 0.7561 (mean of seeds) | Final run. H1 supported; H2 and H3 not supported. |

Other runs (the 1% test run `v17` / `v17_local` and a Kaggle-vs-local comparison for it) are on the branch `v17-comparison`.

## How to add a version

1. `kaggle kernels output <owner>/<kernel>/<N> -p <tmp>` and `kaggle kernels pull <owner>/<kernel>/<N> -p <tmp> -m`.
2. Create `artifacts/vNN/`. Copy in the pulled notebook as `land_cover.ipynb` and `kernel-metadata.json`.
3. Copy the output to `artifacts/vNN/artifacts/`. Leave out `runs/`, `*.npy` and `sample_patch_ids.csv` (they are large and git-ignored).
4. Copy `_TEMPLATE.md` to `artifacts/vNN/VERSION_NOTE.md` and fill it in.
5. Add a row to the table above.
