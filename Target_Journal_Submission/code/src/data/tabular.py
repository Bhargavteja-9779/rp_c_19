"""Natural multi-site tabular testbeds (UCI heart disease, Beijing multi-site air quality) and the OpenML tasks used
for controlled missingness-shift injection."""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from .raw_table import RawTable

UCI_HEART = "https://archive.ics.uci.edu/static/public/45/heart+disease.zip"
UCI_AIR = "https://archive.ics.uci.edu/static/public/501/beijing+multi+site+air+quality+data.zip"
HEART_COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca",
              "thal", "num"]
HEART_SITES = {"cleveland": "processed.cleveland.data", "hungary": "processed.hungarian.data",
               "switzerland": "processed.switzerland.data", "va": "processed.va.data"}


def _download(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=300); r.raise_for_status()
    dest.write_bytes(r.content)
    return dest


# ------------------------------------------------------------------------------------------------ heart disease (N2)
def load_heart(root: Path) -> dict[str, RawTable]:
    zp = _download(UCI_HEART, root / "uci" / "heart_disease.zip")
    out = {}
    with zipfile.ZipFile(zp) as z:
        for site, fn in HEART_SITES.items():
            df = pd.read_csv(io.BytesIO(z.read(fn)), header=None, names=HEART_COLS, na_values=["?", "-9"])
            # chol == 0 and trestbps == 0 are physiologically impossible codes for 'not recorded' (Switzerland, VA)
            df.loc[df["chol"] == 0, "chol"] = np.nan
            df.loc[df["trestbps"] == 0, "trestbps"] = np.nan
            y = (df["num"].to_numpy() > 0).astype(np.int8)
            X = df.drop(columns="num").to_numpy(np.float32)
            out[site] = RawTable(X=X, y=y, groups=np.arange(len(df), dtype=np.int64),
                                 var_names=[c for c in HEART_COLS if c != "num"], sequential=False)
    return out


# ------------------------------------------------------------------------------------------------ air quality (N3)
_WD = {"N": 0, "NNE": 22.5, "NE": 45, "ENE": 67.5, "E": 90, "ESE": 112.5, "SE": 135, "SSE": 157.5, "S": 180,
       "SSW": 202.5, "SW": 225, "WSW": 247.5, "W": 270, "WNW": 292.5, "NW": 315, "NNW": 337.5}
POLL = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
WEATHER = ["TEMP", "PRES", "DEWP", "RAIN", "WSPM"]


def load_air(root: Path, cfg: dict) -> dict[str, dict]:
    """Per station: dict(raw=RawTable, time=DatetimeIndex) with the forecasting task built from the hourly record."""
    zp = _download(UCI_AIR, root / "uci" / "beijing_air.zip")
    h = cfg["data"]["air_quality"]["horizon_h"]; thr = cfg["data"]["air_quality"]["target_threshold"]
    stations = {}
    with zipfile.ZipFile(zp) as outer:
        inner_name = [n for n in outer.namelist() if n.endswith(".zip")][0]
        with zipfile.ZipFile(io.BytesIO(outer.read(inner_name))) as z:
            for n in sorted(z.namelist()):
                if not n.endswith(".csv"):
                    continue
                df = pd.read_csv(io.BytesIO(z.read(n)))
                st = df["station"].iloc[0]
                ts = pd.to_datetime(df[["year", "month", "day", "hour"]])
                df = df.assign(ts=ts).sort_values("ts").reset_index(drop=True)
                ang = np.deg2rad(df["wd"].map(_WD).astype(float))
                cur = df[POLL + WEATHER].copy(); cur["wd_sin"] = np.sin(ang); cur["wd_cos"] = np.cos(ang)
                lag3 = df[POLL].shift(3).add_suffix("_lag3"); lag6 = df[POLL].shift(6).add_suffix("_lag6")
                X = pd.concat([cur, lag3, lag6], axis=1)
                tgt = df["PM2.5"].shift(-h)
                hour = df["ts"].dt.hour.to_numpy(); mon = df["ts"].dt.month.to_numpy()
                static = np.stack([np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24),
                                   np.sin(2 * np.pi * mon / 12), np.cos(2 * np.pi * mon / 12)], 1).astype(np.float32)
                ok = tgt.notna().to_numpy()
                raw = RawTable(X=X.to_numpy(np.float32)[ok], y=(tgt.to_numpy()[ok] > thr).astype(np.int8),
                               groups=np.arange(ok.sum(), dtype=np.int64), static=static[ok],
                               var_names=list(X.columns), static_names=["hod_sin", "hod_cos", "moy_sin", "moy_cos"],
                               sequential=False)
                stations[st] = {"raw": raw, "ts": df["ts"].to_numpy()[ok]}
    return stations


def split_air(entry: dict, cfg: dict):
    a = cfg["data"]["air_quality"]; ts = pd.to_datetime(entry["ts"]); raw = entry["raw"]
    tr = np.nonzero(np.asarray(ts <= a["train_end"]))[0]
    va = np.nonzero(np.asarray((ts > a["train_end"]) & (ts <= a["val_end"])))[0]
    te = np.nonzero(np.asarray((ts >= a["test_start"]) & (ts <= a["test_end"])))[0]
    return raw.take_rows(tr), raw.take_rows(va), raw.take_rows(te)


# ------------------------------------------------------------------------------------------------ OpenML (C-series)
def select_openml_tasks(root: Path, cfg: dict, log=print, held_out: bool = False) -> list[dict]:
    """Deterministic, pre-registered selection rule (see config/default.yaml::data.controlled).  With held_out=True the eligible
    tasks AFTER the first n_datasets are returned (PREREGISTRATION A15: never fitted in stages 1-2); at most
    data.controlled.n_heldout of them."""
    c = cfg["data"]["controlled"]; cache = root / "openml" / "selection.json"
    if cache.exists():
        sel = json.loads(cache.read_text())
        if held_out:
            return sel[c["n_datasets"]: c["n_datasets"] + c.get("n_heldout", 9)]
        return sel[: c["n_datasets"]]
    cache.parent.mkdir(parents=True, exist_ok=True)
    ids = set()
    for sid in c["suite_ids"]:
        study = requests.get(f"https://www.openml.org/api/v1/json/study/{sid}", timeout=60).json()["study"]
        ids |= {int(i) for i in study["data"]["data_id"]}
    ids = sorted(ids); chosen, names = [], set(); audit = []
    for did in ids:
        try:
            q = requests.get(f"https://www.openml.org/api/v1/json/data/qualities/{did}", timeout=60).json()
            qd = {x["name"]: x["value"] for x in q["data_qualities"]["quality"]}
            meta = requests.get(f"https://www.openml.org/api/v1/json/data/{did}", timeout=60).json()["data_set_description"]
        except Exception as e:
            audit.append({"id": did, "skip": f"api error {e}"}); continue
        f = lambda k: float(qd.get(k, "nan"))
        rec = {"id": did, "name": meta["name"], "n": f("NumberOfInstances"), "d": f("NumberOfFeatures") - 1,
               "classes": f("NumberOfClasses"), "missing": f("NumberOfMissingValues"),
               "symbolic": f("NumberOfSymbolicFeatures"), "minority_pct": f("MinorityClassPercentage")}
        ok = (rec["classes"] == 2 and rec["n"] >= c["min_n"] and c["min_d"] <= rec["d"] <= c["max_d"]
              and rec["missing"] == 0 and rec["symbolic"] <= 1 and rec["minority_pct"] >= 100 * c["min_minority_share"]
              and meta["name"] not in names)
        rec["selected"] = bool(ok); audit.append(rec)
        if ok:
            chosen.append(rec); names.add(meta["name"])
    (root / "openml" / "selection_audit.json").write_text(json.dumps(audit, indent=1))
    cache.write_text(json.dumps(chosen, indent=1))
    log(f"OpenML selection: {len(chosen)} eligible of {len(ids)}")
    if held_out:
        return chosen[c["n_datasets"]: c["n_datasets"] + c.get("n_heldout", 9)]
    return chosen[: c["n_datasets"]]


def load_openml(root: Path, rec: dict, max_rows: int | None = None) -> RawTable:
    from sklearn.datasets import fetch_openml
    ds = fetch_openml(data_id=int(rec["id"]), as_frame=True, data_home=str(root / "openml" / "sk"), parser="auto")
    X = ds.data.apply(pd.to_numeric, errors="coerce").to_numpy(np.float32)
    keep = ~np.isnan(X).any(1)
    y_raw = ds.target.astype("category"); y = (y_raw.cat.codes.to_numpy() == (len(y_raw.cat.categories) - 1)).astype(np.int8)
    # make class 1 the minority class
    if y[keep].mean() > 0.5:
        y = 1 - y
    X, y = X[keep], y[keep]
    if max_rows and len(y) > max_rows:                      # seeded, stratified sub-sample (fixed across seeds/methods)
        from sklearn.model_selection import train_test_split
        idx, _ = train_test_split(np.arange(len(y)), train_size=max_rows, stratify=y, random_state=0)
        idx.sort(); X, y = X[idx], y[idx]
    return RawTable(X=X, y=y, groups=np.arange(len(y), dtype=np.int64),
                    var_names=[str(c) for c in ds.data.columns], sequential=False)
