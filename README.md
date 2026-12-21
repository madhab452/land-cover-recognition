# Land-cover recognition when optical imagery is unavailable

Radar-only, optical-only and fused CNNs on BigEarthNet v2.0.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25492135.svg)](https://doi.org/10.5281/zenodo.25492135)
Group 24 (Lumbini Bros): Madhab Acharya, Paras Ayer.
Pattern Recognition, Project Phase 2. Advanced Research Methodologies proposal: Topic 46.

Clouds block optical satellites. Then land-cover maps must come from radar. This project trains the same CNN on three inputs (Sentinel-2 optical, Sentinel-1 radar, and both) and measures how much accuracy each of the 19 land-cover classes loses when one sensor is missing.

- Zenodo DOI (all versions): [10.5281/zenodo.25492135](https://doi.org/10.5281/zenodo.25492135). The v1.0.0 record is [10.5281/zenodo.25492136](https://doi.org/10.5281/zenodo.25492136).
- Proposal: [`proposal/proposal_pm.docx`](proposal/proposal_pm.docx) (Phase 2), [`proposal/proposal_arm.docx`](proposal/proposal_arm.docx) (original)
- Checklist and status: [`CHECKLIST.md`](CHECKLIST.md)
- Kaggle notebook: https://www.kaggle.com/code/madhab452/land-cover-recognition-without-optical-imagery (the notebook is private until we make it public)

## Status

This is a work in progress. The results below are from a **pilot** (1 seed, 3 epochs). They show the ranking of the inputs, not final accuracy. The final run (more seeds and epochs) is not done.

What is done: dataset loading, preprocessing, train/validation/test split, augmentation, ResNet-50 (ImageNet transfer learning) on three inputs, evaluation (micro/macro-F1, mAP, bootstrap intervals), training curves, per-class ranking by sensor loss, saved figures.

Also done (computed from the Kaggle v20 run, see [`artifacts/v20/`](artifacts/v20/VERSION_NOTE.md)): classification report, subset and Hamming accuracy, confusion matrices, ROC curves, error analysis, Grad-CAM.

What is not done yet: the final run (more epochs, 3 seeds). We dropped the from-scratch CNN and the front end. See [`CHECKLIST.md`](CHECKLIST.md).

## Results so far (pilot)

Kaggle version 15 (ran on CPU): ResNet-50, all 96,007 patches, 1 seed, 3 epochs, test set of 23,965 patches.

| Input | Micro-F1 | Macro-F1 | mAP |
|---|---|---|---|
| Optical (S2) | 0.7228 | 0.5737 | 0.6455 |
| Radar (S1) | 0.6589 | 0.4996 | 0.5694 |
| Fused (S1 + S2) | 0.7243 | 0.5699 | 0.6439 |

Optical beats radar (H1 supported). Fused is not clearly better than optical (H2 not supported at 3 epochs). Figures are in [`artifacts/v15/artifacts/figures/`](artifacts/v15/artifacts/figures/). Each run has its own note in [`artifacts/`](artifacts/README.md), including a comparison of the Kaggle run with a local CPU run.

## Data

[BigEarthNet v2.0 (reBEN)](https://bigearth.net), Sentinel-1 / Sentinel-2 patch pairs from 10 European countries, 19 land-cover classes, multi-label, 120 × 120 pixels per patch.

We use a **20% stratified sample**: 96,007 patches (47,573 train / 24,469 validation / 23,965 test) with the official geographic split. Optical has 10 bands, radar has VV and VH. The sample was built from the public mirror [`hackelle/BigEarthNetV2-LMDB`](https://huggingface.co/datasets/hackelle/BigEarthNetV2-LMDB) and packed for Kaggle as `madhab452/ben-v2-20pct-packed`. See [`packaging/README.md`](packaging/README.md) for the format, size (24.6 GB) and how it was built.

The data is **not** in this repository. BigEarthNet v2.0 is released under CDLA-Permissive-1.0. Please cite:

> Clasen, K. N., Hackel, L., Burgert, T., Sumbul, G., Demir, B., & Markl, V. (2025). reBEN: Refined BigEarthNet Dataset for Remote Sensing Image Analysis. IGARSS 2025, 1264–1268. https://doi.org/10.1109/igarss55030.2025.11242834

## How to run

The whole experiment is one notebook: [`land_cover.ipynb`](land_cover.ipynb). All settings are in the `Config` cell. `SETTINGS.md` explains each value.

Main settings:

| Setting | Meaning |
|---|---|
| `sample_fraction` | Share of the 96,007-patch archive to use. `1.0` = all, `0.01` = about 960 patches |
| `seeds` | Training seeds |
| `epochs` | Maximum epochs (early stopping after 7 without gain) |
| `batch_size` | 128 on GPU, 32 on CPU |

### On Kaggle

1. Create a notebook from `land_cover.ipynb`, turn on GPU and internet. **Check that the log prints `Device: cuda`.** Our Kaggle runs (v15 and others) printed `Device: cpu` even though the metadata asked for a GPU, so they ran on the CPU.
2. Attach the dataset `madhab452/ben-v2-20pct-packed`.
3. Run all cells. Output goes to `/kaggle/working/artifacts`.

`kaggle_push/` holds the notebook and metadata used with `kaggle kernels push`.

### Locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# put the packed archive in data_20pct/ (see packaging/README.md), then:
jupyter lab land_cover.ipynb        # Run All
```

Each local run writes to a new `artifacts-YYYY-MM-DD_HHMMSS/` folder. On a CPU, a full run on all patches takes more than a day; use a small `sample_fraction` to test (1% with 3 epochs took about 17 min on a Mac).

## Repository map

| Path | Contents |
|---|---|
| `land_cover.ipynb` | The experiment (current notebook) |
| `artifacts/vNN/` | One folder per run: notebook, small outputs (`artifacts/`), figures and a version note |
| `proposal/` | Proposals (docx) and the script that builds the Phase 2 one |
| `packaging/`, `tools/` | How the 20% archive was built and packed |
| `SETTINGS.md` | Every setting, the proposal value and why it differs |
| `CHECKLIST.md` | Phase 2 checklist |

## License

Code, notes and documents: [MIT](LICENSE). Data: CDLA-Permissive-1.0 (see above).
