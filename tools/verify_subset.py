"""Verify a built subset against the live LMDB, without trusting the builder.

Checks, cheapest first:
  1. every metadata row has both files, and every file has a metadata row;
  2. array dtype/shape for a random sample of files;
  3. byte-exact rebuild for a few random patches: re-read the value over HTTP,
     re-run the same decode + resample, compare to the stored array;
  4. class/split coverage against the sample definition.

Usage:  python tools/verify_subset.py data_20pct --n 12
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import zstandard

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_subset_local import (  # noqa: E402
    BAND_NAMES,
    STORE_DTYPE,
    Http,
    TreeCache,
    URL,
    stack_record,
)
from remote_lmdb import RemoteLMDB  # noqa: E402
from safetensors import numpy as st  # noqa: E402


def load(path: Path) -> np.ndarray:
    return np.load(io.BytesIO(zstandard.ZstdDecompressor().decompress(path.read_bytes())))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="data_20pct")
    ap.add_argument("--n", type=int, default=12, help="patches to re-read from the LMDB")
    args = ap.parse_args()
    out = Path(args.out)

    meta_path = out / "metadata.parquet"
    if not meta_path.exists():
        print(f"FAIL {meta_path} missing - build did not finish")
        return 1
    meta = pd.read_parquet(meta_path)
    print(f"metadata rows: {len(meta):,}")

    problems: list[str] = []

    # 1. file <-> row correspondence
    for sensor, col in (("s2", "patch_id"), ("s1", "s1_name")):
        files = {p.stem.replace(".npy", "") for p in (out / sensor).glob("*.npy.zst")}
        wanted = set(meta[col].astype(str))
        missing = wanted - files
        extra = files - wanted
        print(f"{sensor}: {len(files):,} files, {len(missing):,} missing, {len(extra):,} extra")
        if missing:
            problems.append(f"{sensor}: {len(missing)} metadata rows without a file")
        if extra:
            problems.append(f"{sensor}: {len(extra)} files without a metadata row")

    # 2. shapes/dtypes on a random sample of stored files
    rng = np.random.default_rng(0)
    for sensor, col in (("s2", "patch_id"), ("s1", "s1_name")):
        names = sorted(p.stem.replace(".npy", "") for p in (out / sensor).glob("*.npy.zst"))
        if not names:
            continue
        for name in rng.choice(names, size=min(8, len(names)), replace=False):
            arr = load(out / sensor / f"{name}.npy.zst")
            want = (len(BAND_NAMES[sensor]), 120, 120)
            if arr.shape != want or arr.dtype != STORE_DTYPE[sensor]:
                problems.append(f"{sensor}/{name}: {arr.shape} {arr.dtype} != {want}")
            if sensor == "s2" and not (0 <= arr.min() and arr.max() <= 20000):
                problems.append(f"{sensor}/{name}: implausible DN range {arr.min()}..{arr.max()}")
            if sensor == "s1" and not np.isfinite(arr).all():
                problems.append(f"{sensor}/{name}: non-finite radar values")
        print(f"{sensor}: sampled {min(8, len(names))} files for shape/dtype/range")

    # 3. byte-exact rebuild against the live LMDB
    http = Http(URL)
    db = RemoteLMDB(URL)
    db.fetcher = http.range
    db.cache_pages = 200_000
    if TreeCache(Path("meta/lmdb_tree")).load(db):
        print("tree loaded from meta/lmdb_tree cache")
    else:
        db.prefetch_tree(http, workers=32)
    checked = 0
    for _, row in meta.sample(n=min(args.n, len(meta)), random_state=1).iterrows():
        for sensor, key in (("s2", row["patch_id"]), ("s1", row["s1_name"])):
            loc = db.locate(str(key))
            if loc is None:
                problems.append(f"{sensor}/{key}: not in LMDB")
                continue
            raw = db.read_overflow_pages(http, *loc)
            rebuilt = stack_record(st.load(raw), sensor)
            stored = load(out / sensor / f"{key}.npy.zst")
            if not np.array_equal(rebuilt, stored):
                problems.append(f"{sensor}/{key}: rebuilt array differs from stored")
            checked += 1
    print(f"byte-exact rebuild: {checked} values re-read from the LMDB, {http.requests_made} requests")

    # 4. coverage
    from collections import Counter

    classes = Counter(c for labels in meta["labels"] for c in labels)
    print(f"classes present: {len(classes)}/19 | splits: {meta['split'].value_counts().to_dict()}")
    if len(classes) != 19:
        problems.append(f"only {len(classes)}/19 classes present")

    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nOK: subset matches the LMDB and the sample definition")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
