# Phase 2 checklist: Pattern Recognition project

Due: **22 December 2026, 22:59** (Teams). Only one student of the group submits.
Submission title: `Phase 2 - Proposal and Code Implementation - <Your Name>`

**Status on 19 Dec 2026: 34 done, 28 to do.** Pushed to GitHub: Kaggle v15 code and output, proposal, checklist. Biggest gaps: custom CNN, confusion matrix, classification report, a larger final run, Zenodo DOI.

Tick a box when the item is done and checked. `[x]` = already true today (19 Dec 2026).

Version history and what each run did: `artifacts/README.md`.

## A. Proposal document (`proposal/proposal_pm.docx`)

- [x] Project title
- [x] Background and motivation
- [x] Problem statement
- [x] Dataset name and link
- [x] Dataset description: number of images, number of classes, image type
- [x] Class distribution
- [x] Research questions
- [x] Expected results
- [x] Proposed methodology
- [x] CNN model design
- [x] Transfer-learning model
- [x] Evaluation metrics
- [x] Expected figures and tables
- [ ] Read it once; check the numbers against `artifacts/<latest>/artifacts/` after the final run
- [x] Pilot scores (Table 3) updated to Kaggle v15 and labelled "pilot"
- [ ] After the final run: replace Table 3 with the final scores
- [ ] Fill in the Zenodo DOI and the public Kaggle notebook link
- [ ] Export to PDF and check the layout

## B. Code (`artifacts/land_cover.ipynb`)

Already in the notebook:

- [x] Dataset loading
- [x] Preprocessing, normalisation (train-only band statistics)
- [x] Train / validation / test split (official geographic split)
- [x] Data augmentation (flips, 90° rotations)
- [x] Model training (ResNet-50, optical / radar / fused)
- [x] Model evaluation (micro-F1, macro-F1, mAP, bootstrap CIs)
- [x] Accuracy / loss curves (`03_training_curves.png`)
- [x] Saving figures to `artifacts/figures/` (kept per version in `artifacts/vNN/artifacts/figures/`)
- [x] Comments and section explanations

Still to do:

- [ ] Custom CNN from scratch (4 conv blocks, as in proposal §4.5), for all three inputs
- [ ] Transfer-learning comparison: ResNet-50 vs custom CNN in one table
- [ ] Confusion matrices (per class 2 × 2, plus 19 × 19 co-occurrence)
- [ ] Classification report (precision, recall, F1, support per class)
- [ ] Subset accuracy and Hamming accuracy next to F1
- [ ] Final run: `epochs = 30`, `seeds = (42, 1337, 2026)`, `batch_size = 128` on Kaggle GPU (see `todo_note.pdf`)
- [ ] Extras: ROC curves, Grad-CAM maps, error analysis
- [ ] Notebook runs top to bottom on Kaggle with no manual edits
- [ ] Clear outputs of old runs, then re-run so figures match the code
- [ ] Keep `kaggle_push/land_cover.ipynb` in sync with `artifacts/land_cover.ipynb`

## C. Front end (SE students only)

- [ ] Small web app (Streamlit or Gradio): pick a patch, pick input type, show predictions
- [ ] Show Grad-CAM overlay
- [ ] Put it in `app/` with its own run instructions
- [ ] Save the best model weights the app needs (or document how to get them)

## D. GitHub repository (https://github.com/madhab452/land-cover-recognition)

- [x] Repository is **public**
- [x] `README.md`: project summary, results table, figures, folder map
- [x] README: dataset information and links (BigEarthNet, Kaggle dataset)
- [x] README: instructions for running the code (local and Kaggle)
- [x] `LICENSE` (code), and a note that the data is CDLA-Permissive-1.0
- [x] `requirements.txt` (or `environment.yml`) with versions
- [x] `CITATION.cff` (needed for a clean Zenodo record)
- [x] Output figures committed (`artifacts/v15/artifacts/figures/`)
- [x] Proposal committed (`proposal/`)
- [x] Notebook, `tools/`, `SETTINGS.md` committed; large data and checkpoints stay ignored
- [x] Tag a release, for example `v1.0`

## E. External links

- [ ] Kaggle notebook is public and runs; link copied
- [ ] Kaggle dataset (`madhab452/ben-v2-20pct-packed`) is public, or the notebook explains how to get the data
- [ ] Zenodo: connect GitHub, publish the `v1.0` release, copy the DOI
- [ ] Add the DOI badge to the README and the DOI to the proposal

## F. Teams submission

- [ ] Complete proposal document (docx or PDF)
- [ ] Public GitHub repository link
- [ ] Kaggle notebook link
- [ ] Zenodo DOI link
- [ ] Open every link in a private browser window to confirm it works
- [ ] Submit with the correct title, once, from one group member
