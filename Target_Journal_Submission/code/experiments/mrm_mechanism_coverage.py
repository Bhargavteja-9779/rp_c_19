"""Descriptive diagnostic (PREREGISTRATION A9): which masking mechanisms did the K = 3 independent draws of GB-MRM
(and of the reduced mixtures used in the ablation) actually realise for every N1 (direction, seed)?

The stream of the training-augmentation RNG is replayed exactly as `models.methods._stack_training` consumes it
(mask draw + negative sub-sample draw per copy); the masks themselves are discarded.
Usage:  python experiments/mrm_mechanism_coverage.py            -> supplementary/mrm_mechanism_coverage_N1.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.sepsis import load_sepsis_site                      # noqa: E402
from src.models.methods import MRM_MIX, _mix_without              # noqa: E402
from src.preprocessing.masking import mrm_drop, stratified_kinds  # noqa: E402
from src.training.runner_sepsis import split_groups               # noqa: E402
from src.utils import data_root, load_config                      # noqa: E402


def main():
    cfg = load_config(None, "full"); root = data_root(cfg)
    mixes = {"GB-MRM": MRM_MIX, "MRM-noMAR": _mix_without("mar"), "MRM-noMNAR": _mix_without("mnar"),
             "MRM-noBlock": _mix_without("block")}
    rows = []
    for src in "AB":
        S = load_sepsis_site(root, src, n_stays=cfg["data"].get("sepsis_n_stays"))
        for seed in cfg["seeds"]:
            rng = np.random.default_rng(seed)
            tr, _, _ = split_groups(S.groups, cfg["data"]["sepsis_split"], rng)
            tR = S.take_rows(np.nonzero(np.isin(S.groups, tr))[0]); n = len(tR.y)
            for name, mx in mixes.items():
                rg = np.random.default_rng(seed * 7919 + 13); kinds = []
                for _ in range(3):
                    _, k = mrm_drop(tR.X, tR.groups, rg, mx, 0.5, return_kind=True); kinds.append(k); rg.random(n)
                rows.append({"direction": f"{src}->{'B' if src == 'A' else 'A'}", "seed": seed, "method": name,
                             "kinds": "+".join(kinds), "n_distinct": len(set(kinds)),
                             "has_mar": "mar" in kinds, "has_mnar": "mnar" in kinds, "has_block": "block" in kinds})
            rg = np.random.default_rng(seed * 7919 + 13); kinds = stratified_kinds(rg, MRM_MIX, 3)
            rows.append({"direction": f"{src}->{'B' if src == 'A' else 'A'}", "seed": seed, "method": "MRM-strat",
                         "kinds": "+".join(kinds), "n_distinct": len(set(kinds)), "has_mar": "mar" in kinds,
                         "has_mnar": "mnar" in kinds, "has_block": "block" in kinds})
    df = pd.DataFrame(rows)
    out = ROOT.parent / "supplementary" / "mrm_mechanism_coverage_N1.csv"; out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    print(df.groupby("method")[["n_distinct", "has_mar", "has_mnar", "has_block"]].mean().round(2).to_string())
    print("wrote", out)


if __name__ == "__main__":
    main()
