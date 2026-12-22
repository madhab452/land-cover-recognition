"""Build proposal/proposal_pattern_22.docx (Pattern Recognition, Phase 2 proposal).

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
OUT = HERE / "proposal_pattern_22.docx"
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


def _align(p, text):
    """Justify, except when a line holds a very long word (a URL): justifying stretches the spaces."""
    long_word = any(len(w) >= 40 for w in text.split())
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if long_word else WD_ALIGN_PARAGRAPH.JUSTIFY


def para(text, bold_lead=None, italic=False, size=None):
    p = doc.add_paragraph()
    _align(p, text)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(6)
    if bold_lead:
        _font(p.add_run(bold_lead), size, True)
    _font(p.add_run(text), size, None, italic or None)
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph()
        _align(p, item)
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.left_indent = Pt(36)
        p.paragraph_format.first_line_indent = Pt(-18)
        p.paragraph_format.space_after = Pt(4)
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
        e.set(qn("w:color"), "000000")
        b.append(e)
    tblPr.append(b)


def _shade(cell, fill="D9E2F3"):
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
        _font(c.paragraphs[0].add_run(text), size)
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
def cover_line(text, size=12, bold=False, after=10, before=None):
    p = center(text, size, bold)
    p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    return p


cover_line("Pattern Recognition (Project Phase 2)", 12, before=100)
cover_line("Proposal", 14, True, after=30)
p = doc.add_paragraph(style="Title")
_font(p.add_run("Land-Cover Recognition When Optical Imagery Is Unavailable"))
p.paragraph_format.space_after = Pt(30)
cover_line("Group 24: Lumbini Bros", before=40)
cover_line("Team lead: Madhab Acharya")
cover_line("Members: Madhab Acharya, Paras Ayer")
cover_line("Submission date: 22 December 2026")
doc.add_page_break()

# ---------------------------------------------------------------- abstract
h1("Abstract")
para(
    "Clouds block optical satellites. When that happens, land-cover maps must "
    "come from radar images. This project builds convolutional neural networks "
    "(CNNs) that read a satellite image patch and name every land-cover class "
    "in it. We train a ResNet-50 that starts from ImageNet weights (transfer "
    "learning) on three inputs: optical images "
    "(Sentinel-2), radar images (Sentinel-1) and both together. All three models "
    "use the same 20% sample of BigEarthNet v2.0 (96,007 patches, 19 classes) "
    "and the official geographic split. We report accuracy, F1 score, mean "
    "average precision, confusion matrices, ROC curves and Grad-CAM maps. We "
    "also rank the 19 classes by how much accuracy they lose when one sensor "
    "is removed."
)
para(
    "The keywords are: remote sensing, Sentinel-1, Sentinel-2, CNN, transfer learning, "
    "multi-label classification, data fusion, Grad-CAM, BigEarthNet."
)

# ---------------------------------------------------------------- 1
h1("1. Introduction")
h2("1.1 Project Title")
para("Land-Cover Recognition When Optical Imagery Is Unavailable: Transfer "
     "Learning with ResNet-50 on Radar, Optical and Fused BigEarthNet v2.0 Images.")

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
    "maps than either alone (Clasen et al., 2025; Fuller et al., 2023). "
    "Models that use two image sources lose accuracy when one source is "
    "missing at test time (Hong et al., 2021). Those "
    "studies report one overall score. They do not show which land types "
    "suffer most when a sensor is missing."
)

h2("1.3 Problem Statement")
para(
    "Given a 1.2 km × 1.2 km satellite patch, decide which of 19 land-cover "
    "classes it contains. A patch can contain several classes, so this is a "
    "multi-label problem. The input can be an optical image, a radar image or "
    "both. We do not know (a) how much accuracy a CNN loses when the optical "
    "image is missing, and (b) which classes lose the most. This project "
    "will answer these two questions with one controlled experiment."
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
para("BigEarthNet v2.0, also called reBEN (Clasen et al., 2025), is the newest version of "
     "BigEarthNet (Sumbul et al., 2019) and BigEarthNet-MM (Sumbul et al., 2021). Links:")
bullets([
    f"Official site: {BEN_SITE}",
    f"Public mirror used to build our sample: {BEN_MIRROR}",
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
        "(computed from the official split files).")
para(
    "Because of this imbalance, we report macro-F1 and per-class scores next to "
    "micro-F1. Rare classes, for example Coastal wetlands (23 test patches) and "
    "Beaches, dunes and sands (30 test patches), get wide confidence intervals "
    "and we say so in the results."
)

# ---------------------------------------------------------------- 3
h1("3. Literature Review")
h2("3.1 Overview")
para("The studies under consideration can be classified into two categories: datasets "
     "with which this project is enabled and studies with models which incorporate "
     "either both the images or remove one of them. Table 3 summarises them.")
para("A large labelled data set of Sentinel-2 images significantly enhances deep-learning "
     "models, as demonstrated by BigEarthNet (Sumbul et al., 2019). A later version "
     "provided a corresponding Sentinel-1 image for each location and reduced the labels "
     "to 19 classes, permitting a reasonable comparison of radar with optical images "
     "(Sumbul et al., 2021). Now, BigEarthNet v2.0 corrected the labels, added a "
     "geographic split and tried out 8 models with only radar and only optical, and both. "
     "Optical beat radar every time, and both together were slightly better (Clasen et "
     "al., 2025). It gives us our data set, split and baseline, but only gives us overall "
     "scores. A new model (CROMA) combining Sentinel-1 and Sentinel-2 data has shown better "
     "results than the best optical-only model in a number of benchmarks, but it also reports "
     "average scores (Fuller et al., 2023). Finally, models trained with two image sources are "
     "hurt when one source is missing at test time, but they do best when trained on both "
     "image sources (Hong et al., 2021). This is proof that a missing sensor is indeed an issue.")
h2("3.2 Literature Review Table")
table(
    ["#", "Author (Year)", "What they did", "Main finding", "Why we cite it"],
    [
        ["1", "Sumbul et al. (2019)", "Created BigEarthNet: 590,326 Sentinel-2 patches from 10 European countries, labelled from the CORINE map; trained CNN baselines", "A large labelled archive greatly improves deep models", "Origin of our dataset and of its labelling method; optical only, no radar"],
        ["2", "Sumbul et al. (2021)", "BigEarthNet-MM: added a matching Sentinel-1 radar patch for every location and reduced the labels to 19 classes", "Paired radar and optical images of the same place, with classes a model can learn", "These paired images and 19 classes are what we use; they make a fair radar-vs-optical comparison possible"],
        ["3", "Clasen et al. (2025)", "BigEarthNet v2.0 (reBEN): newer image processing, corrected labels and a geographic split; tested 8 models on radar, optical and both", "Optical beats radar; both together is best, but only slightly", "Our dataset, split and baseline; reports only overall scores, not which classes lose most (our gap)"],
        ["4", "Fuller et al. (2023)", "CROMA: a model that learns from Sentinel-1 radar and Sentinel-2 optical images of the same place together; tested on several classification and segmentation benchmarks", "Learning from radar and optical together beat the best optical-only model (e.g. +1.8% on average when fine-tuned)", "Recent evidence that radar adds useful information to optical; reports only average scores, not per-class losses"],
        ["5", "Hong et al. (2021)", "Studied deep models that combine two image sources, on several datasets", "Training with both sources together helps a model cope when one source is missing", "Shows that a missing sensor matters for two-source models; we measure the loss per class"],
    ],
    widths=[18, 66, 140, 118, 128],
    size=8.5,
)
caption("Table 3. Summary of reviewed literature.")
h2("3.3 Research Gap")
para("The studies agree that the two sensors complement each other and give better accuracy "
     "when used together. They differ in the data, the models and the data splits they use. "
     "None of them ranks the individual classes by how much accuracy is lost when a sensor is "
     "missing. This project closes that gap on BigEarthNet v2.0, with the same model design for "
     "each sensor setup and a geographically independent test set.")

h1("4. Research Questions and Expected Results")
h2("4.1 Research Questions")
para("RQ1. How accurate are radar-only, optical-only and fused CNNs on the same "
     "geographic split of BigEarthNet v2.0?")
para("RQ2. Which land-cover classes lose the most accuracy without optical images, "
     "and which lose the most without radar images?")
h2("4.2 Objectives")
para("O1. Make a 20% sample of BigEarthNet v2.0 (about 96,000 radar-optical pairs) that keeps the "
     "official train, validation and test groups, and save the list of patches used.")
para("O2. Train three CNNs (optical-only, radar-only and combined) with the same design and "
     "training settings, three times each with different random starting points.")
para("O3. Calculate the overall accuracy and the per-class accuracy (F1 score, average precision) "
     "and rank the classes according to the loss they suffer without each sensor.")
para("O4. Report at the end with the code and the results.")
h2("4.3 Hypotheses")
para("H1. The optical-only model will be more accurate than the radar-only model in general.")
para("H2. The combination model will perform better than the two single-sensor models.")
para("H3. Crop, pasture and shrub classes will be affected the most without optical images, "
     "as they differ mainly by colour. Water and built-up classes will be affected the least.")

h2("4.4 Expected Results")
para(
    "We expect the following. They are expectations, not results. We will test them "
    "on the full test split with paired bootstrap 95% confidence intervals and will "
    "report them even when they fail."
)
bullets([
    "H1: Optical-only scores clearly above radar-only, because optical bands carry colour and vegetation information that radar lacks.",
    "H2: Fused scores above radar-only. Against optical-only we expect a small gain at most, because the optical bands already hold most of the information.",
    "H3: Crop, pasture and shrub classes lose the most without optical images. Water and built-up classes lose the least, because radar sees their shape and roughness well.",
    "Radar-only stays the weakest input, but it keeps most of the accuracy of the optical model.",
    "Rare classes stay hard. Macro-F1 stays well below micro-F1, and rare classes have wide confidence intervals.",
    "Training can overfit when it runs for many epochs, so we watch the gap between training and validation scores and use early stopping.",
])

# ---------------------------------------------------------------- 4
h1("5. Proposed Methodology")
h2("5.1 Research Design")
para(
    "This is a controlled, quantitative experiment with three models: "
    "one ResNet-50 for each input (optical, radar, fused). Only the input channels change. "
    "Data split, preprocessing, augmentation, loss, optimiser and schedule are "
    "the same. Each model will be trained with three random seeds (42, 1337, 2026)."
)
h2("5.2 Data Preprocessing")
bullets([
    "Loading: each patch is read from a compressed NumPy file (optical: 10 × 120 × 120, radar: 2 × 120 × 120).",
    "Optical: reflectance = digital number / 10,000, clipped to [0, 1]. The 20 m bands are already resampled to the 120 × 120 grid.",
    "Radar: backscatter in dB, clipped to [-50, 10].",
    "Resizing: all patches already have the same 120 × 120 size, so no resizing is needed. "
    "For ResNet-50 we keep 120 × 120, because it uses global pooling. We do not resize to 224 × 224, "
    "because that would only add computation.",
    "Normalisation: each band is standardised with its mean and standard deviation, computed on training patches only.",
    "Labels: a 19-element 0/1 vector for each patch.",
])
h2("5.3 Train, Validation and Test Split")
para(
    "We use the official BigEarthNet v2.0 geographic split: 47,573 train, 24,469 "
    "validation and 23,965 test patches. The split follows geography, so the test "
    "areas are not near the training areas. The validation set is used for early "
    "stopping, learning-rate control and threshold choice. The test set is used "
    "once, for the final scores."
)
h2("5.4 Data Augmentation")
para(
    "Random horizontal and vertical flips and random 90° rotations, applied to "
    "the training set only and in the same way to all bands of a patch. We do "
    "not use colour jitter, because the bands are measurements, not colours. "
    "We also do not use random crops, because they can remove part of the land cover."
)
h2("5.5 CNN Model Design and Transfer Learning")
para(
    "ResNet-50 with ImageNet weights. "
    "The first convolution is replaced to accept 10, 2 or 12 channels. When there "
    "are three or more channels, the first three copy the pretrained RGB filters and the others "
    "start from the mean of those filters. With two channels, both start from that mean. The "
    "last layer is replaced with 19 outputs. All layers are fine-tuned. We chose "
    "ResNet-50 because the BigEarthNet v2.0 authors also use it, so our scores "
    "can be checked against theirs. We will implement it in one "
    "notebook (land_cover.ipynb)."
)
h2("5.6 Training Setup")
table(
    ["Setting", "Value"],
    [
        ["Loss", "Binary cross-entropy with logits on 19 sigmoid outputs (class weights tested as an extra)"],
        ["Optimiser", "AdamW, learning rate 1e-3, weight decay 1e-4 "
                      "(ResNet-50 fine-tuning also tested at 3e-4)"],
        ["Schedule", "Halve the learning rate after 3 epochs without gain in validation micro-F1"],
        ["Epochs", "At most 15, with early stopping after 7 epochs without gain"],
        ["Batch size", "128 on GPU"],
        ["Seeds", "42, 1337, 2026"],
        ["Hardware", "Kaggle notebook with one NVIDIA T4 GPU, mixed precision"],
        ["Framework", "PyTorch"],
    ],
    widths=[110, 360],
)
caption("Table 4. Training settings. All three models use the same recipe.")
h2("5.7 Evaluation Metrics")
bullets([
    "Overall: micro-F1, macro-F1, mean average precision (mAP), subset accuracy (all 19 labels right) and Hamming accuracy (share of correct label decisions).",
    "Per class: precision, recall, F1 and average precision for each of the 19 classes (scikit-learn classification report).",
    "Confusion matrix: for a multi-label task we give a 2 × 2 matrix for each class (true/false positive/negative). "
    "We also give a 19 × 19 co-occurrence error matrix that shows which classes are predicted when another class is true.",
    "ROC curves and AUC for each class.",
    "Sensor loss per class: ΔF1 = F1(fused) − F1(single sensor). The class ranking answers RQ2.",
    "Uncertainty: mean and standard deviation over three seeds, and paired bootstrap 95% confidence intervals over the test patches.",
])
h2("5.8 Explainability and Error Analysis")
para(
    "Grad-CAM shows which parts of a patch drive a "
    "prediction. We will make Grad-CAM maps for correct and wrong cases of the best "
    "optical, radar and fused models. Error analysis will list the classes with the "
    "most false positives and false negatives, and checks them against class "
    "frequency."
)
# ---------------------------------------------------------------- 5
h1("6. Expected Figures and Tables")
table(
    ["#", "Item", "Purpose"],
    [
        ["F1", "Class distribution by split (bar chart)", "Show the imbalance"],
        ["F2", "Example patches: optical, radar and labels", "Show the data"],
        ["F3", "Accuracy / loss curves for each model", "Show training and over-fitting"],
        ["F4", "Overall metrics by model and input (with intervals)", "Answer RQ1"],
        ["F5", "Per-class F1 for each model (bars and heat map)", "Answer RQ2"],
        ["F6", "Class ranking by sensor loss (ΔF1)", "Answer RQ2 and test H3"],
        ["F7", "Confusion matrices (per class and co-occurrence)", "Show error types"],
        ["F8", "ROC curves", "Compare models without a fixed threshold"],
        ["F9", "Grad-CAM maps", "Show what the model looks at"],
        ["T1", "Overall scores by input (ResNet-50, mean ± std over seeds)", "Answer RQ1"],
        ["T2", "Classification report (precision, recall, F1, support)", "Detailed per-class result"],
        ["T3", "Hypothesis table H1 to H3 with verdicts", "Summary of findings"],
        ["T4", "Parameters, training time and inference time per model", "Cost of each model"],
    ],
    widths=[30, 280, 160],
)
caption("Table 5. Planned figures (F) and tables (T). All figures are saved to artifacts/figures/.")

# ---------------------------------------------------------------- 6
h1("7. Code and Repository Plan")
para("The code will follow this proposal and run top to bottom in one notebook "
     "(land_cover.ipynb). The notebook will cover:")
bullets([
    "dataset loading, preprocessing, normalisation and the train / validation / test split;",
    "augmentation, model definition (ResNet-50) and training;",
    "evaluation: accuracy/loss curves, confusion matrices, classification report, ROC curves;",
    "Grad-CAM maps and error analysis;",
    "saving all figures and tables to artifacts/.",
])
para("The code will be published in a public GitHub repository and a Kaggle "
     "notebook, with the dataset packed as a Kaggle dataset. The repository will "
     "contain: the notebook, dataset information, a README with run instructions, "
     "a LICENSE, requirements, output figures and this proposal. A Zenodo DOI "
     "will be created for each tagged release.")

# ---------------------------------------------------------------- 7
h1("8. Risks, Limitations and Ethics")
bullets([
    "We use 20% of the data. Rare classes have few test patches, so their scores are uncertain.",
    "Results are for Europe, 2017 to 2018, one date per place. Labels come from the CORINE map and can contain errors.",
    "GPU time on Kaggle is limited. If three models with three seeds do not fit, we reduce seeds first and say so.",
    "All data is public and has no personal data. The use of AI tools is made known and kept within the course limit.",
    "Three seeds give a small sample. Differences below about 0.01 macro-F1 cannot be told apart from seed noise.",
])

# ---------------------------------------------------------------- 8
h1("9. Conclusion")
para(
    "When clouds block optical satellites, land-cover maps must come from radar. "
    "This project will train a transfer-learning ResNet-50 on "
    "optical, radar and fused BigEarthNet v2.0 images under the same conditions. "
    "It will measure how much accuracy each land-cover class loses without optical "
    "images and show which classes a radar-only map can be trusted for."
)

# ---------------------------------------------------------------- refs
h1("References")
refs = [
    "Clasen, K. N., Hackel, L., Burgert, T., Sumbul, G., Demir, B., & Markl, V. (2025). reBEN: Refined BigEarthNet Dataset for Remote Sensing Image Analysis. IGARSS 2025 - 2025 IEEE International Geoscience and Remote Sensing Symposium, 1264–1268. https://doi.org/10.1109/igarss55030.2025.11242834",
    "Drusch, M., Del Bello, U., Carlier, S., Colin, O., Fernandez, V., Gascon, F., Hoersch, B., Isola, C., Laberinti, P., Martimort, P., Meygret, A., Spoto, F., Sy, O., Marchese, F., & Bargellini, P. (2012). Sentinel-2: ESA’s Optical High-Resolution Mission for GMES Operational Services. Remote Sensing of Environment, 120, 25–36. https://doi.org/10.1016/j.rse.2011.11.026",
    "Fuller, A., Millard, K., & Green, J. (2023). CROMA: Remote Sensing Representations with Contrastive Radar-Optical Masked Autoencoders. Advances in Neural Information Processing Systems 36, 5506–5538. https://doi.org/10.52202/075280-0241",
    "hackelle. (n.d.). BigEarthNetV2-LMDB [Data set]. Hugging Face. https://huggingface.co/datasets/hackelle/BigEarthNetV2-LMDB (public mirror of BigEarthNet v2.0 from which our 20% sample was built)",
    "Hong, D., Gao, L., Yokoya, N., Yao, J., Chanussot, J., Du, Q., & Zhang, B. (2021). More Diverse Means Better: Multimodal Deep Learning Meets Remote-Sensing Imagery Classification. IEEE Transactions on Geoscience and Remote Sensing, 59(5), 4340–4354. https://doi.org/10.1109/tgrs.2020.3016820",
    "King, M. D., Platnick, S., Menzel, W. P., Ackerman, S. A., & Hubanks, P. A. (2013). Spatial and Temporal Distribution of Clouds Observed by MODIS Onboard the Terra and Aqua Satellites. IEEE Transactions on Geoscience and Remote Sensing, 51(7), 3826–3852. https://doi.org/10.1109/tgrs.2012.2227333",
    "Sumbul, G., Charfuelan, M., Demir, B., & Markl, V. (2019). BigEarthNet: A Large-Scale Benchmark Archive for Remote Sensing Image Understanding. IGARSS 2019 - 2019 IEEE International Geoscience and Remote Sensing Symposium, 5901–5904. https://doi.org/10.1109/igarss.2019.8900532",
    "Sumbul, G., de Wall, A., Kreuziger, T., Marcelino, F., Costa, H., Benevides, P., Caetano, M., Demir, B., & Markl, V. (2021). BigEarthNet-MM: A Large-Scale, Multimodal, Multilabel Benchmark Archive for Remote Sensing Image Classification and Retrieval [Software and Data Sets]. IEEE Geoscience and Remote Sensing Magazine, 9(3), 174–180. https://doi.org/10.1109/mgrs.2021.3089174",
    "Torres, R., Snoeij, P., Geudtner, D., Bibby, D., Davidson, M., Attema, E., Potin, P., Rommen, B., Floury, N., Brown, M., Traver, I. N., Deghaye, P., Duesmann, B., Rosich, B., Miranda, N., Bruno, C., L’Abbate, M., Croci, R., Pietropaolo, A., … Rostan, F. (2012). GMES Sentinel-1 mission. Remote Sensing of Environment, 120, 9–24. https://doi.org/10.1016/j.rse.2011.05.028",
]
for r in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.first_line_indent = Pt(-18)
    _font(p.add_run(r), 10.5)

doc.save(OUT)
print("wrote", OUT)
