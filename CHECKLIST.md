# Phase 2 checklist: Pattern Recognition project

Due: **22 December 2026, 22:59** (Teams). Only one student of the group submits.
Submission title: `Phase 2 - Proposal and Code Implementation - <Your Name>`

**Status on 21 Dec 2026: 41 done, 17 to do (custom CNN and front end dropped).** Kaggle v20 (GPU, 2 seeds, 5 epochs) is finished locally in `kaggle_output_v20/`. The submission proposal is in `assignement/` (docx and PDF). Biggest gaps: custom CNN, confusion matrix, classification report, a larger final run, Zenodo DOI.

Tick a box when the item is done and checked. `[x]` = already true today (21 Dec 2026).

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
- [x] Table 3 updated to Kaggle v20 (2 seeds, 5 epochs) and labelled "interim"
- [x] Submission copy built into `assignement/Phase2_Proposal_Group24.docx` (run `proposal/build_proposal_pm.py`)
- [ ] After the final run: replace Table 3 with the final scores
- [ ] Fill in the Zenodo DOI and the public Kaggle notebook link
- [ ] Open `assignement/Phase2_Proposal_Group24.pdf` (already exported) and check the layout

## B. Code (`land_cover.ipynb`)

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

- [x] Transfer learning: ResNet-50 with ImageNet weights, all three inputs
- ~~Custom CNN from scratch and the comparison table~~ dropped by decision on 21 Dec 2026; removed from the proposal (RQ3, H4)
- [x] Confusion matrices (per class 2 × 2, plus 19 × 19 co-occurrence), figures 08 and 09
- [x] Classification report (precision, recall, F1, support per class)
- [x] Subset accuracy and Hamming accuracy next to F1
- [ ] Final run (v20 was only 2 seeds, 5 epochs; four of six runs were still improving): `epochs = 15`, `seeds = (42, 1337, 2026)` (about 6 h on a T4; notebook is already set to this), `batch_size = 128` on Kaggle GPU (see `todo_note.pdf`)
- [x] Extras: ROC curves, Grad-CAM maps, error analysis (figures 10 to 12)
- [ ] Notebook runs top to bottom on Kaggle with no manual edits (new cells 8b and 8c were tested locally on the v20 output only)
- [ ] Clear outputs of old runs, then re-run so figures match the code
- [x] Keep `kaggle_push/land_cover.ipynb` in sync with `land_cover.ipynb` (synced 21 Dec; repeat after any edit)

## C. Front end (SE students only)

Skipped by decision on 21 Dec 2026. Removed from the proposal.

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
- [x] Zenodo: connected, `v1.0.0` archived. Concept DOI 10.5281/zenodo.25492135 (v1.0.0: 10.5281/zenodo.25492136). Publish a new release after PR #4 so the archive has the final code
- [x] Add the DOI badge to the README and the DOI to the proposal

## F. Teams submission

- [ ] Complete proposal document (docx or PDF)
- [ ] Public GitHub repository link
- [ ] Kaggle notebook link
- [ ] Zenodo DOI link (https://doi.org/10.5281/zenodo.25492135)
- [ ] Open every link in a private browser window to confirm it works
- [ ] Submit with the correct title, once, from one group member
