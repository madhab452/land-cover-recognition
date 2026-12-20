# Setting values and why

Every number in the **Configuration** cell of `land_cover.ipynb`, what the Group 24 proposal asks for, what this run actually uses, and the reason for any difference. The notebook carries the same table in the markdown cell right below `Config`.

Reference run for "proposal": `Group24_Madhab_and_Paras.docx`, §4.2–4.5 (O1–O4, H1–H3).

| Setting | Value here | Proposal | Why this value |
|---|---|---|---|
| `data_root` | `data_20pct` | official BigEarthNet v2.0 tree | The real 20 % sample: 96,007 patches, 19/19 classes, 47,573 / 24,469 / 23,965 by split. Built from the HuggingFace LMDB mirror by reading only the overflow pages of the sampled keys (see *Where the data comes from*). Same patches, labels and official split as the release; packed as `.npy.zst` because that is what the Kaggle builder emits and it reads far faster than 1.15M GeoTIFFs. |
| `sensors` | `optical`, `radar`, `fused` | same three arms | The three arms *are* the experiment (RQ1, RQ2, H1–H3). They share architecture, split, seeds and schedule, so any difference is attributable to the sensor. |
| `sample_fraction` | `1.0` | all 96,007 patches of the 20 % archive | Share of the archive that is used, `1.0` = all. A smaller value (for example `0.01`) draws a stratified subset (by split and rarest class, at least one patch per cell, official split kept) so a test run takes minutes. At `1.0` the code path is the same as in the runs before this setting existed (v14, v15). `sample_seed` (`42`) fixes the subset. |
| `seeds` | `(42, 1337)` | 3 seeds (O2) | Two seeds give a first look at seed-to-seed spread, and the analysis averages their predictions per input. Three seeds would take about 50 % longer. On CPU one seed already takes about 9 h at 3 epochs, so use `(42,)` there. Seed 42 is not the sampling seed: `sample_seed` picks the subset. |
| `epochs` | `5` | `30` + early stopping | A cut from the proposal. In v15 (3 epochs) the best epoch was the last one, so the models were still improving. 5 epochs fit a 12 h Kaggle session on a GPU but not on CPU (about 15 h per seed). Early stopping (patience 7) cannot trigger at 5 epochs. |
| `batch_size` | `32` | `128` | Kept at 32 to stay well inside 32 GB of RAM; on the full archive that is 1,487 steps/epoch. Batch 64 measured ~10 % faster per patch; 128 is the GPU setting. |
| `lr` | `1e-3` | `1e-3` | Unchanged from the proposal (AdamW). |
| `weight_decay` | `1e-4` | `1e-4` | Unchanged from the proposal. |
| `lr_patience` | `3` | — | `ReduceLROnPlateau` halves the LR after 3 epochs without a validation micro-F1 gain. At 3 epochs it cannot fire, so the LR is effectively constant — said plainly rather than implied. |
| `early_stopping_patience` | `7` | `7` | Kept from the proposal, but with 3 epochs it cannot trigger: the run is a fixed 3 epochs. |
| `pretrained` | `True` | ImageNet init | ResNet-50 from scratch on hundreds of patches memorises. ImageNet weights with the first conv adapted to 10 / 2 / 12 channels are what makes the comparison meaningful at this size. |
| `threshold` | `0.5` | — | Multi-label sigmoid cut-off, identical for all arms so the comparison is like for like. Per-class AP is threshold-free and reported alongside. |
| `num_workers` | `0` on macOS, `4` elsewhere | — | macOS uses `spawn` and the archive index holds open zip handles that do not survive it. Reads are a zstd decompress + `np.load`, so the main process is fast enough. |
| `stats_max_samples` | `512` | — | Per-band mean/std from at most 512 **training** patches, saved to `band_stats.json` in the run folder. Never estimated on validation or test. |
| `bootstrap_n` | `1000` | bootstrap CIs (O3) | Percentile bootstrap over all 23,965 test patches. 1000 resamples is the usual floor; only Coastal wetlands (23 test positives) and Beaches (30) stay thin, so just those two intervals are wide. |
| `resume` | `True` | — | Finished `(sensor, seed)` pairs are skipped (`record.json` exists). An unfinished pair starts again from epoch 1. A nine-run grid that stops at run six keeps the first five. |
| `mixed_precision` | `True` | — | Autocast and `GradScaler` are enabled only on CUDA; on CPU it is a no-op, so local numbers are not affected. |
| `artifacts_dir` | `artifacts-YYYY-MM-DD_HHMMSS/` (local), `/kaggle/working/artifacts` (Kaggle) | — | Resolved at runtime with `field(default_factory=_new_run_dir)`, so **every run gets its own timestamped folder** locally and never overwrites a previous run (a `-1`, `-2` suffix is added if that second is already taken). Kaggle writes to its per-version output folder. |
| metrics | micro-F1, macro-F1, mAP | O3 | Micro-F1 tracks the common classes, macro-F1 gives every class equal weight (the rare-class story behind H3), mAP is ranking quality and does not depend on the 0.5 cut. |

## Where the data comes from

The mirror `hackelle/BigEarthNetV2-LMDB` is a single 155.37 GB `data.mdb`. Kaggle gives a notebook ~100 GB of disk, which is why three download attempts died at 54 %, 61 % and 65.5 % with `EROFS` — arithmetically, 155 GB never fits.

`tools/build_subset_local.py` avoids the download entirely: it reads the LMDB header, walks the B-tree over HTTP range requests, and fetches **only the overflow pages belonging to the 96,007 sampled keys**.

| | |
|---|---|
| values fetched | 192,014 (96,007 s2 + 96,007 s1) |
| bytes read | 29.0 GB instead of 155.4 GB |
| requests | 157,755 (merged ranges, 48 workers) |
| wall time | 30.8 min, 15.7 MB/s |
| output | 24.6 GB packed, 192,014 `.npy.zst` files |
| tree cache | 18,150 pages (74 MB) in `meta/lmdb_tree`, keyed by LMDB `txnid` |

Provenance is checkable, not asserted: `tools/verify_subset.py` re-read 12 values from the live LMDB and confirmed byte-exact equality, found 0 missing and 0 extra files on either sensor, 19/19 classes, and `pairs_complete: true` in `manifest.json` (a row is kept only if both `<patch_id>.npy.zst` and `<s1_name>.npy.zst` exist).

The archive is written to **`data_20pct/`** in the project directory. Rebuild it at any time with `python tools/build_subset_local.py --out data_20pct --workers 48` (~31 min, deterministic: seed 42 selects the same 96,007 keys). Note that deleting the `artifacts-*/` run folders is safe, but `data_20pct/` is data, not cache.

## Data this run actually uses

| | |
|---|---|
| archive | 96,007 patches, 20 % of BEN v2.0, seed 42, official split preserved |
| this run | **all 96,007**: 47,573 train / 24,469 validation / 23,965 test |
| optical channels | 10 (B02, B03, B04, B08, B05, B06, B07, B8A, B11, B12) |
| radar channels | 2 (VV, VH, dB) |
| labels | 19 multi-label classes |
| runs | 9 (3 sensors × 3 seeds × 3 epochs) |

## Cost

Measured on this machine (10-core CPU, `num_workers=0`, batch 32, 4 torch threads): **68 ms per training patch and 40 ms per inference patch** for ResNet-50 at 120×120.

One full arm is therefore 3 epochs × 47,573 train patches (11,160 s) + 3 × 24,469 validation patches (2,936 s) + 23,965 test patches (958 s) ≈ **15,050 s ≈ 4.2 h**. With one seed the grid is three arms ≈ **12.6 h**, with `resume=True` so an interruption costs at most one unfinished arm. Three seeds would be ~38 h; thirty epochs with early stopping is a GPU job.

## How to restore the proposal settings

One edit in the **Configuration** cell:

```python
epochs: int = 30          # early stopping at patience 7
batch_size: int = 128     # GPU; needs ~48 GB of host RAM at 32 cores / any 16 GB GPU
```

Nothing else depends on these values: the sampler, loaders, metrics, figures and report all derive from `Config`.

## Fit check columns

Each epoch also records `val_loss`, `train_eval_loss` and `train_eval_micro_f1` in `history.csv`. The last two come from a fixed 2,000-patch slice of the training split, evaluated without augmentation. `runs.csv` and `RESULTS.md` add `gap_micro_f1` (that slice minus validation micro-F1, at the best epoch) and `fit_flag`: `overfitting` (validation loss rose for 2 epochs while training loss fell), `still improving` (the best epoch was the last one allowed) or `ok`. Figure 03 plots training and validation loss and micro-F1 per epoch.
