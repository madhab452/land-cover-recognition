import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

IS_KAGGLE = Path("/kaggle").exists()


def _new_run_dir() -> Path:
    """Return a fresh artifacts folder for every run.

    Local  : artifacts-YYYY-MM-DD_HHMMSS, so a new run never overwrites a
             previous one (the name is bumped if that exact second is taken).
    Kaggle : /kaggle/working/artifacts, which is already fresh per kernel
             version (each version starts from an empty working directory).
    """
    if IS_KAGGLE:
        return Path("/kaggle/working/artifacts")
    base = Path("artifacts-" + datetime.now().strftime("%Y-%m-%d_%H%M%S"))
    candidate, n = base, 1
    while candidate.exists():
        candidate = Path(f"{base}-{n}")
        n += 1
    return candidate


@dataclass
class Config:
    data_root: Optional[str] = (
        "/kaggle/input/ben-v2-20pct-packed"
        if IS_KAGGLE
        else "/Users/madhab/Code/potsdam/jupiter/land-cover/data_20pct"
    )
    artifacts_dir: Path = field(default_factory=_new_run_dir)


CFG = Config()
print(f"artifacts_dir: {CFG.artifacts_dir}")
CFG.artifacts_dir.mkdir(parents=True, exist_ok=True)
