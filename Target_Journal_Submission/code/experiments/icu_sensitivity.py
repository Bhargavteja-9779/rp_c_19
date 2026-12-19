#!/usr/bin/env python3
"""Post hoc sensitivity of the N4 result to the LightGBM setting (PREREGISTRATION A22; descriptive, no hypothesis, no verdict changes).

N4 is re-run with two alternative LightGBM settings fixed in A22 before this script was run: (a) minimum child samples 20 (the small-data
setting used for N2 and C) and (b) 15 leaves, learning rate 0.1, at most 300 trees.  Methods: MS-native, MS-CPM-pure, MS-ABM-site-pure; four targets, five seeds.
Writes ../supplementary/icu_sensitivity.csv and ../tables/table37_icu_sensitivity.csv.  Usage: python experiments/icu_sensitivity.py"""
import copy, multiprocessing as mp, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
from src.data import icu2012                                 # noqa: E402
from src.training.multisite import _icu_task                  # noqa: E402
from src.utils import data_root, load_config                   # noqa: E402

SETTINGS = {"default (reference)": {}, "minimum child samples 20": {"min_child_samples": 20}, "15 leaves, learning rate 0.1, 300 trees": {"num_leaves": 15, "learning_rate": 0.1, "n_estimators": 300}}
METHODS = ["MS-native", "MS-CPM-pure", "MS-ABM-site-pure"]


def main():
    cfg = load_config(mode="full"); units = list(icu2012.load_icu(data_root(cfg))); rows = []
    for name, upd in SETTINGS.items():
        c = copy.deepcopy(cfg); c["models"]["lgb"].update(upd)
        with ProcessPoolExecutor(cfg["compute"]["proc_pool"], mp_context=mp.get_context("spawn")) as ex:
            for res in ex.map(_icu_task, [(c, t, s, METHODS) for t in units for s in cfg["seeds"]]):
                for r in res: rows.append({"setting": name, "target": r["target"], "seed": r["seed"], "method": r["method"], "auroc_cross": r["auroc_cross"], "n_flagged": r["n_flagged"]})
        print("done", name, flush=True)
    df = pd.DataFrame(rows); df.to_csv(ROOT / "supplementary" / "icu_sensitivity.csv", index=False)
    out = []
    for name in SETTINGS:
        W = df[df.setting == name].groupby(["target", "method"]).auroc_cross.mean().unstack("method")
        d1 = (W["MS-CPM-pure"] - W["MS-native"]).to_numpy(); d2 = (W["MS-CPM-pure"] - W["MS-ABM-site-pure"]).to_numpy()
        out.append({"LightGBM setting": name, "native": f"{W['MS-native'].mean():.4f}", "CPM-pure": f"{W['MS-CPM-pure'].mean():.4f}", "ABM-site-pure": f"{W['MS-ABM-site-pure'].mean():.4f}",
                    "CPM-pure − native": f"{d1.mean():+.4f}", "Targets below native": f"{int((d1 < 0).sum())}/4", "CPM-pure − ABM-site-pure": f"{d2.mean():+.4f}", "Targets above ABM-site-pure": f"{int((d2 > 0).sum())}/4"})
    pd.DataFrame(out).to_csv(ROOT / "tables" / "table37_icu_sensitivity.csv", index=False); print(pd.DataFrame(out).to_string())


if __name__ == "__main__":
    main()
