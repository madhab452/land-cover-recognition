"""Results dashboard for one Kaggle run at a time.

It lists every run folder `artifacts/<version>/artifacts/` that has a runs.csv, so a new version
shows up without code changes (use the Refresh button while the app is open).
Used as a tab in app.py; run this file alone with `python frontend/dashboard.py`.
"""
from pathlib import Path

import gradio as gr
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
SENSORS = ["optical", "radar", "fused"]
SENSOR_LABEL = {"optical": "Optical (S2)", "radar": "Radar (S1)", "fused": "Fused (S1+S2)"}
SENSOR_COLOR = {"optical": "#2E7D32", "radar": "#1565C0", "fused": "#6A1B9A"}


def versions() -> list[str]:
    """Version folders with results, newest first (v21 before v20)."""
    found = [p.parent.parent.name for p in (ROOT / "artifacts").glob("*/artifacts/runs.csv")]
    def number(v: str) -> tuple:  # v21 -> (21, ""), v15_local -> (15, "_local")
        digits = "".join(c for c in v if c.isdigit())
        return (int(digits) if digits else -1, v)

    return sorted(found, key=number, reverse=True)


def folder(v: str) -> Path:
    return ROOT / "artifacts" / v / "artifacts"


def load(v: str, name: str):
    path = folder(v) / name
    return pd.read_csv(path) if path.exists() else None


def short(name: str, n: int = 34) -> str:
    return name if len(name) <= n else name[: n - 1] + "…"


def summary(v: str) -> str:
    r = load(v, "runs.csv")
    seeds = r["seed"].nunique()
    epochs = int(r["epochs_completed"].max())
    return (f"**{v}**: {seeds} seed(s), up to {epochs} epochs, {len(r)} runs, "
            f"{int(r['n_train'].iloc[0]):,} train / {int(r['n_val'].iloc[0]):,} validation / "
            f"{int(r['n_test'].iloc[0]):,} test patches.")


def overall_table(v: str) -> pd.DataFrame:
    r = load(v, "runs.csv").groupby("sensor")[["micro_f1", "macro_f1", "mAP"]].agg(["mean", "std"])
    rows = []
    for s in SENSORS:
        if s in r.index:
            rows.append({"input": SENSOR_LABEL[s], **{
                m: f"{r.loc[s, (m, 'mean')]:.4f} ± {np.nan_to_num(r.loc[s, (m, 'std')]):.4f}"
                for m in ["micro_f1", "macro_f1", "mAP"]}})
    return pd.DataFrame(rows)


def overall_plot(v: str, metric: str):
    r = load(v, "runs.csv").groupby("sensor")[metric].agg(["mean", "std"]).reindex(SENSORS).dropna(subset=["mean"])
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.bar([SENSOR_LABEL[s] for s in r.index], r["mean"], yerr=r["std"].fillna(0), capsize=4,
           color=[SENSOR_COLOR[s] for s in r.index])
    for i, m in enumerate(r["mean"]):
        ax.text(i, m + 0.012, f"{m:.3f}", ha="center", fontsize=9)
    ax.set_ylim(0.3, 0.9)
    ax.set_ylabel(metric.replace("_", "-"))
    ax.set_title(f"{v}: test {metric.replace('_', '-')}, mean ± std over seeds")
    fig.tight_layout()
    return fig


def per_class_plot(v: str, sensor: str):
    d = load(v, "class_sensor_loss.csv")
    if d is None or f"f1_{sensor}" not in d:
        return None
    d = d.sort_values(f"f1_{sensor}")
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    ax.barh([short(c) for c in d["class"]], d[f"f1_{sensor}"], color=SENSOR_COLOR[sensor])
    for i, m in enumerate(d[f"f1_{sensor}"]):
        ax.text(m + 0.01, i, f"{m:.2f}", va="center", fontsize=7)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("F1 on the test split (ensemble of the seeds)")
    ax.set_title(f"{v}: per-class F1, {SENSOR_LABEL[sensor]}")
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return fig


def loss_plot(v: str):
    d = load(v, "class_sensor_loss.csv")
    if d is None or "loss_without_optical" not in d:
        return None
    d = d.sort_values("loss_without_optical")
    err = None
    if {"loss_without_optical_lo", "loss_without_optical_hi"} <= set(d.columns):
        err = np.vstack([d["loss_without_optical"] - d["loss_without_optical_lo"],
                         d["loss_without_optical_hi"] - d["loss_without_optical"]])
    med = d["loss_without_optical"].median()
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    ax.barh([short(c) for c in d["class"]], d["loss_without_optical"], xerr=err, capsize=2, color="#1565C0")
    ax.axvline(med, color="gray", ls="--", lw=1)
    ax.set_xlabel(f"F1 lost without optical = F1(fused) − F1(radar)" + (", 95% interval" if err is not None else "") + f" (median {med:.3f})")
    ax.set_title(f"{v}: which classes need optical?")
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return fig


def hypotheses(v: str) -> pd.DataFrame:
    h = load(v, "hypothesis_scorecard.csv")
    if h is None:
        return pd.DataFrame({"note": ["This run has no hypothesis_scorecard.csv"]})
    return h[["hypothesis", "evidence", "verdict"]]


def run_details(v: str) -> pd.DataFrame:
    r = load(v, "runs.csv")
    cols = ["sensor", "seed", "epochs_completed", "best_epoch", "micro_f1", "macro_f1", "mAP", "gap_micro_f1", "fit_flag"]
    return r.reindex(columns=cols).dropna(axis=1, how="all").round(4)


def build():
    """Put the dashboard inside the current gr.Blocks context."""
    choices = versions()
    with gr.Row():
        version = gr.Dropdown(choices, value=choices[0], label="Run (version)", scale=3)
        refresh = gr.Button("Refresh list", scale=1)
    info = gr.Markdown(summary(choices[0]))
    with gr.Tab("Overall"):
        metric = gr.Radio(["micro_f1", "macro_f1", "mAP"], value="macro_f1", label="Metric")
        plot = gr.Plot(value=overall_plot(choices[0], "macro_f1"))
        table = gr.Dataframe(value=overall_table(choices[0]), label="Mean ± std over seeds", interactive=False)
    with gr.Tab("Per class"):
        sensor = gr.Radio(SENSORS, value="fused", label="Input")
        plot2 = gr.Plot(value=per_class_plot(choices[0], "fused"))
    with gr.Tab("Loss without optical"):
        plot3 = gr.Plot(value=loss_plot(choices[0]))
    with gr.Tab("Hypotheses"):
        hyp = gr.Dataframe(value=hypotheses(choices[0]), interactive=False, wrap=True)
    with gr.Tab("Runs"):
        runs = gr.Dataframe(value=run_details(choices[0]), interactive=False)

    def show_version(v):
        return (summary(v), overall_plot(v, "macro_f1"), "macro_f1", overall_table(v),
                per_class_plot(v, "fused"), "fused", loss_plot(v), hypotheses(v), run_details(v))

    version.change(show_version, version, [info, plot, metric, table, plot2, sensor, plot3, hyp, runs])
    metric.change(overall_plot, [version, metric], plot)
    sensor.change(per_class_plot, [version, sensor], plot2)
    refresh.click(lambda: gr.Dropdown(choices=versions()), None, version)


if __name__ == "__main__":
    with gr.Blocks(title="Results dashboard") as demo:
        build()
    demo.launch()
