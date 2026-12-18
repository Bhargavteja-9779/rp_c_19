#!/usr/bin/env python3
"""Power and false-alarm curves of the habit screen (A17), post hoc and descriptive (review round 18; no model is fitted).

Synthetic presence data only: S source sites, d variables, n rows per site, positive-class share pi.  Half of the variables have a stable
presence gap g = 0.3 at every site; the other half are habits with gap +m or -m at each site (both signs present among the sites).  For every
(m, n) cell the screen of src.preprocessing.masking.habit_screen is run on `reps` replications; we report the share of habit variables flagged
(sensitivity), the share of stable variables flagged (false flags) and, with no habit at all (m = 0), the share of variables flagged.
Writes ../supplementary/screen_power.csv.  Usage: python experiments/screen_power.py [--reps 100]"""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
from src.preprocessing.masking import habit_screen          # noqa: E402


def one(rng, S, d, n, pi, m, stable_gap=0.3, base=0.25):
    y = (rng.random(S * n) < pi).astype(int); site = np.repeat(np.arange(S), n)
    gaps = np.zeros((S, d)); stable = np.zeros(d, bool); stable[: d // 2] = True; gaps[:, stable] = stable_gap
    sg = rng.choice([-1.0, 1.0], size=(S, d // 2))
    for j in np.nonzero(np.abs(sg.sum(0)) == S)[0]: sg[rng.integers(S), j] *= -1.0
    gaps[:, ~stable] = m * sg
    g = gaps[site]; p_obs = np.where(y[:, None] == 1, 1 - base + g / 2, 1 - base - g / 2).clip(0.02, 0.98)
    X = np.where(rng.random((S * n, d)) < p_obs, 1.0, np.nan)
    r = habit_screen(X, y, site, S)
    return r["flagged"][~stable].mean() if m > 0 else np.nan, r["flagged"][stable].mean(), r["flagged"].mean()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=100); a = ap.parse_args()
    rng = np.random.default_rng(2026); rows = []
    for pi in (0.3, 0.05):
        for n in (150, 400, 1000, 3000):
            for m in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
                res = np.array([one(rng, 3, 20, n, pi, m) for _ in range(a.reps)])
                rows.append({"positive_share": pi, "rows_per_site": n, "habit_gap": m, "sensitivity": np.nanmean(res[:, 0]) if m > 0 else np.nan,
                             "false_flag_share_stable": res[:, 1].mean(), "share_flagged_all": res[:, 2].mean(), "reps": a.reps})
    df = pd.DataFrame(rows); out = ROOT / "supplementary" / "screen_power.csv"; df.to_csv(out, index=False); print(df.round(3).to_string(index=False)); print("wrote", out)
    piv = df[df.habit_gap > 0].pivot_table(index=["positive_share", "rows_per_site"], columns="habit_gap", values="sensitivity").round(2)
    piv.columns = [f"habit gap {c:.2f}" for c in piv.columns]
    nul = df[df.habit_gap == 0].set_index(["positive_share", "rows_per_site"]).share_flagged_all.round(3).rename("share flagged, no habit")
    tab = piv.join(nul).reset_index().rename(columns={"positive_share": "positive share", "rows_per_site": "rows per site"})
    tdir = ROOT / "tables"; tdir.mkdir(exist_ok=True); tab.to_csv(tdir / "table34_screen_power.csv", index=False); print("wrote", tdir / "table34_screen_power.csv")


if __name__ == "__main__":
    main()
