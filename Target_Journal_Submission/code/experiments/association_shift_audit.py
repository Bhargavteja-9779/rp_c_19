"""Descriptive association-shift audit (PREREGISTRATION A11, secondary / descriptive; no verdict attached).

For every natural source -> target pair of N1 (hospital systems), N2 (heart-disease sites) and N3 (air-quality stations) it measures
  rate_shift     mean_j |r_target,j - r_source,j|            how much the per-variable observation rate moved
  source_assoc   mean_j |r_source,j(y=1) - r_source,j(y=0)|   how strongly *whether a variable was measured* is tied to the label in the source
  assoc_shift    mean_j |gap_target,j - gap_source,j|, gap = r(y=1) - r(y=0), over variables observed in both tables
                                                           how much that class-conditional presence pattern changed between source and target
and relates them to realised stage-1 outcomes (seed-averaged GB-native degradation; cross-site AUROC of GB-presence minus GB-native).
assoc_shift uses TARGET LABELS: it explains why presence transfers or not, it is not a deployable diagnostic.
Usage:  python experiments/association_shift_audit.py   -> supplementary/association_shift_audit.csv + .json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import tabular                                    # noqa: E402
from src.data.sepsis import load_sepsis_site                    # noqa: E402
from src.utils import data_root, load_config, out_dir           # noqa: E402


def rates(raw):
    obs = ~np.isnan(raw.X); pos = raw.y == 1
    r = obs.mean(0)
    r1 = obs[pos].mean(0) if pos.any() else np.zeros(obs.shape[1]); r0 = obs[~pos].mean(0) if (~pos).any() else np.zeros(obs.shape[1])
    return r, r1 - r0


def pair_stats(S, T):
    rs, gs = rates(S); rt, gt = rates(T); both = (rs > 0) & (rt > 0)
    return {"rate_shift": float(np.abs(rt - rs).mean()), "source_assoc": float(np.abs(gs).mean()),
            "assoc_shift": float(np.abs(gt - gs)[both].mean()) if both.any() else np.nan, "n_vars_both": int(both.sum())}


def main():
    cfg = load_config(None, "full"); root = data_root(cfg); odir = out_dir(cfg, "results"); rows = []
    sites = {s: load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays")) for s in "AB"}
    for a, b in (("A", "B"), ("B", "A")):
        rows.append({"testbed": "N1", "setting": f"{a}->{b}", **pair_stats(sites[a], sites[b])})
    heart = tabular.load_heart(root)
    for a in heart:
        for b in heart:
            if a != b:
                rows.append({"testbed": "N2", "setting": f"{a}->{b}", **pair_stats(heart[a], heart[b])})
    air = tabular.load_air(root, cfg); sp = {s: tabular.split_air(air[s], cfg) for s in sorted(air)}
    for a in sp:
        for b in sp:
            if a != b:
                rows.append({"testbed": "N3", "setting": f"{a}->{b}", **pair_stats(sp[a][0], sp[b][2])})
    A = pd.DataFrame(rows)
    out = []
    for tb in ("N1", "N2", "N3"):
        m = pd.read_csv(odir / f"raw_results_{tb}_main.csv"); m = m[m.method.isin(["GB-native", "GB-presence"])]
        w = m.groupby(["setting", "method"])[["auroc_cross", "degradation"]].mean().unstack("method")
        r = pd.DataFrame({"setting": w.index, "native_degradation": w[("degradation", "GB-native")].to_numpy(), "native_cross": w[("auroc_cross", "GB-native")].to_numpy(),
                          "presence_gain": (w[("auroc_cross", "GB-presence")] - w[("auroc_cross", "GB-native")]).to_numpy()})
        r["testbed"] = tb; out.append(r)
    A = A.merge(pd.concat(out), on=["testbed", "setting"], how="left")
    sup = ROOT.parent / "supplementary"; sup.mkdir(exist_ok=True); A.to_csv(sup / "association_shift_audit.csv", index=False)
    summ = {"by_testbed_mean": A.groupby("testbed")[["rate_shift", "source_assoc", "assoc_shift", "native_degradation", "presence_gain"]].mean().to_dict("index"), "spearman": {}}
    for tb in ("N2", "N3"):
        g = A[A.testbed == tb].dropna(subset=["assoc_shift", "presence_gain"])
        for x, y in (("assoc_shift", "presence_gain"), ("rate_shift", "native_degradation"), ("assoc_shift", "native_degradation"), ("source_assoc", "presence_gain")):
            rho, p = stats.spearmanr(g[x], g[y]); summ["spearman"][f"{tb}|{x}|{y}"] = {"rho": float(rho), "p": float(p), "n": int(len(g))}
    json.dump(summ, open(sup / "association_shift_audit.json", "w"), indent=1)
    print(A[A.testbed == "N1"].round(4).to_string()); print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
