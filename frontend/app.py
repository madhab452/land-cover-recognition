"""Demo: what does the model predict when a sensor is missing?

Run:  python frontend/app.py
Needs: gradio, torch, torchvision, numpy, matplotlib. Weights are downloaded on the first run
       into frontend/weights/. band_stats.json and frontend/samples/ are in the repository.
The preprocessing and model are the same as in land_cover.ipynb.
"""
import json
from pathlib import Path

import sys

import gradio as gr
import matplotlib
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CLASS_NAMES = [
    "Agro-forestry areas", "Arable land", "Beaches, dunes, sands", "Broad-leaved forest",
    "Coastal wetlands", "Complex cultivation patterns", "Coniferous forest",
    "Industrial or commercial units", "Inland waters", "Inland wetlands",
    "Land principally occupied by agriculture, with significant areas of natural vegetation",
    "Marine waters", "Mixed forest", "Moors, heathland and sclerophyllous vegetation",
    "Natural grassland and sparsely vegetated areas", "Pastures", "Permanent crops",
    "Transitional woodland, shrub", "Urban fabric",
]
CHANNELS = {"optical": 10, "radar": 2, "fused": 12}
LABELS = {"optical": "Optical (S2)", "radar": "Radar (S1)", "fused": "Fused (S1 + S2)"}
STATS = json.loads((HERE / "band_stats.json").read_text())
STATS["fused"] = {  # fused = optical bands then radar bands
    "mean": STATS["optical"]["mean"] + STATS["radar"]["mean"],
    "std": STATS["optical"]["std"] + STATS["radar"]["std"],
}
_models: dict[str, nn.Module] = {}
# Weights (ResNet-50, Kaggle v21, seed 42) are hosted on Hugging Face (madhab452/land-cover-resnet50).
WEIGHTS_URL = "https://huggingface.co/madhab452/land-cover-resnet50/resolve/main/{sensor}.pt"


def weights_path(sensor: str) -> Path:
    path = HERE / "weights" / f"{sensor}.pt"
    if not path.exists():  # first run: download once
        import urllib.request

        path.parent.mkdir(exist_ok=True)
        print(f"downloading {sensor} weights ...")
        urllib.request.urlretrieve(WEIGHTS_URL.format(sensor=sensor), path)
    return path


def load_model(sensor: str) -> nn.Module:
    if sensor not in _models:
        model = torchvision.models.resnet50(weights=None)
        old = model.conv1
        model.conv1 = nn.Conv2d(CHANNELS[sensor], old.out_channels, old.kernel_size, old.stride, old.padding, bias=False)
        model.fc = nn.Linear(model.fc.in_features, len(CLASS_NAMES))
        state = torch.load(weights_path(sensor), map_location="cpu")
        model.load_state_dict(state)
        _models[sensor] = model.eval()
    return _models[sensor]


def to_input(sample, sensor: str) -> torch.Tensor:
    """Same steps as read_patch + PatchDataset in the notebook."""
    parts = []
    if sensor in ("optical", "fused"):
        parts.append(np.clip(sample["optical"].astype(np.float32) / 10_000.0, 0.0, 1.0))
    if sensor in ("radar", "fused"):
        parts.append(np.clip(sample["radar"].astype(np.float32), -50.0, 10.0))
    x = np.nan_to_num(np.concatenate(parts).astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    mean = np.array(STATS[sensor]["mean"], dtype=np.float32).reshape(-1, 1, 1)
    std = np.array(STATS[sensor]["std"], dtype=np.float32).reshape(-1, 1, 1)
    return torch.from_numpy((x - mean) / std).unsqueeze(0)


def rgb_preview(sample) -> np.ndarray:
    s2 = np.clip(sample["optical"].astype(np.float32) / 10_000.0, 0, 1)
    rgb = np.stack([s2[2], s2[1], s2[0]], axis=-1)
    return np.clip((rgb - rgb.min()) / (rgb.max() - rgb.min() + 1e-6), 0, 1) ** 0.6


def preview(sample_name: str):
    """Shown as soon as a patch is picked: optical RGB and the two radar bands in one grid."""
    sample = np.load(HERE / "samples" / sample_name, allow_pickle=False)
    vv, vh = np.clip(sample["radar"].astype(np.float32), -50.0, 10.0)

    def grey(a):  # radar has no colour: show backscatter (dB) as grey levels
        lo, hi = np.percentile(a, [2, 98])
        return np.clip((a - lo) / (hi - lo + 1e-6), 0, 1)

    fig, axes = plt.subplots(1, 3, figsize=(9, 3.3))
    panels = [(rgb_preview(sample), "Optical RGB (B04, B03, B02)", None),
              (grey(vv), "Radar VV (dB)", "gray"),
              (grey(vh), "Radar VH (dB)", "gray")]
    for ax, (image, title, cmap) in zip(axes, panels):
        ax.imshow(image, cmap=cmap, vmin=0, vmax=1)
        ax.set_title(title, fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    truth = ", ".join(str(v) for v in sample["labels"])
    return fig, f"**True labels:** {truth}  ({sample['country']})"


def grad_cam(model: nn.Module, x: torch.Tensor, class_idx: int) -> np.ndarray:
    """Grad-CAM for one class on the last ResNet stage; returns a map in [0, 1] of the patch size."""
    store = {}

    def hook(_, __, output):
        store["act"] = output
        output.register_hook(lambda g: store.__setitem__("grad", g))

    handle = model.layer4.register_forward_hook(hook)
    model.zero_grad()
    model(x)[0, class_idx].backward()
    handle.remove()
    weights = store["grad"].mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * store["act"]).sum(dim=1, keepdim=True))
    cam = F.interpolate(cam, size=x.shape[-2:], mode="bilinear", align_corners=False)[0, 0].detach().numpy()
    return (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)


def predict(sample_name: str, sensor_name: str, top_k: int, show_cam: bool):
    sensor = {v: k for k, v in LABELS.items()}[sensor_name]
    sample = np.load(HERE / "samples" / sample_name, allow_pickle=False)
    model = load_model(sensor)
    x = to_input(sample, sensor)
    with torch.no_grad():
        probs = torch.sigmoid(model(x))[0].numpy()
    order = np.argsort(probs)[::-1][: int(top_k)]
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(order) + 1))
    ax.barh([CLASS_NAMES[i][:40] for i in order][::-1], probs[order][::-1], color="#2E7D32")
    ax.axvline(0.5, color="gray", ls="--", lw=1)
    ax.set_xlim(0, 1)
    ax.set_xlabel("probability (dashed line = threshold 0.5)")
    ax.set_title(f"{sensor_name}: top {len(order)} classes")
    fig.tight_layout()
    cam_fig = None
    if show_cam:
        cam = grad_cam(model, to_input(sample, sensor), int(order[0]))
        cam_fig, cax = plt.subplots(figsize=(4, 4))
        cax.imshow(rgb_preview(sample))
        cax.imshow(cam, cmap="jet", alpha=0.45, vmin=0, vmax=1)
        cax.set_title(f"Grad-CAM, {sensor_name}\nclass: {CLASS_NAMES[order[0]][:36]}", fontsize=9)
        cax.axis("off")
        cam_fig.tight_layout()
    return fig, cam_fig


def main():
    import dashboard

    samples = sorted(p.name for p in (HERE / "samples").glob("*.npz"))
    with gr.Blocks(title="Land cover without optical imagery") as demo:
        with gr.Sidebar(open=True) as side:
            gr.Markdown("## Input")
            sample = gr.Dropdown(samples, value=samples[0], label="Patch")
            sensor = gr.Radio(list(LABELS.values()), value=LABELS["fused"], label="Model input")
            top_k = gr.Slider(3, 10, value=5, step=1, label="Classes to show")
            cam = gr.Checkbox(True, label="Grad-CAM for the top class")
            go = gr.Button("Predict", variant="primary")
        gr.Markdown("# Land cover when optical imagery is missing")
        with gr.Tab("Predict") as predict_tab:
            gr.Markdown("Choose a patch and a model input in the sidebar, then click **Predict**. "
                        "Switch from optical to radar to see which classes drop.")
            grid = gr.Plot(label="Patch")
            info = gr.Markdown()
            with gr.Row():
                bars = gr.Plot(label="Output: predicted classes", visible=False)
                camplot = gr.Plot(label="Output: where the model looks (Grad-CAM)", visible=False)
        with gr.Tab("Results dashboard") as dash_tab:
            dashboard.build()
        sample.change(preview, sample, [grid, info])
        demo.load(preview, sample, [grid, info])
        def run(sample_name, sensor_name, k, show_cam):
            fig, cam_fig = predict(sample_name, sensor_name, k, show_cam)
            return gr.Plot(value=fig, visible=True), gr.Plot(value=cam_fig, visible=cam_fig is not None)

        go.click(run, [sample, sensor, top_k, cam], [bars, camplot])
        # an old result no longer matches the input: hide it as soon as any input changes
        for control in (sample, sensor, top_k, cam):
            control.change(lambda: (gr.Plot(visible=False), gr.Plot(visible=False)), None, [bars, camplot])
        # the sidebar belongs to the Predict tab only
        predict_tab.select(lambda: gr.Sidebar(visible=True), None, side)
        dash_tab.select(lambda: gr.Sidebar(visible=False), None, side)
    demo.launch()


if __name__ == "__main__":
    main()
