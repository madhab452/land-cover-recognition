"""Build proposal/proposal_pm.docx (Pattern Recognition, Phase 2 proposal).

Reuses proposal_arm.docx as a style template (fonts, headings, footer, page
setup), clears its body and writes the Phase 2 content.

Run:  python proposal/build_proposal_pm.py
Needs: python-docx
"""
from __future__ import annotations

import csv
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = HERE / "proposal_arm.docx"
OUT = HERE / "proposal_pm.docx"
FONT = "Times New Roman"

GITHUB = "https://github.com/madhab452/land-cover-recognition"
KAGGLE_DATASET = "https://www.kaggle.com/datasets/madhab452/ben-v2-20pct-packed"
KAGGLE_NOTEBOOK = "https://www.kaggle.com/code/madhab452/land-cover-recognition-without-optical-imagery"
BEN_SITE = "https://bigearth.net"
BEN_MIRROR = "https://huggingface.co/datasets/hackelle/BigEarthNetV2-LMDB"

doc = Document(TEMPLATE)
body = doc.element.body
for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)


# ---------------------------------------------------------------- helpers
def _font(run, size=None, bold=None, italic=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def center(text, size=12, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _font(p.add_run(text), size, bold)
    return p


def h1(text):
    p = doc.add_paragraph(style="Heading 1")
    _font(p.add_run(text))


def h2(text):
    p = doc.add_paragraph(style="Heading 2")
    _font(p.add_run(text))


def para(text, bold_lead=None, italic=False, size=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    if bold_lead:
        _font(p.add_run(bold_lead), size, True)
    _font(p.add_run(text), size, None, italic or None)
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.first_line_indent = Pt(-12)
        p.paragraph_format.space_after = Pt(2)
        _font(p.add_run("•  " + item))


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _font(p.add_run(text), 10, None, True)


def _borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)


def _shade(cell, fill="E7EBF3"):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:fill"), fill)
    tcPr.append(s)


def table(header, rows, widths=None, size=9.5, right_cols=()):
    t = doc.add_table(rows=1, cols=len(header))
    _borders(t)
    for i, text in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        _font(c.paragraphs[0].add_run(text), size, True)
        _shade(c)
    for r in rows:
        cells = t.add_row().cells
        for i, text in enumerate(r):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            if i in right_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            _font(p.add_run(str(text)), size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Pt(w)
    return t


# ---------------------------------------------------------------- data
counts = []
with open(ROOT / "artifacts" / "v15" / "artifacts" / "class_counts_by_split.csv", newline="") as f:
    for row in csv.DictReader(f):
        counts.append(row)
total_row = counts.pop()  # the TOTAL line
assert total_row["labels"] == "TOTAL"

# ---------------------------------------------------------------- title
doc.add_paragraph()
center("Pattern Recognition · Project Phase 2", 12)
center("Proposal and Code Implementation", 14, True)
p = doc.add_paragraph(style="Title")
_font(p.add_run("Land-Cover Recognition When Optical Imagery Is Unavailable:"))
center("A Custom CNN and Transfer Learning on Radar, Optical and Fused "
       "BigEarthNet v2.0 Images", 15, True)
center("Group 24: Lumbini Bros", 12)
center("Team lead: Madhab Acharya", 12)
center("Members: Madhab Acharya, Paras Ayer", 12)
center("Phase 2 submission: December 2026", 12)
center(f"GitHub: {GITHUB}", 10.5)

# ---------------------------------------------------------------- abstract
h1("Abstract")
para(
    "Clouds block optical satellites. When that happens, land-cover maps must "
    "come from radar images. This project builds convolutional neural networks "
    "(CNNs) that read a satellite image patch and name every land-cover class "
    "in it. We train two kinds of model: a small CNN that we design and train "
    "from scratch, and a ResNet-50 that starts from ImageNet weights (transfer "
    "learning). Each kind is trained on three inputs: optical images "
    "(Sentinel-2), radar images (Sentinel-1) and both together. All six models "
    "use the same 20% sample of BigEarthNet v2.0 (96,007 patches, 19 classes) "
    "and the official geographic split. We report accuracy, F1 score, mean "
    "average precision, confusion matrices, ROC curves and Grad-CAM maps. We "
    "also rank the 19 classes by how much accuracy they lose when one sensor "
    "is removed. The code runs on a Kaggle notebook and is stored in a public "
    "GitHub repository."
)
para(
    "Keywords: remote sensing, Sentinel-1, Sentinel-2, CNN, transfer learning, "
    "multi-label classification, data fusion, Grad-CAM, BigEarthNet.",
    italic=True,
)

# ---------------------------------------------------------------- 1
h1("1. Introduction")
h2("1.1 Project Title")
para("Land-Cover Recognition When Optical Imagery Is Unavailable: A Custom CNN "
     "and Transfer Learning on Radar, Optical and Fused BigEarthNet v2.0 Images.")

h2("1.2 Background and Motivation")
para(
    "Land-cover maps show where forest, farmland, water and towns are. Farmers, "
    "planners, rescue services and governments use them. Most maps are made from "
    "satellite images, because satellites cover whole countries again and again."
)
para(
    "Europe's Copernicus programme provides two free satellites. Sentinel-2 is an "
    "optical satellite. It takes images in 13 bands of sunlight, and some bands "
    "are infrared. These bands help to tell plants, soil and water apart. But "
    "Sentinel-2 needs daylight and cannot see through clouds (Drusch et al., "
    "2012). Sentinel-1 is a radar. It sends its own microwave signal and "
    "records the echo. It works at night and through clouds, but it only "
    "senses the shape, roughness and wetness of the surface, not its colour "
    "(Torres et al., 2012)."
)
para(
    "About two thirds of the Earth's surface is covered by cloud at any time "
    "(King et al., 2013). Map makers therefore often have to rely on radar. "
    "Earlier work shows that radar and optical images together give better "
    "maps than either alone (Clasen et al., 2025; Fuller et al., 2023). Those "
    "studies report one overall score. They do not show which land types "
    "suffer most when a sensor is missing."
)
para(
    "This is Phase 2 of the project that we proposed in Advanced Research "
    "Methodologies. The research question stays the same. In this phase we add "
    "what the Pattern Recognition course asks for: our own CNN design, a "
    "comparison with a transfer-learning model, a full evaluation and "
    "complete, reproducible code."
)

h2("1.3 Problem Statement")
para(
    "Given a 1.2 km × 1.2 km satellite patch, decide which of 19 land-cover "
    "classes it contains. A patch can contain several classes, so this is a "
    "multi-label problem. The input can be an optical image, a radar image or "
    "both. We do not know (a) how much accuracy a CNN loses when the optical "
    "image is missing, (b) which classes lose the most, and (c) whether a "
    "model that starts from ImageNet weights is better than a small CNN that "
    "learns only from satellite data. This project answers these three "
    "questions with one controlled experiment."
)

h2("1.4 Scope")
para(
    "Each patch gets image-level labels. We do not predict a label for every "
    "pixel. We use one date per place, only Sentinel-1 and Sentinel-2, and only "
    "the European areas in BigEarthNet v2.0. Inside one architecture, the three "
    "models differ only in their input."
)

# ---------------------------------------------------------------- 2
h1("2. Dataset")
h2("2.1 Selected Dataset and Links")
para("BigEarthNet v2.0, also called reBEN (Clasen et al., 2025). Links:")
bullets([
    f"Official site: {BEN_SITE}",
    f"Public mirror used to build our sample: {BEN_MIRROR}",
    f"Our 20% sample, repacked for Kaggle: {KAGGLE_DATASET}",
    f"Code (GitHub): {GITHUB}",
    f"Kaggle notebook: {KAGGLE_NOTEBOOK}",
    "Zenodo DOI for the GitHub repository: to be added when the release is archived.",
])
para("BigEarthNet v2.0 is released under the CDLA-Permissive-1.0 licence. It has "
     "no personal data.")

h2("2.2 Dataset Description")
table(
    ["Item", "Value"],
    [
        ["Full dataset (v2.0)", "549,488 Sentinel-1 / Sentinel-2 patch pairs from 10 European countries, "
                                "acquired June 2017 to May 2018"],
        ["After removing snow, cloud and cloud shadow", "480,038 pairs (237,871 train / 122,342 validation / "
                                                        "119,825 test)"],
        ["Number of images used", "96,007 patch pairs (a 20% sample taken inside each split and rarest-class "
                                  "group, seed 42)"],
        ["Split used", "47,573 train / 24,469 validation / 23,965 test (official geographic split)"],
        ["Number of classes", "19 land-cover classes (CORINE-based nomenclature). A patch has 1 to 11 labels, "
                              "3 on average"],
        ["Task type", "Multi-label image classification"],
        ["Image type: optical", "Sentinel-2, 10 bands (B02, B03, B04, B08, B05, B06, B07, B8A, B11, B12), "
                                "120 × 120 pixels, 10 m grid, stored as uint16"],
        ["Image type: radar", "Sentinel-1, 2 channels (VV, VH) in decibels, 120 × 120 pixels, stored as float16"],
        ["Patch size on the ground", "1.2 km × 1.2 km"],
    ],
    widths=[150, 320],
)
caption("Table 1. Dataset summary.")

h2("2.3 Class Distribution")
para(
    "The classes are very uneven. Arable land is common. Coastal wetlands and "
    "Beaches, dunes and sands are rare. The numbers below count how many patches "
    "carry each label in our 20% sample. One patch can count for several classes."
)
rows = [[c["labels"], f'{int(c["train"]):,}', f'{int(c["validation"]):,}', f'{int(c["test"]):,}'] for c in counts]
rows.append(["Total label occurrences", f'{int(total_row["train"]):,}', f'{int(total_row["validation"]):,}',
             f'{int(total_row["test"]):,}'])
table(["Class", "Train", "Validation", "Test"], rows, widths=[290, 60, 60, 60], right_cols=(1, 2, 3))
caption("Table 2. Patches per class and split in the 20% sample "
        "(source: artifacts/v15/artifacts/class_counts_by_split.csv).")
para(
    "Because of this imbalance, we report macro-F1 and per-class scores next to "
    "micro-F1. Rare classes, for example Coastal wetlands (23 test patches) and "
    "Beaches, dunes and sands (30 test patches), get wide confidence intervals "
    "and we say so in the results."
)

# ---------------------------------------------------------------- 3
h1("3. Research Questions and Expected Results")
h2("3.1 Research Questions")
para("RQ1. How accurate are radar-only, optical-only and fused CNNs on the same "
     "geographic split of BigEarthNet v2.0?")
para("RQ2. Which land-cover classes lose the most accuracy without optical images, "
     "and which lose the most without radar images?")
para("RQ3. Does a ResNet-50 that starts from ImageNet weights (transfer learning) "
     "beat a small CNN trained from scratch, and does the answer change with the "
     "input type?")
h2("3.2 Hypotheses")
para("H1. Optical-only is more accurate than radar-only.")
para("H2. Fused is more accurate than both single-sensor models.")
para("H3. Crop, pasture and shrub classes lose the most without optical images. "
     "Water and built-up classes lose the least.")
para("H4. Transfer learning beats the from-scratch CNN for every input type.")

h2("3.3 Expected Results")
para(
    "A short pilot run is already finished. It used ResNet-50 with ImageNet "
    "weights, one seed and only 3 epochs on a Kaggle GPU. On the full test split "
    "(23,965 patches) it gave these scores:"
)
table(
    ["Input", "Micro-F1", "Macro-F1", "mAP"],
    [
        ["Optical (S2)", "0.7228", "0.5737", "0.6455"],
        ["Radar (S1)", "0.6589", "0.4996", "0.5694"],
        ["Fused (S1 + S2)", "0.7243", "0.5699", "0.6439"],
    ],
    widths=[160, 90, 90, 90],
    right_cols=(1, 2, 3),
)
caption("Table 3. Pilot scores (ResNet-50, 1 seed, 3 epochs, Kaggle version 15). "
        "Not final results. Source: artifacts/v15/artifacts/RESULTS.md.")
para("In the pilot, optical beats radar (H1). Fused is only slightly above optical "
     "on micro-F1 and not above it on macro-F1 or mAP, so H2 is not yet clear. We expect the "
     "following from the full runs (30 epochs, 3 seeds, GPU):")
bullets([
    "Scores rise for all models, because the pilot did not reach convergence.",
    "Fused is best on micro-F1, mAP and macro-F1 once training has converged. Radar-only is the weakest input.",
    "The radar-only loss is largest for crop, pasture, shrub and wetland classes, "
    "and smallest for Marine waters and Inland waters.",
    "ResNet-50 with ImageNet weights scores higher than the from-scratch CNN. "
    "The from-scratch CNN is smaller and faster to train.",
    "Rare classes stay hard. Macro-F1 stays well below micro-F1.",
])
para("These are expectations, not results. The hypotheses are tested with paired "
     "bootstrap confidence intervals, and we report them even if they fail.")

# ---------------------------------------------------------------- 4
h1("4. Proposed Methodology")
h2("4.1 Research Design")
para(
    "This is a controlled, quantitative experiment with six models: two "
    "architectures (custom CNN and ResNet-50) times three inputs (optical, "
    "radar, fused). Within one architecture, only the input channels change. "
    "Data split, preprocessing, augmentation, loss, optimiser and schedule are "
    "the same. Each model is trained with three random seeds (42, 1337, 2026)."
)
h2("4.2 Data Preprocessing")
bullets([
    "Loading: each patch is read from a compressed NumPy file (optical: 10 × 120 × 120, radar: 2 × 120 × 120).",
    "Optical: reflectance = digital number / 10,000, clipped to [0, 1]. The 20 m bands are already resampled to the 120 × 120 grid.",
    "Radar: backscatter in dB, clipped to [-50, 10].",
    "Resizing: all patches already have the same 120 × 120 size, so no resizing is needed for the custom CNN. "
    "For ResNet-50 we keep 120 × 120, because it uses global pooling. We do not resize to 224 × 224, "
    "because that would only add computation.",
    "Normalisation: each band is standardised with its mean and standard deviation, computed on training patches only.",
    "Labels: a 19-element 0/1 vector for each patch.",
])
h2("4.3 Train, Validation and Test Split")
para(
    "We use the official BigEarthNet v2.0 geographic split: 47,573 train, 24,469 "
    "validation and 23,965 test patches. The split follows geography, so the test "
    "areas are not near the training areas. The validation set is used for early "
    "stopping, learning-rate control and threshold choice. The test set is used "
    "once, for the final scores."
)
h2("4.4 Data Augmentation")
para(
    "Random horizontal and vertical flips and random 90° rotations, applied to "
    "the training set only and in the same way to all bands of a patch. We do "
    "not use colour jitter, because the bands are measurements, not colours. "
    "We also do not use random crops, because they can remove part of the land cover."
)
h2("4.5 CNN Model Design")
para(
    "Custom CNN (from scratch). A compact network with four convolution blocks. "
    "Each block has two 3 × 3 convolutions, batch normalisation, ReLU and 2 × 2 "
    "max pooling. The channel widths are 32, 64, 128 and 256. Global average "
    "pooling follows, then dropout (0.3) and a linear layer with 19 outputs. "
    "Only the number of input channels changes between the three inputs "
    "(10, 2 or 12). The exact layer sizes are final when the code is written, "
    "and the notebook prints the model summary and parameter count."
)
h2("4.6 Transfer-Learning Model")
para(
    "ResNet-50 (He et al., 2016) with ImageNet weights (Deng et al., 2009). "
    "The first convolution is replaced to accept 10, 2 or 12 channels. When there "
    "are three or more channels, the first three copy the pretrained RGB filters and the others "
    "start from the mean of those filters. With two channels, both start from that mean. The "
    "last layer is replaced with 19 outputs. All layers are fine-tuned. We chose "
    "ResNet-50 because the BigEarthNet v2.0 authors also use it, so our scores "
    "can be checked against theirs. This model is already implemented in our "
    "notebook (artifacts/land_cover.ipynb)."
)
h2("4.7 Training Setup")
table(
    ["Setting", "Value"],
    [
        ["Loss", "Binary cross-entropy with logits on 19 sigmoid outputs (class weights tested as an extra)"],
        ["Optimiser", "AdamW (Loshchilov & Hutter, 2019), learning rate 1e-3, weight decay 1e-4 "
                      "(ResNet-50 fine-tuning also tested at 3e-4)"],
        ["Schedule", "Halve the learning rate after 3 epochs without gain in validation micro-F1"],
        ["Epochs", "At most 30, with early stopping after 7 epochs without gain"],
        ["Batch size", "128 on GPU"],
        ["Seeds", "42, 1337, 2026"],
        ["Hardware", "Kaggle notebook with one NVIDIA T4 GPU, mixed precision"],
        ["Framework", "PyTorch"],
    ],
    widths=[110, 360],
)
caption("Table 4. Training settings. All six models use the same recipe.")
h2("4.8 Evaluation Metrics")
bullets([
    "Overall: micro-F1, macro-F1, mean average precision (mAP), subset accuracy (all 19 labels right) and Hamming accuracy (share of correct label decisions).",
    "Per class: precision, recall, F1 and average precision for each of the 19 classes (scikit-learn classification report).",
    "Confusion matrix: for a multi-label task we give a 2 × 2 matrix for each class (true/false positive/negative). "
    "We also give a 19 × 19 co-occurrence error matrix that shows which classes are predicted when another class is true.",
    "ROC curves and AUC for each class.",
    "Sensor loss per class: ΔF1 = F1(fused) − F1(single sensor). The class ranking answers RQ2.",
    "Uncertainty: mean and standard deviation over three seeds, and paired bootstrap 95% confidence intervals over the test patches.",
])
h2("4.9 Explainability and Error Analysis")
para(
    "Grad-CAM (Selvaraju et al., 2017) shows which parts of a patch drive a "
    "prediction. We make Grad-CAM maps for correct and wrong cases of the best "
    "optical, radar and fused models. Error analysis lists the classes with the "
    "most false positives and false negatives, and checks them against class "
    "frequency."
)
h2("4.10 Front End (SE Students)")
para(
    "We will build a small web app (Streamlit or Gradio). The user picks a test "
    "patch or uploads one, and chooses the input type: optical, radar or fused. "
    "The app shows the image, the predicted classes with their scores and a "
    "Grad-CAM overlay. It uses the saved best model and runs on a CPU."
)

# ---------------------------------------------------------------- 5
h1("5. Expected Figures and Tables")
table(
    ["#", "Item", "Purpose"],
    [
        ["F1", "Class distribution by split (bar chart)", "Show the imbalance"],
        ["F2", "Example patches: optical, radar and labels", "Show the data"],
        ["F3", "Accuracy / loss curves for each model", "Show training and over-fitting"],
        ["F4", "Overall metrics by model and input (with intervals)", "Answer RQ1 and RQ3"],
        ["F5", "Per-class F1 for each model (bars and heat map)", "Answer RQ2"],
        ["F6", "Class ranking by sensor loss (ΔF1)", "Answer RQ2 and test H3"],
        ["F7", "Confusion matrices (per class and co-occurrence)", "Show error types"],
        ["F8", "ROC curves", "Compare models without a fixed threshold"],
        ["F9", "Grad-CAM maps", "Show what the model looks at"],
        ["T1", "Model comparison table (custom CNN vs ResNet-50, 3 inputs, mean ± std)", "Answer RQ3"],
        ["T2", "Classification report (precision, recall, F1, support)", "Detailed per-class result"],
        ["T3", "Hypothesis table H1 to H4 with verdicts", "Summary of findings"],
        ["T4", "Parameters, training time and inference time per model", "Cost of each model"],
    ],
    widths=[30, 280, 160],
)
caption("Table 5. Planned figures (F) and tables (T). All figures are saved to artifacts/figures/.")

# ---------------------------------------------------------------- 6
h1("6. Code and Repository Plan")
para("The code follows this proposal and runs top to bottom in one notebook "
     "(artifacts/land_cover.ipynb). The notebook covers:")
bullets([
    "dataset loading, preprocessing, normalisation and the train / validation / test split;",
    "augmentation, model definitions (custom CNN and ResNet-50) and training;",
    "evaluation: accuracy/loss curves, confusion matrices, classification report, ROC curves, model comparison table;",
    "Grad-CAM maps and error analysis;",
    "saving all figures and tables to artifacts/.",
])
para("The GitHub repository will contain: the notebook, the Kaggle link, dataset "
     "information, a README with run instructions, a LICENSE, requirements, "
     "output figures, this proposal and the front-end code. A Zenodo DOI will be "
     "created for a tagged release.")

# ---------------------------------------------------------------- 7
h1("7. Risks and Limitations")
bullets([
    "We use 20% of the data. Rare classes have few test patches, so their scores are uncertain.",
    "Results are for Europe, 2017 to 2018, one date per place. Labels come from the CORINE map and can contain errors.",
    "GPU time on Kaggle is limited. If six models with three seeds do not fit, we reduce seeds first and say so.",
    "The pilot scores are from 3 epochs and are not final.",
])

# ---------------------------------------------------------------- 8
h1("8. Conclusion")
para(
    "When clouds block optical satellites, land-cover maps must come from radar. "
    "This project trains a custom CNN and a transfer-learning ResNet-50 on "
    "optical, radar and fused BigEarthNet v2.0 images under the same conditions. "
    "It measures how much accuracy each land-cover class loses without optical "
    "images and shows which classes a radar-only map can be trusted for."
)

# ---------------------------------------------------------------- refs
h1("References")
refs = [
    "Clasen, K. N., Hackel, L., Burgert, T., Sumbul, G., Demir, B., & Markl, V. (2025). reBEN: Refined BigEarthNet Dataset for Remote Sensing Image Analysis. IGARSS 2025, 1264–1268. https://doi.org/10.1109/igarss55030.2025.11242834",
    "Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K., & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. CVPR 2009, 248–255. https://doi.org/10.1109/CVPR.2009.5206848",
    "Drusch, M., et al. (2012). Sentinel-2: ESA's Optical High-Resolution Mission for GMES Operational Services. Remote Sensing of Environment, 120, 25–36. https://doi.org/10.1016/j.rse.2011.11.026",
    "Fuller, A., Millard, K., & Green, J. (2023). CROMA: Remote Sensing Representations with Contrastive Radar-Optical Masked Autoencoders. NeurIPS 36, 5506–5538. https://doi.org/10.52202/075280-0241",
    "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. CVPR 2016, 770–778. https://doi.org/10.1109/CVPR.2016.90",
    "King, M. D., Platnick, S., Menzel, W. P., Ackerman, S. A., & Hubanks, P. A. (2013). Spatial and Temporal Distribution of Clouds Observed by MODIS Onboard the Terra and Aqua Satellites. IEEE TGRS, 51(7), 3826–3852. https://doi.org/10.1109/tgrs.2012.2227333",
    "Loshchilov, I., & Hutter, F. (2019). Decoupled weight decay regularization. ICLR 2019. arXiv:1711.05101.",
    "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. ICCV 2017, 618–626. https://doi.org/10.1109/ICCV.2017.74",
    "Sumbul, G., Charfuelan, M., Demir, B., & Markl, V. (2019). BigEarthNet: A Large-Scale Benchmark Archive for Remote Sensing Image Understanding. IGARSS 2019, 5901–5904. https://doi.org/10.1109/igarss.2019.8900532",
    "Sumbul, G., et al. (2021). BigEarthNet-MM: A Large-Scale, Multimodal, Multilabel Benchmark Archive for Remote Sensing Image Classification and Retrieval. IEEE Geoscience and Remote Sensing Magazine, 9(3), 174–180. https://doi.org/10.1109/mgrs.2021.3089174",
    "Torres, R., et al. (2012). GMES Sentinel-1 mission. Remote Sensing of Environment, 120, 9–24. https://doi.org/10.1016/j.rse.2011.05.028",
]
for r in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.first_line_indent = Pt(-18)
    _font(p.add_run(r), 10.5)

doc.save(OUT)
print("wrote", OUT)
