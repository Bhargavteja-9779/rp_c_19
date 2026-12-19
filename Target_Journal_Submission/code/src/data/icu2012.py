"""PhysioNet/Computing in Cardiology Challenge 2012 (N4): 12,000 adult ICU stays, in-hospital death, one site per care-unit type.

Sets A, B and C (open access, 4,000 stays each; the outcomes of set C are published in `Outcomes-c.txt`) are read directly from the
downloaded archives (nothing is extracted to disk).  Each stay is one text file with lines `time,parameter,value`.
Per stay and variable the feature is the mean of all measurements in the first 48 h, NaN if the variable was never measured.
The challenge uses -1 as its marker for a missing value; a value of exactly -1 is treated as not measured.
Sites (PREREGISTRATION A21): the four ICU types recorded in the descriptors.  The unit type is the site identifier and is never a feature.
"""
from __future__ import annotations

import re
import tarfile
import zipfile
from pathlib import Path

import numpy as np

from .raw_table import RawTable

BASE = "https://physionet.org/files/challenge-2012/1.0.0/"
FILES = ["set-a.zip", "set-b.zip", "set-c.tar.gz", "Outcomes-a.txt", "Outcomes-b.txt", "Outcomes-c.txt"]
UNITS = {1: "CCU", 2: "CSRU", 3: "MICU", 4: "SICU"}               # coronary care, cardiac-surgery recovery, medical, surgical
SERIES = ["Albumin", "ALP", "ALT", "AST", "Bilirubin", "BUN", "Cholesterol", "Creatinine", "DiasABP", "FiO2", "GCS", "Glucose", "HCO3", "HCT",
          "HR", "K", "Lactate", "MAP", "MechVent", "Mg", "NIDiasABP", "NIMAP", "NISysABP", "Na", "PaCO2", "PaO2", "Platelets", "RespRate", "SaO2",
          "SysABP", "Temp", "TroponinI", "TroponinT", "Urine", "WBC", "Weight", "pH"]
VAR_NAMES = SERIES + ["Height"]
STATIC_NAMES = ["Age", "Gender"]
MISSING = -1.0


def parse_record(text: str) -> dict:
    """One stay: {'id', 'icu', 'static': [Age, Gender], 'x': feature vector in VAR_NAMES order (float32, NaN = never measured)}."""
    sums: dict[str, float] = {}; cnt: dict[str, int] = {}; desc: dict[str, float] = {}
    for line in text.split("\n")[1:]:
        t = line.strip().split(",")
        if len(t) != 3 or not t[1]:
            continue
        try:
            v = float(t[2])
        except ValueError:
            continue
        p = t[1]
        if p in ("RecordID", "Age", "Gender", "Height", "ICUType") and t[0] == "00:00":
            desc[p] = v
        if p == "Height" or p == "ICUType" or p in ("RecordID", "Age", "Gender"):
            continue
        if v == MISSING or np.isnan(v):
            continue
        sums[p] = sums.get(p, 0.0) + v; cnt[p] = cnt.get(p, 0) + 1
    x = np.full(len(VAR_NAMES), np.nan, np.float32)
    for i, p in enumerate(SERIES):
        if cnt.get(p):
            x[i] = sums[p] / cnt[p]
    h = desc.get("Height", MISSING)
    if h != MISSING and not np.isnan(h) and h > 0:
        x[-1] = h
    age = desc.get("Age", MISSING); sex = desc.get("Gender", MISSING)
    static = np.array([np.nan if age == MISSING else age, np.nan if sex == MISSING else sex], np.float32)
    return {"id": int(desc["RecordID"]), "icu": int(desc["ICUType"]), "static": static, "x": x}


def _records(root: Path):
    for nm in ("set-a.zip", "set-b.zip"):
        with zipfile.ZipFile(root / nm) as z:
            for n in sorted(z.namelist()):
                if n.endswith(".txt"):
                    yield parse_record(z.read(n).decode("utf-8", "replace"))
    with tarfile.open(root / "set-c.tar.gz") as tf:
        for m in sorted(tf.getmembers(), key=lambda m: m.name):
            if m.isfile() and m.name.endswith(".txt"):
                yield parse_record(tf.extractfile(m).read().decode("utf-8", "replace"))


def _outcomes(root: Path) -> dict[int, int]:
    out = {}
    for s in "abc":
        for line in (root / f"Outcomes-{s}.txt").read_text().split("\n")[1:]:
            p = line.strip().split(",")
            if len(p) >= 6 and p[0]:
                out[int(p[0])] = int(p[5])
    return out


def build_table(recs: list[dict], outcomes: dict[int, int]) -> dict[str, RawTable]:
    """Group stays by ICU type (one RawTable per unit type, rows ordered by record id)."""
    recs = sorted(recs, key=lambda r: r["id"]); out = {}
    for code, name in UNITS.items():
        r = [q for q in recs if q["icu"] == code and q["id"] in outcomes]
        if not r:
            continue
        out[name] = RawTable(X=np.vstack([q["x"] for q in r]), y=np.array([outcomes[q["id"]] for q in r], np.int8),
                             groups=np.arange(len(r), dtype=np.int64), static=np.vstack([q["static"] for q in r]),
                             var_names=list(VAR_NAMES), static_names=list(STATIC_NAMES), sequential=False)
    return out


def load_icu(root: Path) -> dict[str, RawTable]:
    d = root / "physionet2012"
    cache = d / "icu_table_v1.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=False)
        return {n: RawTable(X=z[f"{n}_X"], y=z[f"{n}_y"], groups=np.arange(len(z[f"{n}_y"]), dtype=np.int64), static=z[f"{n}_s"],
                            var_names=list(VAR_NAMES), static_names=list(STATIC_NAMES), sequential=False) for n in UNITS.values()}
    tab = build_table(list(_records(d)), _outcomes(d))
    np.savez_compressed(cache, **{f"{n}_{k}": v for n, t in tab.items() for k, v in (("X", t.X), ("y", t.y), ("s", t.static))})
    return tab
