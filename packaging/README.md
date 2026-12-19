# BigEarthNet v2.0 — 20 % stratified sample (S1 + S2, packed)

A 20 % sample of **BigEarthNet v2.0 / reBEN**, keeping the official geographic
train / validation / test split, repacked as one zstd-compressed NumPy array per
patch per sensor.

This is the same data as the official release — the same patches, the same 19
multi-label classes, the same split — in a different container. It contains no
synthetic or augmented patches.

## Contents

```
metadata.parquet                 96,007 rows
s2/<patch_id>.npy.zst            (10, 120, 120) uint16
s1/<s1_name>.npy.zst             (2, 120, 120) float16
manifest.json                    counts, sizes, provenance, pairing status
progress.log                     the build log, one line per ~5 s
dataset-metadata.json            Kaggle dataset card
```

| | |
|---|---|
| patches | 96,007 |
| train / validation / test | 47,573 / 24,469 / 23,965 |
| classes | 19 (every class has support in every split) |
| optical bands | B02, B03, B04, B08, B05, B06, B07, B8A, B11, B12 |
| radar bands | VV, VH |
| packed size | 24.6 GB |

`metadata.parquet` columns: `patch_id`, `labels` (list of 19-class names),
`split`, `country`, `s1_name`, `s2v1_name`, `contains_seasonal_snow`,
`contains_cloud_or_shadow`. Patches flagged for seasonal snow, cloud or cloud
shadow are already excluded.

## Reading a patch

```python
import io, zstandard, numpy as np

def load(path):
    raw = zstandard.ZstdDecompressor().decompress(open(path, "rb").read())
    return np.load(io.BytesIO(raw))

s2 = load("s2/S2A_MSIL2A_20170720T100031_N9999_R122_T34UDG_75_59.npy.zst")  # (10,120,120) uint16
s1 = load("s1/S1B_IW_GRDH_1SDV_20170719T045054_34UDG_75_59.npy.zst")        # (2,120,120) float16
```

Preprocessing used by the reference notebook: Sentinel-2 reflectance
`DN / 10000`, clipped to `[0, 1]`; Sentinel-1 backscatter in dB, clipped to
`[-50, 10]`.

## How it was built

The source mirror (`hackelle/BigEarthNetV2-LMDB`) is a single 155.37 GB LMDB
file, which does not fit on a 100 GB Kaggle notebook disk — three straight
downloads died at 54 %, 61 % and 65.5 % with `EROFS`.

Instead, the builder reads the LMDB B-tree over HTTP range requests and fetches
**only the overflow pages of the sampled keys**:

| | |
|---|---|
| values fetched | 192,014 (96,007 optical + 96,007 radar) |
| bytes read | 29.0 GB instead of 155.4 GB |
| HTTP requests | 157,755 (merged ranges, 48 workers) |
| wall time | 30.8 min at 15.7 MB/s |
| tree pages cached | 18,150 (74 MB), keyed by LMDB transaction id |

The sample itself is the proposal's recipe: assign every patch to its **rarest
active class**, then sample 20 % inside each `(split, rarest class)` cell with
`numpy.random.default_rng(42)`.

## Verification

* `tools/verify_subset.py` re-read 12 values from the live LMDB and compared
  them to the stored files: **byte-exact**.
* 96,007 optical files and 96,007 radar files, **0 missing, 0 extra**.
* Every metadata row has **both** sensors; a row was kept only if both files
  existed (`pairs_complete: true` in `manifest.json`).
* 19/19 classes present, split counts match the official split.

## License and attribution

Derived from BigEarthNet v2.0 (reBEN), distributed under
**CDLA-Permissive-1.0**. Please cite the original dataset:

> Sumbul, G., Ahishali, M., Ok, A. O., & Demir, B. (2023). BigEarthNet v2.0:
> Improved Download Speed and Usage with Meta-Data for a Decade of Sentinel-2
> Imagery. arXiv:2303.04118.

and the mirror used here: `hackelle/BigEarthNetV2-LMDB` on HuggingFace.
