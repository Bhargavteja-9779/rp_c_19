"""Stage-4 analysis exactly as pre-registered in PREREGISTRATION.md amendments A17 and A18 (consensus-presence masking, CPM).

Inputs: `raw_results_MS_C_dev.csv`, `raw_results_MS_C_heldout.csv` (injected multi-site series, scenarios MH0-MH6),
`raw_results_MS_N2.csv`, `raw_results_MS_N3.csv` (natural leave-one-site-out).
H11, H11b, H12, H13 are confirmatory on the nine held-out tasks; H14 on the natural testbeds; the development rows are descriptive.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from ..utils import out_dir, write_json
from .analysis import BOOT_SEED

CPM, NAT, MCAR, ABM, ABMS, ORA = "MS-CPM", "MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-oracle"
CPMP, ABMSP = "MS-CPM-pure", "MS-ABM-site-pure"
MARGIN = 0.005
SCEN = ["MH0", "MH1", "MH2", "MH3", "MH4", "MH5", "MH6"]


def _load(cfg, name: str) -> pd.DataFrame:
    f = out_dir(cfg, "results") / name
    if not f.exists():
        return pd.DataFrame()
    df = pd.read_csv(f)
    return df.drop_duplicates(["setting", "seed", "method"], keep="first").reset_index(drop=True)


def _unit(df: pd.DataFrame, col="auroc_cross", by=("dataset", "scenario", "method")) -> pd.DataFrame:
    return df.groupby(list(by))[col].mean().unstack("method")


def _boot_mean(x: np.ndarray, B: int, seed: int):
    rng = np.random.default_rng(seed); bs = rng.integers(0, len(x), (B, len(x))); return np.percentile(x[bs].mean(1), [2.5, 97.5])


def paired(df: pd.DataFrame, a: str, b: str, scenario: str, B: int, seed: int, col="auroc_cross") -> dict:
    W = _unit(df[df.scenario == scenario], col)
    if not {a, b} <= set(W.columns):
        return {}
    w = W.xs(scenario, level="scenario") if "scenario" in W.index.names else W
    diff = (w[a] - w[b]).dropna().to_numpy()
    if len(diff) == 0:
        return {}
    ci = _boot_mean(diff, B, seed); p = float(stats.wilcoxon(diff).pvalue) if np.any(diff != 0) else 1.0
    return {"n_datasets": int(len(diff)), "mean_delta": float(diff.mean()), "median_delta": float(np.median(diff)), "ci_lo": float(ci[0]),
            "ci_hi": float(ci[1]), "wilcoxon_p": p, "n_favouring_first": int((diff > 0).sum())}


def scenario_means(df: pd.DataFrame) -> dict:
    out = {}
    for col in ("auroc_cross", "auroc_in"):
        u = df.groupby(["dataset", "scenario", "method"])[col].mean().reset_index()
        for sc, g in u.groupby("scenario"):
            out.setdefault(sc, {})[col] = {m: float(v) for m, v in g.groupby("method")[col].mean().items()}
    for sc, g in df[df.method == CPM].groupby("scenario"):
        out.setdefault(sc, {})["cpm_flagged_share"] = float((g.n_flagged / g.n_vars).mean())
    return out


def _holm_set(df, scen, others, B, seed) -> dict:
    res = {o: paired(df, CPM, o, scen, B, seed + i) for i, o in enumerate(others)}
    ok = [o for o in others if res[o]]
    if ok:
        for o, ph in zip(ok, multipletests([res[o]["wilcoxon_p"] for o in ok], method="holm")[1]):
            res[o]["p_holm"] = float(ph)
    res["supported"] = bool(len(ok) == len(others) and all(res[o]["ci_lo"] > 0 and res[o]["p_holm"] < 0.05 for o in others))
    return res


def h11(ho: pd.DataFrame, B: int) -> dict:
    return _holm_set(ho, "MH3", [NAT, ABM, ABMS], B, BOOT_SEED + 51)


def h11b(ho: pd.DataFrame, B: int) -> dict:
    return _holm_set(ho, "MH6", [NAT, ABM, ABMS], B, BOOT_SEED + 54)


def h12(ho: pd.DataFrame, B: int) -> dict:
    res = {sc: paired(ho, CPM, NAT, sc, B, BOOT_SEED + 57 + i) for i, sc in enumerate(["MH0", "MH1"])}
    res["supported"] = bool(all(res[s] and res[s]["ci_lo"] > -MARGIN for s in ("MH0", "MH1")))
    return res


def h15(ho: pd.DataFrame, B: int) -> dict:
    """A19: the pure (no extra MCAR drop) variants; cost (MH0, MH1) and benefit (MH6 vs native; MH3, MH6 vs MS-ABM-site-pure)."""
    if CPMP not in set(ho.method):
        return {}
    cost = {sc: paired(ho, CPMP, NAT, sc, B, BOOT_SEED + 100 + i) for i, sc in enumerate(["MH0", "MH1"])}
    ben = {"MH6_vs_native": paired(ho, CPMP, NAT, "MH6", B, BOOT_SEED + 102), "MH3_vs_abm_site_pure": paired(ho, CPMP, ABMSP, "MH3", B, BOOT_SEED + 103),
           "MH6_vs_abm_site_pure": paired(ho, CPMP, ABMSP, "MH6", B, BOOT_SEED + 104)}
    ok = [k for k in ben if ben[k]]
    if ok:
        for k, ph in zip(ok, multipletests([ben[k]["wilcoxon_p"] for k in ok], method="holm")[1]): ben[k]["p_holm"] = float(ph)
    a = bool(all(cost[s] and cost[s]["ci_lo"] > -MARGIN for s in cost)); b = bool(len(ok) == 3 and all(ben[k]["ci_lo"] > 0 and ben[k]["p_holm"] < 0.05 for k in ok))
    return {"cost": cost, "benefit": ben, "a_cost": a, "b_benefit": b, "supported": bool(a and b)}


def _share(df: pd.DataFrame, scen: str, col: str, B: int, seed: int) -> dict:
    d = df[(df.method == CPM) & (df.scenario == scen)]
    if col not in d or d[col].notna().sum() == 0:
        return {}
    u = d.groupby("dataset")[col].mean().dropna().to_numpy(); ci = _boot_mean(u, B, seed)
    return {"mean": float(u.mean()), "ci_lo": float(ci[0]), "ci_hi": float(ci[1]), "n_datasets": int(len(u))}


def h13(ho: pd.DataFrame, B: int) -> dict:
    res = {"MH3_sensitivity": _share(ho, "MH3", "habit_sensitivity", B, BOOT_SEED + 60),
           "MH3_false_flag_share": _share(ho, "MH3", "habit_false_flag_share", B, BOOT_SEED + 61),
           "MH6_sensitivity": _share(ho, "MH6", "habit_sensitivity", B, BOOT_SEED + 62),
           "MH6_false_flag_share": _share(ho, "MH6", "habit_false_flag_share", B, BOOT_SEED + 63),
           "MH5_sensitivity": _share(ho, "MH5", "habit_sensitivity", B, BOOT_SEED + 64),
           "MH0_flagged_share": _share(ho.assign(fs=ho.n_flagged / ho.n_vars), "MH0", "fs", B, BOOT_SEED + 65),
           "MH1_flagged_share": _share(ho.assign(fs=ho.n_flagged / ho.n_vars), "MH1", "fs", B, BOOT_SEED + 66),
           "MH4_flagged_share": _share(ho.assign(fs=ho.n_flagged / ho.n_vars), "MH4", "fs", B, BOOT_SEED + 67)}
    a, b, c = res["MH3_sensitivity"], res["MH0_flagged_share"], res["MH1_flagged_share"]
    res["a_sensitivity_lower_gt_0.8"] = bool(a and a["ci_lo"] > 0.8)
    res["b_null_flag_upper_le_0.10"] = bool(b and c and b["ci_hi"] <= 0.10 and c["ci_hi"] <= 0.10)
    res["supported"] = bool(res["a_sensitivity_lower_gt_0.8"] and res["b_null_flag_upper_le_0.10"])
    return res


def h14(nat: pd.DataFrame, B: int) -> dict:
    out = {}
    for tb, g in nat.groupby("testbed"):
        W = g.groupby(["target", "method"]).auroc_cross.mean().unstack("method").dropna()
        if not {CPM, NAT} <= set(W.columns):
            continue
        rec = {"n_targets": int(len(W))}
        for m in W.columns:
            rec[f"mean_{m}"] = float(W[m].mean())
        for other in (NAT, MCAR, ABM, ABMS):
            if other in W.columns:
                diff = (W[CPM] - W[other]).to_numpy(); ci = _boot_mean(diff, B, BOOT_SEED + 70)
                rec[f"cpm_minus_{other}"] = {"mean_delta": float(diff.mean()), "ci_lo": float(ci[0]), "ci_hi": float(ci[1]), "n_favouring_cpm": int((diff > 0).sum())}
        if CPMP in W.columns:
            for other in (NAT, ABMSP):
                if other in W.columns:
                    diff = (W[CPMP] - W[other]).to_numpy(); ci = _boot_mean(diff, B, BOOT_SEED + 71)
                    rec[f"cpm_pure_minus_{other}"] = {"mean_delta": float(diff.mean()), "ci_lo": float(ci[0]), "ci_hi": float(ci[1]), "n_favouring_cpm": int((diff > 0).sum())}
            rec["pure_non_inferior_to_native"] = bool(rec[f"cpm_pure_minus_{NAT}"]["ci_lo"] > -MARGIN)
        r = rec[f"cpm_minus_{NAT}"]; rec["non_inferior_to_native"] = bool(r["ci_lo"] > -MARGIN)
        ins = g.groupby(["target", "method"]).auroc_in.mean().unstack("method").dropna()
        rec["in_site_mean"] = {m: float(ins[m].mean()) for m in ins.columns}
        c = g[g.method == CPM]
        rec["flagged_share_mean"] = float((c.n_flagged / c.n_vars).mean()); rec["flagged_count_mean"] = float(c.n_flagged.mean())
        rec["share_fits_with_any_flag"] = float((c.n_flagged > 0).mean())
        names = str(c.var_names.iloc[0]).split("|") if "var_names" in c and len(c) else []
        freq = {}
        for s in c.flagged_vars.fillna(""):
            for i in [x for x in str(s).split("|") if x not in ("", "nan")]:
                freq[int(float(i))] = freq.get(int(float(i)), 0) + 1                   # a column with a single index per row is read back as float
        top = sorted(freq.items(), key=lambda kv: -kv[1])[:8]
        rec["top_flagged"] = [{"variable": names[i] if i < len(names) else str(i), "share_of_fits": v / len(c)} for i, v in top]
        out[tb] = rec
    out["supported"] = {tb: out[tb]["non_inferior_to_native"] for tb in out if tb in ("N2", "N3")}
    return out


def _boot_ci(x: np.ndarray, B: int, seed: int, level: float) -> tuple[float, float]:
    rng = np.random.default_rng(seed); bs = rng.integers(0, len(x), (B, len(x))); q = (100.0 - level) / 2.0
    lo, hi = np.percentile(x[bs].mean(1), [q, 100.0 - q]); return float(lo), float(hi)


def h16(n4: pd.DataFrame, B: int) -> dict:
    """PREREGISTRATION A21: the natural ICU testbed N4 (PhysioNet/CinC 2012; the four care-unit types are the sites; leave one unit type out).
    Unit = target unit type (mean over five seeds), percentile bootstrap over the four targets.
    H16a: CPM-pure is non-inferior to native handling (95 % lower bound > -0.005).
    H16b: CPM-pure beats native handling; H16c: CPM-pure beats site-wise ABM-pure.  b and c each need the lower bound of the 97.5 % interval
    (two superiority tests, Bonferroni) to exceed 0 AND all four targets to favour CPM-pure.  CPM (with the extra MCAR drop) is secondary."""
    if n4.empty:
        return {}
    W = n4.groupby(["target", "method"]).auroc_cross.mean().unstack("method").dropna()
    if not {CPMP, NAT, ABMSP} <= set(W.columns):
        return {}
    res = {"n_targets": int(len(W)), "targets": [str(i) for i in W.index], "mean_auroc": {m: float(W[m].mean()) for m in W.columns},
           "auroc_by_target": {str(i): {m: float(W.loc[i, m]) for m in W.columns} for i in W.index}}
    seeds = n4.groupby(["target", "seed", "method"]).auroc_cross.mean().unstack("method")
    for k, (a, b) in {"cpm_pure_minus_native": (CPMP, NAT), "cpm_pure_minus_abm_site_pure": (CPMP, ABMSP), "cpm_minus_native": (CPM, NAT),
                      "abm_site_pure_minus_native": (ABMSP, NAT), "abm_minus_native": (ABM, NAT), "mcar_minus_native": (MCAR, NAT), "cpm_pure_minus_cpm": (CPMP, CPM)}.items():
        if a not in W.columns or b not in W.columns:
            continue
        d = (W[a] - W[b]).to_numpy(); lo95, hi95 = _boot_ci(d, B, BOOT_SEED + 120, 95.0); lo975, hi975 = _boot_ci(d, B, BOOT_SEED + 121, 97.5)
        sd = (seeds[a] - seeds[b]).dropna()
        res[k] = {"mean_delta": float(d.mean()), "ci_lo": lo95, "ci_hi": hi95, "ci975_lo": lo975, "ci975_hi": hi975, "n_favouring_first": int((d > 0).sum()),
                  "by_target": {str(i): float(v) for i, v in zip(W.index, d)},
                  "seed_range_by_target": {str(i): [float(sd.xs(i, level="target").min()), float(sd.xs(i, level="target").max())] for i in W.index if i in sd.index.get_level_values("target")}}
    a = b = res["cpm_pure_minus_native"]; c = res["cpm_pure_minus_abm_site_pure"]
    res["H16a_non_inferior"] = bool(a["ci_lo"] > -MARGIN)
    res["H16b_superior_to_native"] = bool(b["ci975_lo"] > 0 and b["n_favouring_first"] == res["n_targets"])
    res["H16c_superior_to_abm_site_pure"] = bool(c["ci975_lo"] > 0 and c["n_favouring_first"] == res["n_targets"])
    res["supported"] = {"H16a": res["H16a_non_inferior"], "H16b": res["H16b_superior_to_native"], "H16c": res["H16c_superior_to_abm_site_pure"]}
    ins = n4.groupby(["target", "method"]).auroc_in.mean().unstack("method").dropna()
    res["in_site_mean"] = {m: float(ins[m].mean()) for m in ins.columns}
    cc = n4[n4.method == CPMP]
    res["flagged_share_mean"] = float((cc.n_flagged / cc.n_vars).mean()); res["share_fits_with_any_flag"] = float((cc.n_flagged > 0).mean())
    res["flagged_share_by_target"] = {str(t): float((g.n_flagged / g.n_vars).mean()) for t, g in cc.groupby("target")}
    return res


def expectations(dev: pd.DataFrame, ho: pd.DataFrame, nat: dict, B: int) -> dict:
    """The recorded expectations (i)-(viii) of A17/A18, evaluated on the held-out rows (and on the development rows for reference)."""
    out = {}
    for tag, df in (("heldout", ho), ("dev", dev)):
        if df.empty:
            continue
        P = lambda a, b, sc: (paired(df, a, b, sc, B, BOOT_SEED + 80) or {}).get("mean_delta", np.nan)
        e = {"i_MH1_abm_below_native": {"abm_minus_native": P(ABM, NAT, "MH1"), "abm_site_minus_native": P(ABMS, NAT, "MH1"), "cpm_minus_native": P(CPM, NAT, "MH1")},
             "ii_MH2_MH3": {"cpm_minus_native_MH2": P(CPM, NAT, "MH2"), "cpm_minus_native_MH3": P(CPM, NAT, "MH3"), "cpm_minus_abm_site_MH3": P(CPM, ABMS, "MH3"),
                            "cpm_minus_oracle_MH2": P(CPM, ORA, "MH2")},
             "iii_MH4": {"cpm_minus_native": P(CPM, NAT, "MH4"), "abm_minus_cpm": P(ABM, CPM, "MH4"), "abm_site_minus_cpm": P(ABMS, CPM, "MH4")},
             "vi_MH3_cpm_not_above_native": P(CPM, NAT, "MH3"),
             "vii_MH6": {"cpm_minus_native": P(CPM, NAT, "MH6"), "cpm_minus_abm_site": P(CPM, ABMS, "MH6")},
             "viii_MH4": {"cpm_minus_native": P(CPM, NAT, "MH4"), "abm_site_minus_cpm": P(ABMS, CPM, "MH4")}}
        e["checks"] = {"i": bool(e["i_MH1_abm_below_native"]["abm_minus_native"] < -0.005 and e["i_MH1_abm_below_native"]["abm_site_minus_native"] < -0.005
                                 and abs(e["i_MH1_abm_below_native"]["cpm_minus_native"]) <= 0.005),
                       "ii": bool(e["ii_MH2_MH3"]["cpm_minus_native_MH2"] > 0 and e["ii_MH2_MH3"]["cpm_minus_native_MH3"] > 0 and e["ii_MH2_MH3"]["cpm_minus_abm_site_MH3"] > 0
                                  and e["ii_MH2_MH3"]["cpm_minus_oracle_MH2"] >= -0.02),
                       "iii": bool(abs(e["iii_MH4"]["cpm_minus_native"]) <= 0.005 and e["iii_MH4"]["abm_minus_cpm"] > 0.05),
                       "vi": bool(e["vi_MH3_cpm_not_above_native"] <= 0),
                       "vii": bool(e["vii_MH6"]["cpm_minus_native"] > 0 and e["vii_MH6"]["cpm_minus_abm_site"] > 0),
                       "viii": bool(e["viii_MH4"]["cpm_minus_native"] > 0 and e["viii_MH4"]["abm_site_minus_cpm"] > 0)}
        if CPMP in set(df.method):
            e["ix_pure_cost"] = {"MH0": P(CPMP, NAT, "MH0"), "MH1": P(CPMP, NAT, "MH1")}
            e["x_MH4"] = {"cpm_pure_minus_native": P(CPMP, NAT, "MH4"), "abm_site_pure_minus_cpm_pure": P(ABMSP, CPMP, "MH4")}
            e["xi_pure_benefit"] = {"MH6_vs_native": P(CPMP, NAT, "MH6"), "MH6_vs_abm_site_pure": P(CPMP, ABMSP, "MH6"), "MH3_vs_abm_site_pure": P(CPMP, ABMSP, "MH3"), "MH3_vs_native": P(CPMP, NAT, "MH3")}
            e["checks"].update({"ix": bool(all(abs(v) <= 0.005 for v in e["ix_pure_cost"].values())),
                                "x": bool(abs(e["x_MH4"]["cpm_pure_minus_native"]) <= 0.02 and e["x_MH4"]["abm_site_pure_minus_cpm_pure"] > 0.1),
                                "xi": bool(e["xi_pure_benefit"]["MH6_vs_native"] > 0 and e["xi_pure_benefit"]["MH6_vs_abm_site_pure"] > 0 and e["xi_pure_benefit"]["MH3_vs_abm_site_pure"] > 0
                                           and e["xi_pure_benefit"]["MH3_vs_native"] >= -0.005)})
        sh = _share(df, "MH5", "habit_sensitivity", B, BOOT_SEED + 81)
        e["iv_MH5_sensitivity"] = sh.get("mean", np.nan); e["checks"]["iv"] = bool(sh.get("mean", 0) > 0.5)
        if nat:
            fs = [nat[t]["flagged_share_mean"] for t in ("N2", "N3") if t in nat]
            e["v_natural"] = {"flagged_share_mean": float(np.mean(fs)) if fs else np.nan,
                              "n3_cpm_within_005": bool(abs(nat.get("N3", {}).get(f"cpm_minus_{NAT}", {}).get("mean_delta", 1)) <= 0.005) if "N3" in nat else None}
            e["checks"]["v"] = bool(fs and max(fs) < 0.25 and e["v_natural"]["n3_cpm_within_005"])
            if "N2" in nat and "cpm_pure_minus_MS-native" in nat.get("N3", {}):
                e["xii_natural_pure"] = {tb: nat[tb]["cpm_pure_minus_MS-native"]["mean_delta"] for tb in ("N2", "N3") if tb in nat and "cpm_pure_minus_MS-native" in nat[tb]}
                e["checks"]["xii"] = bool(all(abs(v) <= 0.005 for v in e["xii_natural_pure"].values()))
        out[tag] = e
    return out


def run_stage4_analysis(cfg, log=print):
    dev, ho = _load(cfg, "raw_results_MS_C_dev.csv"), _load(cfg, "raw_results_MS_C_heldout.csv")
    n2, n3, n4 = _load(cfg, "raw_results_MS_N2.csv"), _load(cfg, "raw_results_MS_N3.csv"), _load(cfg, "raw_results_MS_N4.csv")
    nat = pd.concat([n2, n3, n4], ignore_index=True) if (len(n2) or len(n3) or len(n4)) else pd.DataFrame()
    if dev.empty and ho.empty and nat.empty:
        log("[stage4] no stage-4 rows; skipped"); return None
    B = cfg["bootstrap"]["n_resamples"]; odir = out_dir(cfg, "results"); res = {}
    if not dev.empty:
        res["dev_scenario_means"] = scenario_means(dev)
        res["dev_paired"] = {sc: {o: paired(dev, CPM, o, sc, B, BOOT_SEED + 90) for o in (NAT, MCAR, ABM, ABMS, ORA)} for sc in SCEN}
        res["dev_detection"] = {k: v for k, v in h13(dev, B).items()}
        res["dev_paired_pure"] = {sc: {o: paired(dev, CPMP, o, sc, B, BOOT_SEED + 95) for o in (NAT, ABMSP)} for sc in SCEN} if CPMP in set(dev.method) else {}
    if not ho.empty:
        res["heldout_scenario_means"] = scenario_means(ho)
        res["heldout_paired"] = {sc: {o: paired(ho, CPM, o, sc, B, BOOT_SEED + 91) for o in (NAT, MCAR, ABM, ABMS, ORA)} for sc in SCEN}
        res["H11"], res["H11b"], res["H12"], res["H13"], res["H15"] = h11(ho, B), h11b(ho, B), h12(ho, B), h13(ho, B), h15(ho, B)
        res["abm_site_minus_abm"] = {sc: paired(ho, ABMS, ABM, sc, B, BOOT_SEED + 92) for sc in SCEN}
        res["heldout_paired_pure"] = {sc: {o: paired(ho, CPMP, o, sc, B, BOOT_SEED + 96) for o in (NAT, ABMSP, CPM)} for sc in SCEN} if CPMP in set(ho.method) else {}
    if not nat.empty:
        res["H14"] = h14(nat, B)
    if not n4.empty:
        res["H16"] = h16(n4, B)
    res["expectations"] = expectations(dev, ho, res.get("H14", {}), B)
    verd = {k: res[k].get("supported") for k in ("H11", "H11b", "H12", "H13", "H15") if k in res and res[k]}
    if "H14" in res:
        verd["H14"] = res["H14"]["supported"]
    if res.get("H16"):
        verd.update(res["H16"]["supported"])
    write_json(verd, odir / "hypotheses_stage4.json"); write_json(res, odir / "statistics_stage4.json")
    for nm, d in (("dev", dev), ("heldout", ho), ("natural", nat)):
        if not d.empty:
            d.to_csv(odir / f"raw_results_MS_{nm}_all.csv", index=False)
    log(f"[stage4] wrote {odir / 'statistics_stage4.json'}; verdicts {verd}")
    return res
