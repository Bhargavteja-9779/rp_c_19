"""Shared utilities: configuration, seeding, device detection, paths, timing."""
from __future__ import annotations

import json
import os
import random
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import yaml

CODE_ROOT = Path(__file__).resolve().parents[1]          # .../code
PKG_ROOT = CODE_ROOT.parent                               # .../Target_Journal_Submission
REPO_ROOT = PKG_ROOT.parent                               # repository root (holds data_raw/)


def load_config(path: str | Path | None = None, mode: str | None = None) -> dict:
    """Load YAML config; if *mode* is given ('quick' | 'full') merge that block over the defaults."""
    path = Path(path) if path else CODE_ROOT / "config" / "default.yaml"
    with open(path) as fh:
        cfg = yaml.safe_load(fh)
    if mode:
        block = cfg.get("modes", {}).get(mode, {})
        cfg = deep_update(cfg, block)
        if "controlled_scenarios" in block:               # replace, do not merge, the scenario list
            cfg["controlled_scenarios"] = block["controlled_scenarios"]
        cfg["mode"] = mode
    return cfg


def deep_update(base: dict, upd: dict) -> dict:
    out = dict(base)
    for k, v in upd.items():
        out[k] = deep_update(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def data_root(cfg: dict) -> Path:
    p = Path(cfg["paths"]["data_raw"])
    return p if p.is_absolute() else (REPO_ROOT / p)


def out_dir(cfg: dict, name: str) -> Path:
    base = Path(cfg["paths"].get("out_root") or PKG_ROOT)
    if cfg.get("mode") == "quick":
        base = base / "results_quick"                      # never overwrite full-mode artefacts
        d = base / name
    else:
        d = base / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def set_seed(seed: int) -> np.random.Generator:
    """Seed python / numpy (and torch when present); return a numpy Generator for explicit use."""
    random.seed(seed)
    np.random.seed(seed % (2**32 - 1))
    try:
        import torch
        torch.manual_seed(seed)
    except Exception:
        pass
    return np.random.default_rng(seed)


def get_device() -> str:
    """Return 'cuda', 'mps' or 'cpu' (torch is optional; only the MLP baseline uses it)."""
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"


@contextmanager
def timer():
    t = {"s": 0.0}
    t0 = time.perf_counter()
    try:
        yield t
    finally:
        t["s"] = time.perf_counter() - t0


def n_threads(cfg: dict) -> int:
    return int(cfg.get("compute", {}).get("n_jobs", max(1, (os.cpu_count() or 1))))


def write_json(obj, path: str | Path):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def sha1_of(path: str | Path) -> str:
    import hashlib
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
