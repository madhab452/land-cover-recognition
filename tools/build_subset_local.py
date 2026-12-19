"""Build the BigEarthNet v2.0 20 % subset locally by reading LMDB pages over HTTP.

The HF mirror is a single 155 GB ``data.mdb``; it cannot be stored on a 100 GB
Kaggle disk (that is why the download always died at ~65 % with ``EROFS``). But
we only need ~20 % of the keys, and each value is a contiguous run of overflow
pages. So: fetch the B-tree once, locate the sampled keys, and read only those
runs - then write the same packed ``.npy.zst`` layout the training notebook
already reads.

Two things make this practical on a ~220 ms-RTT link:

* the tree (18 k pages) is fetched in merged ranges of <= 64 pages, ~300
  requests instead of 18 k;
* neighbouring value runs are merged when the gap between them is small, so one
  request covers several patches (the HTTP round trip dominates, not bandwidth).

Usage
-----
  python tools/build_subset_local.py --plan-only          # measure + print ETA
  python tools/build_subset_local.py                     # full 96,007-patch build
  python tools/build_subset_local.py --resume            # continue after a stop
  python tools/build_subset_local.py --limit 40 --out /tmp/probe   # smoke test
"""

from __future__ import annotations

import argparse
import io
import json
import os
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import torch
import torch.nn.functional as F
import zstandard

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from remote_lmdb import PAGEHDRSZ, RemoteLMDB  # noqa: E402
from safetensors import numpy as st  # noqa: E402

REPO = "hackelle/BigEarthNetV2-LMDB"
URL = f"https://huggingface.co/datasets/{REPO}/resolve/main/BENv2.lmdb/data.mdb"

S2_BANDS = ["B02", "B03", "B04", "B08", "B05", "B06", "B07", "B8A", "B11", "B12"]
S1_BANDS = ["VV", "VH"]
BAND_NAMES = {"s2": S2_BANDS, "s1": S1_BANDS}
STORE_DTYPE = {"s2": np.uint16, "s1": np.float16}
KEY_COLUMN = {"s2": "patch_id", "s1": "s1_name"}
PATCH = 120

# measured on this link: ~0.22 s round trip, ~0.6-0.7 MB/s per connection
RTT_SECONDS = 0.22
CONN_BYTES_PER_SEC = 0.6e6

torch.set_num_threads(1)  # one torch thread per pool worker; avoids oversubscription


# --------------------------------------------------------------------------- http
class Http:
    """Thread-local keep-alive sessions against the resolved CDN URL."""

    def __init__(self, url: str):
        import threading

        self.local = threading.local()
        self.requests_made = 0
        self.bytes_fetched = 0
        self.lock = threading.Lock()
        self.base_url = url
        self.resolved_at = 0.0
        self.refresh()  # CDN URL; keeps a redirect out of every later request

    def refresh(self) -> None:
        """Re-resolve the CDN URL.

        The HuggingFace xet URL is signed and stops working after about an hour;
        when that happens requests do not fail fast, they hang, and every worker
        blocks. Re-resolving costs one request and avoids the stall.
        """
        r = requests.Session().get(
            self.base_url, headers={"Range": "bytes=0-0"}, allow_redirects=True,
            timeout=(30, 60),
        )
        r.raise_for_status()
        self.url = r.url
        self.resolved_at = time.time()

    def _session(self) -> requests.Session:
        s = getattr(self.local, "s", None)
        if s is None:
            s = requests.Session()
            adapter = requests.adapters.HTTPAdapter(
                pool_connections=1, pool_maxsize=1, max_retries=0
            )
            s.mount("https://", adapter)
            s.mount("http://", adapter)
            self.local.s = s
        return s

    def range(self, start: int, end: int) -> bytes:
        want = end - start + 1
        last: Exception | None = None
        if time.time() - self.resolved_at > 1200:  # refresh before the token dies
            with self.lock:
                if time.time() - self.resolved_at > 1200:
                    try:
                        self.refresh()
                    except Exception:
                        pass
        for attempt in range(12):
            if attempt in (3, 7, 10):
                # A hung or expired signed URL looks like a timeout, and a DNS
                # failure means the CDN host moved: both are cured by re-resolving
                # and dropping this thread's stale pool.
                with self.lock:
                    try:
                        self.refresh()
                    except Exception:
                        pass
                self.local.s = None
            try:
                r = self._session().get(
                    self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=(30, 120)
                )
                if r.status_code == 206 and len(r.content) == want:
                    with self.lock:
                        self.requests_made += 1
                        self.bytes_fetched += want
                    return r.content
                last = RuntimeError(f"HTTP {r.status_code}, {len(r.content)}/{want} B")
            except Exception as exc:  # noqa: BLE001 - network
                last = exc
            if attempt + 1 < 12:
                time.sleep(min(60.0, 5.0 * (attempt + 1)))
        raise RuntimeError(f"range {start}-{end} failed: {last}")


# ------------------------------------------------------------------ array prep
def to_grid(array: np.ndarray) -> np.ndarray:
    """Bilinearly resample one band to 120x120, rounding integer DN values."""
    if array.shape == (PATCH, PATCH):
        return array
    tensor = torch.from_numpy(np.ascontiguousarray(array, dtype=np.float32))[None, None]
    resized = F.interpolate(tensor, size=(PATCH, PATCH), mode="bilinear", align_corners=False)
    resized = resized[0, 0].numpy()
    if np.issubdtype(array.dtype, np.integer):
        return np.rint(resized).astype(array.dtype)
    return resized.astype(array.dtype)


def stack_record(record: dict, sensor: str) -> np.ndarray:
    arrays = [to_grid(np.asarray(record[band])) for band in BAND_NAMES[sensor]]
    return np.stack(arrays).astype(STORE_DTYPE[sensor])


class TreeCache:
    """Store the LMDB B-tree pages on disk so a rebuild need not refetch them.

    Walking the tree costs ~18 k round trips (~5 min on this link) because the
    file is fragmented after 2 148 write transactions. The pages are only valid
    for one transaction id, so the id is stored alongside and checked.
    """

    def __init__(self, root: Path):
        self.root = root
        self.bin = root / "pages.bin"
        self.index = root / "index.json"

    def load(self, db) -> bool:
        if not (self.bin.exists() and self.index.exists()):
            return False
        meta = json.loads(self.index.read_text())
        if meta.get("txnid") != db.txnid or meta.get("page_size") != db.page_size:
            return False
        blob = self.bin.read_bytes()
        if len(blob) != meta["count"] * db.page_size:
            return False
        for i, pgno in enumerate(meta["pages"]):
            db._cache_page(pgno, blob[i * db.page_size : (i + 1) * db.page_size])
        return True

    def save(self, db) -> None:
        pgnos = list(db._cache.keys())
        if not pgnos:
            return
        self.root.mkdir(parents=True, exist_ok=True)
        with open(self.bin, "wb") as fh:
            for pgno in pgnos:
                fh.write(db._cache[pgno])
        self.index.write_text(json.dumps({"txnid": db.txnid, "page_size": db.page_size,
                                          "count": len(pgnos), "pages": pgnos}))


# ------------------------------------------------------------------ plan / runs
def value_span(page_size: int, pgno: int, size: int) -> tuple[int, int]:
    """Byte range occupied by a value stored on overflow pages."""
    n_pages = (size + PAGEHDRSZ + page_size - 1) // page_size
    start = pgno * page_size
    return start, start + n_pages * page_size - 1


def merge_into_runs(tasks, page_size, gap_bytes: int, max_run_bytes: int):
    """Group values whose byte ranges are close, so one request covers several."""
    ordered = sorted(tasks, key=lambda t: t[2])
    runs = []
    for task in ordered:
        start, end = value_span(page_size, task[2], task[3])
        if runs:
            r = runs[-1]
            if start - r["end"] - 1 <= gap_bytes and max(end, r["end"]) - r["start"] + 1 <= max_run_bytes:
                r["end"] = max(r["end"], end)
                r["tasks"].append(task)
                continue
        runs.append({"start": start, "end": end, "tasks": [task]})
    return runs


def estimate_seconds(runs, workers: int) -> float:
    service = sum(RTT_SECONDS + (r["end"] - r["start"] + 1) / CONN_BYTES_PER_SEC for r in runs)
    return service / workers


# --------------------------------------------------------------------- progress
class Progress:
    def __init__(self, total: int, log_path: Path, status_path: Path):
        self.total = total
        self.done = 0
        self.bytes_out = 0
        self.started = time.time()
        self.lock = __import__("threading").Lock()
        self.log_path = log_path
        self.status_path = status_path
        self.last = 0.0
        self.counts = {"s2": 0, "s1": 0}

    def log(self, msg: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        with self.lock:
            with open(self.log_path, "a") as fh:
                fh.write(line + "\n")
        print(line, flush=True)

    def tick(self, sensor: str, nbytes: int) -> None:
        with self.lock:
            self.done += 1
            self.counts[sensor] = self.counts.get(sensor, 0) + 1
            self.bytes_out += nbytes
            now = time.time()
            if now - self.last < 5.0:
                return
            self.last = now
            elapsed = now - self.started
            rate = self.done / elapsed if elapsed else 0
            left = (self.total - self.done) / rate if rate else 0
            eta = time.strftime("%H:%M:%S", time.localtime(now + left))
            pct = 100.0 * self.done / self.total
            line = (
                f"  {self.done:,}/{self.total:,} values ({pct:5.1f}%) | "
                f"s2 {self.counts.get('s2', 0):,} s1 {self.counts.get('s1', 0):,} | "
                f"packed {self.bytes_out / 1e9:.2f} GB | {rate * 60:,.0f} values/min | "
                f"elapsed {elapsed / 60:.1f} min | ETA {eta} ({left / 60:.1f} min left)"
            )
            with open(self.log_path, "a") as fh:
                fh.write(f"{time.strftime('%H:%M:%S')}{line}\n")
            with open(self.status_path, "w") as fh:
                json.dump(
                    {
                        "done": self.done,
                        "total": self.total,
                        "percent": round(pct, 2),
                        "counts": self.counts,
                        "packed_gb": round(self.bytes_out / 1e9, 3),
                        "values_per_min": round(rate * 60, 1),
                        "elapsed_min": round(elapsed / 60, 2),
                        "eta_clock": eta,
                        "minutes_left": round(left / 60, 2),
                    },
                    fh,
                    indent=2,
                )
        print(line, flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default="meta/sample_20pct.parquet")
    ap.add_argument("--out", default="data_20pct")
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--gap-mb", type=float, default=0.0, help="0 = pick by plan")
    ap.add_argument("--level", type=int, default=3)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for sensor in ("s2", "s1"):
        (out / sensor).mkdir(parents=True, exist_ok=True)
    log_path = out / "progress.log"
    status_path = out / "status.json"

    sample = pd.read_parquet(args.sample)
    if args.limit:
        sample = sample.head(args.limit).copy()

    http = Http(URL)
    db = RemoteLMDB(URL)
    db.cache_pages = 60_000
    db.fetcher = http.range

    prog = Progress(total=2 * len(sample), log_path=log_path, status_path=status_path)
    prog.log(f"sample {len(sample):,} patches -> {out}/ | workers {args.workers}")
    prog.log(
        f"lmdb {db.size / 1e9:.1f} GB, page {db.page_size} B, depth {db.depth}, "
        f"{db.entries:,} entries"
    )

    # ---- 1. tree: from disk cache if possible, else ~18 k requests
    t0 = time.time()
    cache = TreeCache(Path("meta/lmdb_tree"))
    if cache.load(db):
        prog.log(f"tree: {len(db._cache):,} pages loaded from meta/lmdb_tree in "
                 f"{time.time() - t0:.1f}s (txnid {db.txnid})")
    else:
        levels = []

        def note(pages, branch, leaf, runs):
            levels.append((pages, branch, leaf))
            prog.log(f"  tree level: {pages:,} pages so far "
                     f"({branch:,} branch, {leaf:,} leaf), {len(levels)} levels")

        info = db.prefetch_tree(http, workers=min(args.workers, 32), progress=note)
        prog.log(
            f"tree: {info['pages']:,} pages ({info['branch_pages']:,} branch + "
            f"{info['leaf_pages']:,} leaf) in {info['seconds']:.1f}s, "
            f"{http.bytes_fetched / 1e6:.1f} MB, {http.requests_made} requests"
        )
        cache.save(db)
        prog.log(f"tree cached to meta/lmdb_tree ({len(db._cache):,} pages)")

    # ---- 2. locate every sampled key: one pass over the cached leaves
    t0 = time.time()
    wanted: dict[bytes, str] = {}
    for sensor in ("s2", "s1"):
        for key in sample[KEY_COLUMN[sensor]].astype(str):
            wanted[key.encode()] = sensor
    found: dict[bytes, tuple[int, int]] = {}
    for key, pgno, size in db.iter_leaf_values():
        if key in wanted and pgno is not None:
            found[key] = (pgno, size)
    tasks: list[tuple[str, str, int, int]] = []
    missing: dict[str, list[str]] = {"s2": [], "s1": []}
    for sensor in ("s2", "s1"):
        for key in sample[KEY_COLUMN[sensor]].astype(str):
            hit = found.get(key.encode())
            if hit is None:
                missing[sensor].append(key)
            else:
                tasks.append((sensor, key, hit[0], hit[1]))
    prog.log(
        f"locate: {len(tasks):,}/{2 * len(sample):,} keys found "
        f"({sum(len(v) for v in missing.values())} missing) in {time.time() - t0:.1f}s"
    )

    if args.resume:
        before = len(tasks)
        tasks = [t for t in tasks if not (out / t[0] / f"{t[1]}.npy.zst").exists()]
        prog.log(f"resume: {before - len(tasks):,} already on disk, {len(tasks):,} to fetch")

    # ---- 3. choose the merge gap (round trips dominate, so bigger runs win)
    payload = sum(t[3] for t in tasks)
    if args.plan_only:
        print(f"\nvalues: {len(tasks):,} | payload (only needed bytes): {payload / 1e9:.2f} GB")
        print(f"{'gap':>8} {'runs':>8} {'read GB':>9} {'waste':>7} {'est. min':>9}")
        best = None
        for gap_mb in (0, 0.064, 0.128, 0.25, 0.5, 1.0, 2.0, 4.0):
            runs = merge_into_runs(tasks, db.page_size, int(gap_mb * 1e6), 4_000_000)
            read = sum(r["end"] - r["start"] + 1 for r in runs)
            est = estimate_seconds(runs, args.workers) / 60
            print(
                f"{gap_mb:8.3f} {len(runs):8,} {read / 1e9:9.2f} "
                f"{100 * (read / payload - 1):6.0f}% {est:9.1f}"
            )
            if best is None or est < best[0]:
                best = (est, gap_mb, len(runs), read)
        est, gap_mb, n_runs, read = best
        print(
            f"\nbest gap {gap_mb} MB -> {n_runs:,} requests, {read / 1e9:.2f} GB read, "
            f"~{est:.1f} min with {args.workers} workers"
        )
        return 0

    if args.gap_mb:
        gap_bytes = int(args.gap_mb * 1e6)
        runs = merge_into_runs(tasks, db.page_size, gap_bytes, 4_000_000)
    else:
        scored = []
        for gap_mb in (0, 0.064, 0.128, 0.25, 0.5, 1.0, 2.0, 4.0):
            runs = merge_into_runs(tasks, db.page_size, int(gap_mb * 1e6), 4_000_000)
            read = sum(r["end"] - r["start"] + 1 for r in runs)
            scored.append((estimate_seconds(runs, args.workers), gap_mb, len(runs), read, runs))
        scored.sort(key=lambda x: x[0])
        est, gap_mb, n_runs, read, runs = scored[0]
        prog.log(
            f"plan: gap {gap_mb} MB -> {n_runs:,} requests, {read / 1e9:.2f} GB "
            f"(payload {payload / 1e9:.2f} GB), ~{est / 60:.1f} min estimated"
        )

    prog.total = len(tasks)
    prog.started = time.time()

    # ---- 4. fetch merged runs, decode, pack
    failed: list[dict] = []
    fail_lock = threading.Lock()

    def fetch_run(run: dict) -> None:
        blob = http.range(run["start"], run["end"])
        for sensor, key, pgno, size in run["tasks"]:
            off = pgno * db.page_size - run["start"] + PAGEHDRSZ
            raw = blob[off : off + size]
            record = st.load(raw)
            stacked = stack_record(record, sensor)
            buf = io.BytesIO()
            np.save(buf, stacked, allow_pickle=False)
            payload_bytes = zstandard.ZstdCompressor(level=args.level).compress(buf.getvalue())
            dest = out / sensor / f"{key}.npy.zst"
            tmp = dest.with_suffix(".npy.zst.tmp")
            tmp.write_bytes(payload_bytes)
            os.replace(tmp, dest)
            prog.tick(sensor, len(payload_bytes))

    def work(run: dict) -> None:
        """One merged HTTP run; a failure is recorded, never fatal to the pool."""
        try:
            fetch_run(run)
        except Exception as exc:  # noqa: BLE001 - network
            with fail_lock:
                failed.append(run)
            prog.log(f"run failed {run['start']}-{run['end']}: {type(exc).__name__}: {str(exc)[:160]}")

    t1 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work, runs))
    for attempt in range(1, 7):  # transient DNS/CDN trouble: retry, do not abort
        if not failed:
            break
        retry = failed[:]
        failed.clear()
        prog.log(f"retry pass {attempt}: {len(retry):,} failed runs")
        time.sleep(min(120.0, 15.0 * attempt))
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(work, retry))
    if failed:
        prog.log(f"WARNING: {len(failed):,} runs still failing after retries; "
                 f"restart with --resume to finish them")
    elapsed = time.time() - t1

    packed = 0
    n_on_disk = 0
    for p in out.rglob("*.npy.zst"):
        packed += p.stat().st_size
        n_on_disk += 1
    prog.log(
        f"done: {len(tasks):,} values in {elapsed / 60:.1f} min | "
        f"read {http.bytes_fetched / 1e9:.2f} GB in {http.requests_made:,} requests "
        f"({http.bytes_fetched / 1e6 / elapsed:.1f} MB/s)"
    )
    prog.log(f"packed output: {packed / 1e9:.2f} GB in {out}")

    manifest = {
        "dataset": "BigEarthNet v2.0 (reBEN) - local 20 % subset",
        "source": f"huggingface:{REPO} (read over HTTP ranges; 155 GB file never stored)",
        "sample": args.sample,
        "sample_fraction": 0.20,
        "sample_seed": 42,
        "n_requested": int(len(sample)),
        "n_values_written": n_on_disk,
        "n_values_fetched_this_run": len(tasks),
        "missing": {k: len(v) for k, v in missing.items()},
        "split_counts": {k: int(v) for k, v in sample["split"].value_counts().items()},
        "arrays": {
            "s2": {"bands": S2_BANDS, "dtype": "<u2", "shape": [10, 120, 120],
                   "entry": "s2/<patch_id>.npy.zst"},
            "s1": {"bands": S1_BANDS, "dtype": "<f2", "shape": [2, 120, 120],
                   "entry": "s1/<s1_name>.npy.zst"},
        },
        "resampling": "bilinear to 120x120 (align_corners=False), integer DN rounded",
        "bytes_read": int(http.bytes_fetched),
        "requests": int(http.requests_made),
        "packed_bytes": int(packed),
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    # ---- 5. pairing invariant: a row is kept only if BOTH sensors are on disk
    both = [
        (out / "s2" / f"{pid}.npy.zst").exists() and (out / "s1" / f"{s1}.npy.zst").exists()
        for pid, s1 in zip(sample["patch_id"].astype(str), sample["s1_name"].astype(str))
    ]
    kept = sample[pd.Series(both, index=sample.index)].reset_index(drop=True)
    if len(kept) != len(sample):
        prog.log(f"PAIRING: dropping {len(sample) - len(kept):,} rows without both sensors")
    listed = set(kept["patch_id"].astype(str)) | set(kept["s1_name"].astype(str))
    orphans = [
        p.name for sensor in ("s2", "s1") for p in (out / sensor).glob("*.npy.zst")
        if p.name.replace(".npy.zst", "") not in listed
    ]
    if orphans:
        prog.log(f"PAIRING: {len(orphans):,} files belong to no kept row (e.g. {orphans[:3]})")
    sample = kept

    manifest["n_rows_kept"] = int(len(kept))
    manifest["rows_dropped_missing_pair"] = int(len(both) - len(kept))
    manifest["orphan_files"] = len(orphans)
    manifest["pairs_complete"] = bool(len(kept) == len(both) and not orphans)

    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    kept.to_parquet(out / "metadata.parquet", index=False)
    prog.log(
        f"metadata.parquet written ({len(kept):,} rows, each with s2+s1) | "
        f"pairs_complete={manifest['pairs_complete']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
