# Land-cover recognition when optical imagery is unavailable

Radar-only, optical-only and fused CNNs on BigEarthNet v2.0.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25492135.svg)](https://doi.org/10.5281/zenodo.25492135)
Group 24 (Lumbini Bros): Madhab Acharya, Paras Ayer.
Pattern Recognition, Project Phase 2.

Clouds block optical satellites. Then land-cover maps must come from radar. This project trains the same CNN on three inputs (Sentinel-2 optical, Sentinel-1 radar, and both) and measures how much accuracy each of the 19 land-cover classes loses when one sensor is missing.

- Zenodo DOI (all versions): [10.5281/zenodo.25492135](https://doi.org/10.5281/zenodo.25492135). The v1.0.0 record is [10.5281/zenodo.25492136](https://doi.org/10.5281/zenodo.25492136).
- Proposal: [`proposal/proposal_pattern_22.pdf`](proposal/proposal_pattern_22.pdf) ([docx](proposal/proposal_pattern_22.docx))
- Kaggle notebook: https://www.kaggle.com/code/madhab452/land-cover-recognition-without-optical-imagery
- Model weights for the demo: https://huggingface.co/madhab452/land-cover-resnet50

## Status

Phase 2 is complete. The final run is Kaggle version 21 (3 seeds, up to 15 epochs, all 96,007 patches). H1 is supported, H2 and H3 are not supported (see the results below and [`artifacts/v21/`](artifacts/v21/VERSION_NOTE.md)).

What is done:
- Pipeline: dataset loading, preprocessing, train/validation/test split, augmentation, ResNet-50 (ImageNet transfer learning) on three inputs.
- Evaluation: micro/macro-F1, mAP, bootstrap intervals, classification report, subset and Hamming accuracy, confusion matrices, ROC curves, error analysis, Grad-CAM, training curves, per-class ranking by sensor loss, saved figures.
- Front end: a demo app and a results dashboard (see [Front end](#front-end-demo-app)).
- Proposal: [`proposal/`](proposal/).

We left out a from-scratch CNN. The assignment text is in [`assignment.md`](assignment.md).

## Results (final run, Kaggle version 21)

ResNet-50, all 96,007 patches, 3 seeds (42, 1337, 2026), up to 15 epochs, Kaggle GPU. Test set of 23,965 patches, mean ± std over seeds.

| Input | Micro-F1 | Macro-F1 | mAP |
|---|---|---|---|
| Optical (S2) | 0.7516 ± 0.0064 | 0.6325 ± 0.0128 | 0.6906 ± 0.0136 |
| Radar (S1) | 0.6992 ± 0.0046 | 0.5692 ± 0.0043 | 0.6196 ± 0.0048 |
| Fused (S1 + S2) | 0.7561 ± 0.0015 | 0.6397 ± 0.0038 | 0.6980 ± 0.0031 |

H1 is supported: optical beats radar by +0.0728 macro-F1 (95% interval +0.0611 to +0.0856). H2 is not supported: fused equals optical (+0.0002, interval -0.0103 to +0.0097). H3 is not supported: only 1 of 5 expected-sensitive classes is proven (Permanent crops), while 3 of 4 robust classes are proven (Inland waters, Marine waters, Urban fabric). Figures and tables are in [`artifacts/v21/`](artifacts/v21/VERSION_NOTE.md). Earlier runs (pilot v15 and the 5-epoch run v20) are listed in [`artifacts/`](artifacts/README.md).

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

## Front end (demo app)

A small web app in [`frontend/`](frontend/README.md) lets you try the trained models without code. In the sidebar you pick a test patch and a model input (optical, radar or fused). The page shows the optical picture and the two radar bands, and **Predict** draws a bar chart of the predicted land-cover classes and a Grad-CAM map (where the model looks) for the top class. A second tab, **Results dashboard**, shows the numbers and graphs of any run in `artifacts/vNN/`.

```bash
pip install -r frontend/requirements.txt
python frontend/app.py        # open the printed local URL
```

The first run downloads the model weights (about 95 MB each) from Hugging Face: [`madhab452/land-cover-resnet50`](https://huggingface.co/madhab452/land-cover-resnet50).

## Repository map

| Path | Contents |
|---|---|
| `land_cover.ipynb` | The experiment (current notebook) |
| `artifacts/vNN/` | One folder per run: notebook, small outputs (`artifacts/`), figures and a version note |
| `frontend/` | Demo web app (Gradio): predict from a patch and a results dashboard |
| `proposal/` | Proposals (docx) and the script that builds the Phase 2 one |
| `packaging/`, `tools/` | How the 20% archive was built and packed |
| `SETTINGS.md` | Every setting, the proposal value and why it differs |

## License

Code, notes and documents: [MIT](LICENSE). Data: CDLA-Permissive-1.0 (see above).
