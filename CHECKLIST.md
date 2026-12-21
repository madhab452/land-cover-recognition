# Phase 2 checklist: Pattern Recognition project

Due: **22 December 2026, 22:59** (Teams). Only one student of the group submits.
Submission title: `Phase 2 - Proposal and Code Implementation - Madhab Acarya`

**Status on 21 Dec 2026: 55 done, 14 to do (custom CNN and front end dropped).** Kaggle v21 (GPU T4, 3 seeds, 15 epochs) finished and is in `artifacts/v21/`. PR #4 is merged and release v2.0.0 is published and archived on Zenodo. Zenodo DOI is in the README, proposal and `CITATION.cff`. Biggest gap: Teams submission (folder `submission_phase2/`, local only).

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
- [x] Table 3 updated to Kaggle v21 (3 seeds, 15 epochs)
- [x] Training table (4.6) says 15 epochs, 3 seeds
- [x] Submission copy built into `assignement/Phase2_Proposal_Group24.docx` (run `proposal/build_proposal_pm.py`)
- [x] v21 scores in Table 3; H1 supported, H2 and H3 not supported; "interim" wording removed
- [x] Zenodo DOI filled in (10.5281/zenodo.25492135)
- [x] Kaggle notebook link is in the proposal (the notebook is now public)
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
- [x] Notebook set to `epochs = 15`, `seeds = (42, 1337, 2026)`, `batch_size = 128`; pushed to Kaggle as **v21** (GPU T4 x2, only the first GPU is used). About 6 h
- [x] v21 finished (status COMPLETE, no errors; about 40 to 60 min per run). The log is JSON-wrapped, so `cuda` is not greppable; the run times fit a GPU
- [x] v21 output downloaded; `artifacts/v21/` added with a version note; `artifacts/README.md` updated
- [x] Logs: progress bars and summary tables are printed; the per-epoch log of each run is a table with the first 5 and last 5 epochs. The notebook file has no saved outputs. Note: Kaggle v21 ran the earlier quiet version (same code, fewer prints)
- [x] Extras: ROC curves, Grad-CAM maps, error analysis (figures 10 to 12)
- [ ] Notebook runs top to bottom on Kaggle with no manual edits (new cells 8b and 8c were tested locally on the v20 output only)
- [ ] Check that the v21 figures match the code (including `03_training_curves.png`: loss against epoch)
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
- [x] Tag a release (`v1.0.0`, archived by Zenodo; it has the code from before the v20 results)
- [x] Merge PR #4 (release): https://github.com/madhab452/land-cover-recognition/pull/4
- [x] Publish release `v2.0.0` (Zenodo archived it under the same DOI; checked)
- [ ] Optional: make `LICENSE` plain MIT text so GitHub shows the license (it shows "Other" now)

## E. External links

- [x] Kaggle notebook is public (confirmed by Madhab, 21 Dec); link is in the README and the proposal
- [ ] Kaggle notebook runs top to bottom (wait for v21 to finish without errors)
- [x] Kaggle dataset (`madhab452/ben-v2-20pct-packed`) is public (confirmed by Madhab, 21 Dec)
- [x] Zenodo: connected, `v1.0.0` archived. Concept DOI 10.5281/zenodo.25492135 (v1.0.0: 10.5281/zenodo.25492136). Publish a new release after PR #4 so the archive has the final code
- [x] Add the DOI badge to the README and the DOI to the proposal

## F. Teams submission

- [ ] Complete proposal document (docx or PDF)
- [ ] Public GitHub repository link
- [ ] Kaggle notebook link
- [ ] Zenodo DOI link (https://doi.org/10.5281/zenodo.25492135)
- [ ] Open every link in a private browser window to confirm it works
- [ ] Submit with the correct title, once, from one group member

## G. Previous submission (hands-on assignment)

- [ ] Send an email about the earlier hands-on assignment, which I forgot to submit (write who to send it to and what to attach: ______)
- [ ] Do it before or together with the Phase 2 submission on 22 Dec
