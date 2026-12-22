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

> **Status for Group 24 (22 December 2026).** ✅ = done, 🟡 = partly done, ❌ = not done. Each item says where it is. Partly done and not done items give the reason.

### Required proposal contents

You may update and submit the proposal you prepared for Advanced Research Methodologies. The proposal document must include (file: [`proposal/group_24_proposal_madhab_and_paras.docx`](proposal/group_24_proposal_madhab_and_paras.docx), PDF next to it):

- ✅ Project title (1.1)
- ✅ Background and motivation (1.2)
- ✅ Problem statement (1.3)
- ✅ Selected dataset and dataset link (2.1)
- ✅ Dataset description (2.2)
  - ✅ Number of images (96,007 patch pairs in our 20% sample)
  - ✅ Number of classes (19)
  - ✅ Image type (Sentinel-2 optical, 10 bands; Sentinel-1 radar, VV and VH)
  - ✅ Class distribution (2.3, Table 2)
- ✅ Research questions (3.1)
- ✅ Expected results (3.3)
- ✅ Proposed methodology (4)
  - ✅ CNN model design (4.5)
  - ✅ Transfer learning models, if used (4.5: ResNet-50 with ImageNet weights)
  - ✅ Evaluation metrics (4.6)
- ✅ Expected figures and tables (5)

### Required code implementation

The code must include (file: [`land_cover.ipynb`](land_cover.ipynb); results of the final run in [`artifacts/v21/`](artifacts/v21/VERSION_NOTE.md)):

- ✅ Dataset loading
- ✅ Dataset preprocessing
- 🟡 Image resizing and normalization. Normalisation is done with training-set band statistics. Resizing is not done. Reason: all patches are already 120 × 120, and ResNet-50 uses global pooling, so resizing to 224 × 224 would only add computation.
- ✅ Train/validation/test split (official geographic split)
- ✅ Data augmentation (flips and 90° rotations)
- 🟡 CNN model development. We adapt a standard ResNet-50 (first layer takes 10, 2 or 12 channels, last layer has 19 outputs). Reason: we did not design our own CNN architecture; we dropped the planned from-scratch CNN to focus on the sensor question.
- ✅ Model training (3 inputs × 3 seeds, up to 15 epochs)
- ✅ Model evaluation
- ✅ Confusion matrix (per class and 19 × 19)
- ✅ Accuracy/loss curves
- ✅ Classification report
- 🟡 Comparison with at least one transfer learning model. Partly done. We use one transfer-learning model (ResNet-50 with ImageNet weights) and compare it across three inputs (optical, radar, fused). Reason: there is no second model, because we dropped the from-scratch CNN, so there is no comparison between models.
- ✅ Saving important figures (`artifacts/v21/artifacts/figures/`)
- ✅ Clear comments and explanations

Students are encouraged to include additional elements such as Grad-CAM visualizations, ROC curves, model comparison tables and error analysis.

- ✅ Grad-CAM visualizations (figure 12 and the front end)
- ✅ ROC curves (figure 10)
- 🟡 Model comparison table. Partly done: we have a table that compares the three inputs (`artifacts/v21/artifacts/RESULTS.md`). Reason: there is only one model, so no table compares models.
- ✅ Error analysis (figure 11 and `error_*.csv`)

## Phase 2 submission

SE students must also develop a front end for this project.

- ✅ Front end: a Gradio app in [`frontend/`](frontend/README.md) with a predict page and a results dashboard. The model weights are on [Hugging Face](https://huggingface.co/madhab452/land-cover-resnet50).

Submit the following on Teams.

**Submission title:** `Phase 2 - Proposal and Code Implementation - Your Name`

**Submission materials:**

- ✅ Complete proposal document: [`proposal/group_24_proposal_madhab_and_paras.docx`](proposal/group_24_proposal_madhab_and_paras.docx) and `.pdf` (ready; to be uploaded to Teams)
- ✅ Public GitHub repository link: https://github.com/madhab452/land-cover-recognition
- ✅ Kaggle Notebook link, if applicable: https://www.kaggle.com/code/madhab452/land-cover-recognition-without-optical-imagery
- ✅ Zenodo DOI link for the GitHub repository: https://doi.org/10.5281/zenodo.25492135
- ✅ README file and other professionally developed files (license, folders, etc.) in the GitHub repository
- ✅ All code files required to run the project
- ❌ Submit on Teams. Not done yet. Reason: the deadline is 22 December 2026, 22:59, and we submit last, after the final checks.

The GitHub repository must be properly organized and must include:

- ✅ Source code or notebook
- ✅ Dataset information or dataset link
- ✅ README file
- ✅ Output figures, if generated
- ✅ Instructions for running the code
