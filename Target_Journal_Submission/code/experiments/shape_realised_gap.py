"""Realised class-conditional observation gap of the A13 scenarios (PREREGISTRATION A13; descriptive).

For every C-series dataset, the injected *training* table of seed 11 is rebuilt exactly as the runner does (same split, same generator stream)
and the mean and the maximum over variables of |r_j(y=1) - r_j(y=0)| and the overall missing rate are reported per scenario, for the
A11 scenarios SC3 / SC0, the A12 sweep scenarios and the A13 scenarios.  Used to report what SP3 / CV3 / NC3 actually inject.
Usage:  python experiments/shape_realised_gap.py   -> supplementary/shape_realised_gap.csv
"""
from __future__ import annotations

import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import tabular                                         # noqa: E402
from src.preprocessing.masking import inject                         # noqa: E402
from src.training.runner_tabular import _strat_split                 # noqa: E402
from src.utils import data_root, load_config, out_dir                # noqa: E402


def main():
    cfg = load_config(None, "full"); root = data_root(cfg); seed = 11
    recs = tabular.select_openml_tasks(root, cfg)[: cfg["data"]["controlled"]["n_datasets"]]
    scen = {}; scen.update({k: v for k, v in cfg["controlled_scenarios"].items() if k in ("SC0", "SC3")}); scen.update(cfg["sweep"]["scenarios"]); scen.update(cfg["shape"]["scenarios"])
    rows = []
    for rec in recs:
        raw = tabular.load_openml(root, rec, cfg["data"]["controlled"]["max_rows"]); tr, va, te = _strat_split(raw.y, cfg["data"]["tabular_split"], seed)
        T = raw.take_rows(tr)
        for name, sc in scen.items():
            rng = np.random.default_rng([seed, rec["id"], zlib.crc32(name.encode()) % 10_000]); X = inject(T.X, T.y, T.groups, rng, sc["train"])
            obs = ~np.isnan(X); pos = T.y == 1; gap = np.abs(obs[pos].mean(0) - obs[~pos].mean(0))
            rows.append({"dataset": rec["name"], "scenario": name, "mean_gap": float(gap.mean()), "max_gap": float(gap.max()), "missing_rate": float(1 - obs.mean()), "n_vars": int(X.shape[1])})
    d = pd.DataFrame(rows); d.to_csv(ROOT.parent / "supplementary" / "shape_realised_gap.csv", index=False)
    print(d.groupby("scenario")[["mean_gap", "max_gap", "missing_rate"]].mean().round(3))


if __name__ == "__main__":
    main()
