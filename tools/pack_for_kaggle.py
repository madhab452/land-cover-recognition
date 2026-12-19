"""Pack data_20pct into a handful of stored (uncompressed) zip parts for Kaggle.

Why zips rather than 192k loose files:
  * 192,014 files is slow for Kaggle to ingest and slow to mount;
  * the notebook's NpyZstStore already reads `<sensor>/<key>.npy.zst` entries
    straight out of zip parts (that is what the Kaggle builder emitted);
  * the payload is already zstd-compressed, so ZIP_STORED costs no space and
    keeps the upload to the size of the archive.
"""
from __future__ import annotations

import pathlib
import time
import zipfile

ROOT = pathlib.Path("data_20pct")
OUT = pathlib.Path("/Users/madhab/Code/land-cover-upload")
LIMIT = 4_300_000_000  # bytes per part; keeps every part under 4 GiB-ish
OUT.mkdir(parents=True, exist_ok=True)

t0 = time.time()
total_bytes = 0
parts = []

for sensor in ("s2", "s1"):
    files = sorted((ROOT / sensor).glob("*.npy.zst"))
    part, size, zf, n = 1, 0, None, 0
    for path in files:
        if zf is None:
            name = OUT / f"{sensor}_part{part:02d}.zip"
            zf = zipfile.ZipFile(name, "w", zipfile.ZIP_STORED, allowZip64=True)
            parts.append(name)
        zf.write(path, arcname=f"{sensor}/{path.name}")
        size += path.stat().st_size
        n += 1
        if n % 10000 == 0:
            print(f"  {sensor} part{part:02d}: {n:,} files, {size/1e9:.2f} GB, "
                  f"{total_bytes/1e9:.1f} GB total, {time.time()-t0:.0f}s", flush=True)
        if size >= LIMIT:
            zf.close()
            print(f"closed {name.name}: {n:,} files, {size/1e9:.2f} GB", flush=True)
            total_bytes += size
            part, size, zf, n = part + 1, 0, None, 0
    if zf is not None:
        zf.close()
        print(f"closed {name.name}: {n:,} files, {size/1e9:.2f} GB", flush=True)
        total_bytes += size

print(f"done: {len(parts)} parts, {total_bytes/1e9:.2f} GB in {time.time()-t0:.0f}s")
