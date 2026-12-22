# Pattern Recognition Project Phase II: Proposal and Code Implementation

**Due:** 22 December 2026, 22:59 (Teams). Multiple submissions are allowed.

## Instructions

Dear Students,

As part of this Pattern Recognition course, you will complete the selected group project. The goal is to help you apply the concepts learned in class, including supervised learning, neural networks, evaluation and research-style reporting.

Each group of two students (already formed) selects a project topic, implements a CNN-based solution, and prepares the final work as a research-style report and presentation.

The project is completed in three phases. **Only one student from the group must submit the project.**

## Phase 2: Proposal, Code Development and Technical Implementation

In the second phase, each student works on the project topic assigned by the instructor.

You must prepare a complete project proposal document and develop the full technical implementation of your CNN-based model.

The proposal must clearly explain the problem, dataset, methodology, expected results and research questions. The code must be written according to the proposed methodology and must be complete, clean and runnable.

The implementation should preferably be done in a Kaggle Notebook or another suitable Python environment. You may use TensorFlow/Keras or PyTorch, but the code must be clearly explained and reproducible.

> **Status for Group 24 (22 December 2026).** `[x]` = done, `[ ]` = not done. The note after each item says where it is.

### Required proposal contents

You may update and submit the proposal you prepared for Advanced Research Methodologies. The proposal document must include (file: [`proposal/group_24_proposal_pattern.docx`](proposal/group_24_proposal_pattern.docx), PDF next to it):

- [x] Project title (1.1)
- [x] Background and motivation (1.2)
- [x] Problem statement (1.3)
- [x] Selected dataset and dataset link (2.1)
- [x] Dataset description (2.2)
  - [x] Number of images (96,007 patch pairs in our 20% sample)
  - [x] Number of classes (19)
  - [x] Image type (Sentinel-2 optical, 10 bands; Sentinel-1 radar, VV and VH)
  - [x] Class distribution (2.3, Table 2)
- [x] Research questions (3.1)
- [x] Expected results (3.3)
- [x] Proposed methodology (4)
  - [x] CNN model design (4.5)
  - [x] Transfer learning models, if used (4.5: ResNet-50 with ImageNet weights)
  - [x] Evaluation metrics (4.6)
- [x] Expected figures and tables (5)

### Required code implementation

The code must include (file: [`land_cover.ipynb`](land_cover.ipynb); results of the final run in [`artifacts/v21/`](artifacts/v21/VERSION_NOTE.md)):

- [x] Dataset loading
- [x] Dataset preprocessing
- [x] Image resizing and normalization (normalisation with training-set band statistics; no resizing, because all patches are already 120 × 120)
- [x] Train/validation/test split (official geographic split)
- [x] Data augmentation (flips and 90° rotations)
- [x] CNN model development (ResNet-50 with the first layer adapted to 10, 2 or 12 channels and 19 outputs)
- [x] Model training (3 inputs × 3 seeds, up to 15 epochs)
- [x] Model evaluation
- [x] Confusion matrix (per class and 19 × 19)
- [x] Accuracy/loss curves
- [x] Classification report
- [ ] **Comparison with at least one transfer learning model.** Not done. We use one transfer-learning model (ResNet-50). We dropped the planned from-scratch CNN, so we compare three inputs (optical, radar, fused), not two models.
- [x] Saving important figures (`artifacts/v21/artifacts/figures/`)
- [x] Clear comments and explanations

Students are encouraged to include additional elements such as Grad-CAM visualizations, ROC curves, model comparison tables and error analysis.

- [x] Grad-CAM visualizations (figure 12 and the front end)
- [x] ROC curves (figure 10)
- [ ] Model comparison table (we have an input comparison table, not a model comparison)
- [x] Error analysis (figure 11 and `error_*.csv`)

## Phase 2 submission

SE students must also develop a front end for this project.

- [x] Front end: a Gradio app in [`frontend/`](frontend/README.md) with a predict page and a results dashboard. The model weights are on [Hugging Face](https://huggingface.co/madhab452/land-cover-resnet50).

Submit the following on Teams.

**Submission title:** `Phase 2 - Proposal and Code Implementation - Your Name`

**Submission materials:**

- [x] Complete proposal document (ready; to be uploaded)
- [x] Public GitHub repository link: https://github.com/madhab452/land-cover-recognition
- [x] Kaggle Notebook link, if applicable: https://www.kaggle.com/code/madhab452/land-cover-recognition-without-optical-imagery
- [x] Zenodo DOI link for the GitHub repository: https://doi.org/10.5281/zenodo.25492135
- [x] README file and other professionally developed files (license, folders, etc.) in the GitHub repository
- [x] All code files required to run the project
- [ ] Submit on Teams (not done yet)

The GitHub repository must be properly organized and must include:

- [x] Source code or notebook
- [x] Dataset information or dataset link
- [x] README file
- [x] Output figures, if generated
- [x] Instructions for running the code
