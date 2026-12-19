"""Print the live progress of a running subset build.

  python tools/progress.py                # one snapshot
  watch -n 5 python tools/progress.py     # refresh every 5 s

Reads ``<out>/status.json`` (written every ~5 s by build_subset_local.py) and
``<out>/progress.log``.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path


def human(seconds: float) -> str:
    seconds = max(0, int(seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{s:02d}s"


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "data_20pct")
    status_path = out / "status.json"
    if not status_path.exists():
        print(f"no {status_path} yet - build has not started")
        return 1
    st = json.loads(status_path.read_text())

    total = st.get("total") or 0
    done = st.get("done", 0)
    bar_width = 32
    filled = int(bar_width * done / total) if total else 0
    bar = "#" * filled + "-" * (bar_width - filled)

    packed_now = sum(p.stat().st_size for p in out.rglob("*.npy.zst"))
    files = sum(1 for _ in out.rglob("*.npy.zst"))

    print(f"{out}  [{bar}] {st.get('percent', 0):5.1f}%")
    print(
        f"values   {done:,}/{total:,}   files on disk {files:,}   "
        f"packed {packed_now / 1e9:.2f} GB"
    )
    print(
        f"rate     {st.get('values_per_min', 0):,.0f} values/min   "
        f"elapsed {human(st.get('elapsed_min', 0) * 60)}   "
        f"left ~{human(st.get('minutes_left', 0) * 60)}  (ETA {st.get('eta_clock', '?')})"
    )
    print(f"counts   {st.get('counts', {})}")
    age = time.time() - status_path.stat().st_mtime
    print(f"updated  {age:.0f}s ago" + ("  <- STALLED?" if age > 120 else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
