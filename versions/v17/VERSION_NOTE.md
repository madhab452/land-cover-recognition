# v17: 1% of the archive, 1 seed, 3 epochs, Kaggle (CPU)

| | |
|---|---|
| Kaggle notebook version | 17 (`madhab452/land-cover-recognition-without-optical-imagery`) |
| Run date | 2026-12-19 (pushed in the evening; about 11 min of Kaggle run time per the log) |
| Hardware | **Kaggle CPU.** The log says `Device: cpu` and `PyTorch 2.11.0+cpu`, although the kernel metadata has `enable_gpu: true`. No GPU was used |
| Notebook | `land_cover.ipynb` in this folder (the exact Kaggle v17 source; identical to the notebook that was pushed) |
| Output | `artifacts/` in this folder |
| Same notebook run locally | [`../v17_local/`](../v17_local/VERSION_NOTE.md); side by side in [`../v17_local/COMPARISON.md`](../v17_local/COMPARISON.md) |
| Not stored in git | `runs/` (checkpoints and test probabilities), `*.npy`, `sample_patch_ids.csv` |

## Goal of this version

Run the notebook with the restored `sample_fraction` setting on Kaggle, and compare it with the same notebook run on the Mac (v17_local).

## What changed from the previous version

Compared with [v15](../v15/VERSION_NOTE.md): `Config.sample_fraction` and `Config.sample_seed` are back. The setting is `sample_fraction = 0.01`, 1 seed, 3 epochs. Same 960 patches as the local run (the `sample_patch_ids.csv` files are byte-identical).

## Settings

| Setting | Value |
|---|---|
| data | 960 patches (1.0% of 96,007): 476 train / 244 validation / 240 test |
| model | torchvision ResNet-50, ImageNet weights |
| seeds | 42 |
| epochs | 3 |
| batch size | 32 (the notebook picks 128 only when CUDA is available) |
| data workers | 4 |

## Results

| Input | Micro-F1 | Macro-F1 | mAP | Train time |
|---|---|---|---|---|
| Optical (S2) | 0.5326 | 0.3286 | 0.4172 | 153 s |
| Radar (S1) | 0.4545 | 0.2490 | 0.3873 | 121 s |
| Fused (S1 + S2) | 0.5257 | 0.3295 | 0.4359 | 121 s |

Hypothesis scorecard: H1 supported (macro-F1 +0.0796, interval [+0.0485, +0.1129]). H2 not supported (fused vs optical +0.0010, interval [-0.0295, +0.0313]). H3 not supported (top-5 includes Complex cultivation patterns, Pastures and Transitional woodland, shrub).

## What we learned

- **The Kaggle runs did not use the GPU.** v14, v15 and v17 all logged `Device: cpu`. Earlier notes called them "T4 GPU" runs. That was wrong and has been corrected. Likely cause (not confirmed): `kernel-metadata.json` pins a `docker_image` digest, which may be the CPU image.
- The same notebook gives different scores on Kaggle and on the Mac, even with the same data and seed (see the comparison). Differences of a few points in a 1-seed, 960-patch run are noise.
- H3 changes verdict between the two runs, so it should not be read from a run this small.

## Known limits

960 patches, 1 seed, 3 epochs. Not a result to report.

## Next version

Fix the GPU setup first (check the pinned image, then confirm `Device: cuda` in the log). Then raise `sample_fraction`, `epochs` and `seeds`.
