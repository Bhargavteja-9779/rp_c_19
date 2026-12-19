#!/usr/bin/env python3
"""Descriptive presence-gap table of the PhysioNet/CinC 2012 ICU data (N4; PREREGISTRATION A21; no model is fitted, no hypothesis).

For each of the 38 variables and each of the four ICU types: the observed share among survivors and among deaths and the observation gap
(deaths minus survivors).  The heterogeneity of the four gaps across unit types is tested with the same Cochran Q as the habit screen
(src.preprocessing.masking.habit_screen with S = 4, all rows, Benjamini-Hochberg q = 0.05).  This describes the data and is not a fit of any method.
Writes ../supplementary/icu_presence_gaps.csv.  Usage: python experiments/icu_presence_gaps.py"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
from src.data import icu2012                              # noqa: E402
from src.preprocessing.masking import habit_screen        # noqa: E402
from src.utils import data_root, load_config               # noqa: E402


def main():
    cfg = load_config(); tab = icu2012.load_icu(data_root(cfg)); units = list(tab)
    X = np.vstack([tab[u].X for u in units]); y = np.concatenate([tab[u].y for u in units])
    site = np.concatenate([np.full(len(tab[u]), i) for i, u in enumerate(units)])
    sc = habit_screen(X, y, site, len(units), q=cfg["stage4"]["bh_q"], z=cfg["stage4"]["z"], min_class=cfg["stage4"]["min_class"])
    rows = []
    for j, v in enumerate(icu2012.VAR_NAMES):
        r = {"variable": v, "overall_observed_share": float((~np.isnan(X[:, j])).mean()), "cochran_p": float(sc["p"][j]), "flagged_as_habit_all_rows": bool(sc["flagged"][j])}
        for s, u in enumerate(units):
            m = site == s
            r[f"{u}_obs_survivors"] = float((~np.isnan(X[m & (y == 0), j])).mean()); r[f"{u}_obs_deaths"] = float((~np.isnan(X[m & (y == 1), j])).mean())
            r[f"{u}_gap"] = float(sc["g"][s, j])
        gs = [r[f"{u}_gap"] for u in units]; r["gap_min"], r["gap_max"] = min(gs), max(gs)
        rows.append(r)
    df = pd.DataFrame(rows).sort_values("cochran_p"); out = ROOT / "supplementary" / "icu_presence_gaps.csv"; df.to_csv(out, index=False)
    top = df.head(12).copy(); tb = pd.DataFrame({"Variable": top.variable, "Observed overall": top.overall_observed_share.map(lambda v: f"{v:.2f}")})
    for u in units: tb[f"Gap {u}"] = top[f"{u}_gap"].map(lambda v: f"{v:+.2f}")
    tb["Heterogeneity p"] = top.cochran_p.map(lambda v: "< 0.0001" if v < 1e-4 else f"{v:.4f}")
    (ROOT / "tables").mkdir(exist_ok=True); tb.to_csv(ROOT / "tables" / "table36_icu_presence_gaps.csv", index=False)
    print(f"wrote {out}: {int(df.flagged_as_habit_all_rows.sum())} of {len(df)} variables flagged on all rows")


if __name__ == "__main__":
    main()
