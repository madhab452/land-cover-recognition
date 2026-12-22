"""Save a few test patches as small .npz files for the demo (run once, needs data_20pct/).

Each file holds: optical (10 x 120 x 120, raw digital numbers), radar (2 x 120 x 120, dB),
labels (text), country.
Run:  python frontend/make_samples.py --data data_20pct --n 10
"""
import argparse
import io
from pathlib import Path

import numpy as np
import pandas as pd
import zstandard

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data_20pct")
ap.add_argument("--n", type=int, default=10)
ap.add_argument("--out", default="frontend/samples")
args = ap.parse_args()

data, out = Path(args.data), Path(args.out)
out.mkdir(parents=True, exist_ok=True)
df = pd.read_parquet(data / "metadata.parquet")
df = df[df["split"] == "test"].sample(args.n, random_state=7)
dctx = zstandard.ZstdDecompressor()


def read(path):
    return np.load(io.BytesIO(dctx.decompress(path.read_bytes())), allow_pickle=False)


for i, row in enumerate(df.itertuples()):
    optical = read(data / "s2" / f"{row.patch_id}.npy.zst")
    radar = read(data / "s1" / f"{row.s1_name}.npy.zst")
    np.savez_compressed(
        out / f"sample_{i:02d}.npz",
        optical=optical, radar=radar,
        labels=np.array(list(row.labels)), country=row.country,
    )
    print(f"sample_{i:02d}: {row.country}: {', '.join(row.labels)}")
