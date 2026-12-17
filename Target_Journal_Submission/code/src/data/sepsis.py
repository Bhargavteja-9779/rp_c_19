"""PhysioNet/CinC 2019 sepsis challenge (training sets A and B) -> RawTable.

Cohort definition used throughout the study ("early-warning cohort"):
  * one row per ICU-hour; 34 raw time-varying measurements (8 vitals + 26 laboratory values);
  * rows AFTER sepsis onset are dropped: for a septic stay we keep every row with ICULOS <= t1 + 6 where t1 is the
    first hour with SepsisLabel = 1 (the challenge label is raised 6 h *before* clinical onset, so the retained
    positive rows are the 7 hours t_onset-6 ... t_onset).  Non-septic stays keep all rows.
    This removes the trivial "label stays 1 forever" rows that otherwise dominate row-level AUROC.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from .raw_table import RawTable

VARS = ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp", "EtCO2", "BaseExcess", "HCO3", "FiO2", "pH", "PaCO2",
        "SaO2", "AST", "BUN", "Alkalinephos", "Calcium", "Chloride", "Creatinine", "Bilirubin_direct", "Glucose",
        "Lactate", "Magnesium", "Phosphate", "Potassium", "Bilirubin_total", "TroponinI", "Hct", "Hgb", "PTT", "WBC",
        "Fibrinogen", "Platelets"]
VITALS = VARS[:8]
STATIC = ["Age", "Gender", "Unit1", "Unit2", "HospAdmTime"]
HORIZON_AFTER_FIRST_POS = 6


def _read_one(path: str):
    df = pd.read_csv(path, sep="|", engine="c")
    y = df["SepsisLabel"].to_numpy(np.int8)
    n = len(df)
    if y.any():
        t1 = int(np.argmax(y == 1))                       # row index of the first positive hour
        n = min(n, t1 + HORIZON_AFTER_FIRST_POS + 1)
    df = df.iloc[:n]
    return (df[VARS].to_numpy(np.float32), df[STATIC].to_numpy(np.float32),
            df["ICULOS"].to_numpy(np.float32), df["SepsisLabel"].to_numpy(np.int8))


def _cache_path(root: Path, site: str) -> Path:
    c = root / "cache"
    c.mkdir(parents=True, exist_ok=True)
    return c / f"sepsis_{site}.npz"


def load_sepsis_site(data_root: Path, site: str, n_stays: int | None = None, workers: int = 4) -> RawTable:
    """Load one hospital system ('A' or 'B').  *n_stays* truncates to the first n stays (quick mode)."""
    cache = _cache_path(data_root, site)
    if cache.exists():
        z = np.load(cache)
        X, S, T, y, g = z["X"], z["S"], z["T"], z["y"], z["g"]
    else:
        files = sorted((data_root / "sepsis_raw" / f"set{site}").glob("*.psv"))
        if not files:
            raise FileNotFoundError(f"no sepsis files in {data_root / 'sepsis_raw'}; run scripts/download_data.py")
        with ProcessPoolExecutor(workers) as ex:
            parts = list(ex.map(_read_one, [str(f) for f in files], chunksize=200))
        X = np.concatenate([p[0] for p in parts]); S = np.concatenate([p[1] for p in parts])
        T = np.concatenate([p[2] for p in parts]); y = np.concatenate([p[3] for p in parts])
        g = np.concatenate([np.full(len(p[3]), i, np.int64) for i, p in enumerate(parts)])
        np.savez_compressed(cache, X=X, S=S, T=T, y=y, g=g)
    if n_stays:
        m = g < n_stays
        X, S, T, y, g = X[m], S[m], T[m], y[m], g[m]
    # make group ids globally unique per site (offset) so tables from A and B never collide
    off = 0 if site == "A" else 10_000_000
    return RawTable(X=X, y=y, groups=g + off, static=S, time=T, var_names=list(VARS), static_names=list(STATIC),
                    sequential=True)


def site_summary(rt: RawTable) -> dict:
    n_stays = len(np.unique(rt.groups))
    stay_pos = len(np.unique(rt.groups[rt.y == 1]))
    return {"stays": int(n_stays), "septic_stays": int(stay_pos), "rows": int(len(rt)), "pos_rows": int(rt.y.sum()),
            "row_prevalence": float(rt.y.mean()),
            "mean_observed_rate": float(np.mean(~np.isnan(rt.X))),
            "static_missing": {n: float(np.isnan(rt.static[:, i]).mean()) for i, n in enumerate(rt.static_names)}}
