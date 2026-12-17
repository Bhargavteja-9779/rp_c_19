"""Stage-2 analysis exactly as pre-registered in PREREGISTRATION.md amendment A11 (H4, H5, H6 + descriptive secondaries).

All stage-2 comparisons use only the re-fitted `raw_results_{testbed}_followup.csv` rows on both arms.  The stage-1 rows are used
only for the determinism check.  Everything here is exploratory relative to stage 1 (A11 states this).
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from ..utils import PKG_ROOT, out_dir, write_json
from .analysis import BOOT_SEED, n1_cluster_bootstrap, paired_vs_ref, rank_biserial, spearman_ci, unit_wide

ABM, ABMP = "GB-ABM", "GB-ABM-pure"
STAGE2_METHODS = ["GB-native", "GB-presence", "GB-MCAR", "GB-MRM", ABM, ABMP]
NO_ASSOC_SCENARIOS = ["SC0", "SC1a", "SC1b", "SC2", "SC5"]       # scenarios without an informative-presence shift (H6c)
MARGIN = 0.005


def load_followup(cfg) -> pd.DataFrame:
    d = out_dir(cfg, "results"); frames = []
    for f in sorted(glob.glob(str(d / "raw_results_*_followup.csv"))):
        frames.append(pd.read_csv(f))
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if len(df):
        df = df.drop_duplicates(["testbed", "setting", "seed", "method"], keep="first").reset_index(drop=True)
        df["unit"] = df["setting"].astype(str)
        df["kind"] = "followup"
    return df


def _cluster_of(tb: str, unit: str) -> str:
    return str(unit).split("|")[0] if tb == "C" else str(unit).split("->")[0]


def cluster_mean_ci(delta: np.ndarray, clusters: np.ndarray, B: int, seed: int):
    """Mean paired difference with a percentile CI from resampling whole clusters (all units of a cluster move together)."""
    names = sorted(set(clusters)); idx = {c: np.where(clusters == c)[0] for c in names}; rng = np.random.default_rng(seed); boots = np.empty(B)
    for b in range(B):
        pick = rng.integers(0, len(names), len(names)); boots[b] = delta[np.concatenate([idx[names[i]] for i in pick])].mean()
    cm = np.array([delta[idx[c]].mean() for c in names])
    return {"mean_delta": float(delta.mean()), "ci_lo": float(np.percentile(boots, 2.5)), "ci_hi": float(np.percentile(boots, 97.5)),
            "n_units": int(len(delta)), "n_clusters": int(len(names)), "clusters_favouring_first": int((cm > 0).sum())}


def determinism_check(cfg, fu: pd.DataFrame) -> dict:
    """Largest absolute deviation between re-fitted stage-2 rows and the stored stage-1 rows of the same method (same seed, same setting)."""
    d = out_dir(cfg, "results"); out = {}
    keys = ["testbed", "setting", "seed", "method"]
    for tb in sorted(fu.testbed.unique()):
        f = d / f"raw_results_{tb}_main.csv"
        if not f.exists():
            continue
        m = pd.read_csv(f); m = m[m.method.isin(STAGE2_METHODS)]
        j = fu[fu.testbed == tb].merge(m, on=keys, suffixes=("_f", "_m"))
        if j.empty:
            continue
        rec = {"n_rows_compared": int(len(j))}
        for c in ("auroc_cross", "auroc_in", "mtrs", "degradation"):
            dev = (j[f"{c}_f"] - j[f"{c}_m"]).abs()
            rec[f"max_abs_dev_{c}"] = float(dev.max()); rec[f"share_rows_dev_gt_1e-4_{c}"] = float((dev > 1e-4).mean())
        out[tb] = rec
    return out


def mean_table(fu: pd.DataFrame) -> dict:
    cols = ["auroc_cross", "auroc_in", "degradation", "mtrs", "ars", "exposure"]
    sa = fu.groupby(["testbed", "unit", "method"])[cols].mean().reset_index()
    out = {}
    for tb, g in sa.groupby("testbed"):
        out[tb] = {m: {c: (None if pd.isna(x[c].mean()) else float(x[c].mean())) for c in cols} | {"n_units": int(len(x))} for m, x in g.groupby("method")}
    d = fu[fu.testbed == "C"].groupby(["scenario", "unit", "method"])[cols].mean().reset_index()
    out["C_by_scenario"] = {sc: {m: {c: float(x[c].mean()) for c in cols} for m, x in g.groupby("method")} for sc, g in d.groupby("scenario")}
    return out


def h4_diagnostic(cfg, fu: pd.DataFrame, B: int) -> dict:
    out = {}
    for m in STAGE2_METHODS:
        if not ((fu.method == m) & fu.testbed.isin(["N2", "N3", "C"])).any():
            continue                                                             # quick mode runs a reduced method list
        d = fu[(fu.method == m) & fu.testbed.isin(["N2", "N3", "C"])].groupby(["testbed", "unit"])[["mtrs", "ars", "exposure", "degradation"]].mean()
        sc34 = np.array([str(u).split("|")[-1] in ("SC3", "SC4") for u in d.index.get_level_values("unit")])
        node = {"pooled": {k: spearman_ci(d[k], d["degradation"], B) for k in ("exposure", "ars", "mtrs")},
                "SC3+SC4": {k: spearman_ci(d[sc34][k], d[sc34]["degradation"], B) for k in ("exposure", "ars", "mtrs")},
                "pooled_without_SC3_SC4": {k: spearman_ci(d[~sc34][k], d[~sc34]["degradation"], B) for k in ("exposure", "mtrs")}}
        dn = fu[(fu.method == m) & (fu.testbed == "N2")].groupby("unit")[["mtrs", "ars", "exposure", "degradation"]].mean()
        node["N2_only"] = {k: spearman_ci(dn[k], dn["degradation"], B) for k in ("exposure", "ars", "mtrs")}
        # paired bootstrap of rho(E) - rho(MTRS) over the pooled units
        x = d.reset_index(drop=True); rng = np.random.default_rng(BOOT_SEED + 4); diffs = []
        for _ in range(B // 2):
            i = rng.integers(0, len(x), len(x)); s = x.iloc[i]
            if s["degradation"].nunique() > 1 and s["exposure"].nunique() > 1 and s["mtrs"].nunique() > 1:
                diffs.append(stats.spearmanr(s["exposure"], s["degradation"])[0] - stats.spearmanr(s["mtrs"], s["degradation"])[0])
        node["pooled_rho_E_minus_rho_MTRS"] = {"mean": float(np.mean(diffs)), "lo": float(np.percentile(diffs, 2.5)), "hi": float(np.percentile(diffs, 97.5))}
        out[m] = node
    key = out.get("GB-native", {})
    pooled_lo = key.get("pooled", {}).get("exposure", {}).get("lo"); sc_lo = key.get("SC3+SC4", {}).get("exposure", {}).get("lo")
    verdict = {"pooled_lower_ci_gt_0.2": bool(pooled_lo is not None and pooled_lo > 0.2), "SC3+SC4_lower_ci_gt_0": bool(sc_lo is not None and sc_lo > 0)}
    verdict["supported"] = bool(all(verdict.values()))
    return {"by_method": out, "H4": verdict}


def h5_mechanism(fu: pd.DataFrame, B: int) -> dict:
    d = fu[(fu.testbed == "C") & (fu.method.isin([ABM, "GB-MCAR"]))]
    res = {}; ps = []
    for sc in ("SC3", "SC4"):
        W = d[d.scenario == sc].groupby(["unit", "method"])["auroc_cross"].mean().unstack("method")
        if W.empty or not {ABM, "GB-MCAR"} <= set(W.columns):
            continue                                                             # quick mode runs a reduced scenario list
        diff = (W[ABM] - W["GB-MCAR"]).dropna().to_numpy()
        p = float(stats.wilcoxon(diff).pvalue) if np.any(diff != 0) else 1.0
        rng = np.random.default_rng(BOOT_SEED + 5); bs = rng.integers(0, len(diff), (B, len(diff))); ci = np.percentile(diff[bs].mean(1), [2.5, 97.5])
        res[sc] = {"n_units": int(len(diff)), "mean_delta": float(diff.mean()), "median_delta": float(np.median(diff)), "mean_ci_lo": float(ci[0]), "mean_ci_hi": float(ci[1]),
                   "wilcoxon_p": p, "win_rate": float((diff > 0).mean()), "rank_biserial": rank_biserial(diff)}
        ps.append(p)
    done = [sc for sc in ("SC3", "SC4") if sc in res]
    for sc, ph in zip(done, multipletests(ps, method="holm")[1]):
        res[sc]["p_holm"] = float(ph)
    res["supported"] = bool(len(done) == 2 and all(res[s]["median_delta"] > 0 and res[s]["p_holm"] < 0.05 for s in done))
    return res


def h6_cost(cfg, fu: pd.DataFrame, B: int, log=print) -> dict:
    out = {}
    # (a) N1: stay-level paired cluster bootstrap, ABM minus GB-native
    try:
        ms = [m for m in cfg["methods"]["followup"] if m in STAGE2_METHODS and m != ABM]                 # quick mode runs a reduced method list
        cb = n1_cluster_bootstrap(cfg, methods=[ABM] + ms, ref=ABM, pred_dir="preds_followup", log=log)
        if cb.empty: raise ValueError("no N1 predictions for the follow-up methods")
        cb.to_csv(out_dir(cfg, "results") / "n1_cluster_bootstrap_followup.csv", index=False)
        out["N1_cluster_bootstrap"] = cb.to_dict("records")
        a = {}
        for r in cb[cb.baseline == "GB-native"].to_dict("records"):
            a[r["direction"]] = {"mean_delta": r["delta_mean_over_seeds"], "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"], "non_inferior": bool(r["ci_lo"] > -MARGIN)}
        out["a_N1"] = {"by_direction": a, "met": bool(a and all(v["non_inferior"] for v in a.values()))}
    except Exception as e:                                                   # pragma: no cover - quick-mode safety
        log(f"[followup] N1 bootstrap skipped: {e!r}"); out["a_N1"] = {"met": False, "note": repr(e)}
    # (b) N2: source-site clusters
    W = unit_wide(fu, "N2", methods=[ABM, "GB-native"]) if (fu.testbed == "N2").any() else None
    if W is not None and {ABM, "GB-native"} <= set(W.columns):
        dl = (W[ABM] - W["GB-native"]).dropna(); cl = np.array([_cluster_of("N2", u) for u in dl.index])
        node = cluster_mean_ci(dl.to_numpy(), cl, B, BOOT_SEED + 6); node["non_inferior"] = bool(node["ci_lo"] > -MARGIN); out["b_N2"] = node
    # (c) C scenarios without an informative-presence shift: dataset clusters
    dC = fu[(fu.testbed == "C") & fu.scenario.isin(NO_ASSOC_SCENARIOS) & fu.method.isin([ABM, "GB-native"])]
    if len(dC):
        Wc = dC.groupby(["unit", "method"])["auroc_cross"].mean().unstack("method").dropna()
        node = cluster_mean_ci((Wc[ABM] - Wc["GB-native"]).to_numpy(), np.array([_cluster_of("C", u) for u in Wc.index]), B, BOOT_SEED + 7)
        node["non_inferior"] = bool(node["ci_lo"] > -MARGIN); node["scenarios"] = NO_ASSOC_SCENARIOS; out["c_C_no_association_shift"] = node
        per = {}
        for sc in NO_ASSOC_SCENARIOS:
            Ws = dC[dC.scenario == sc].groupby(["unit", "method"])["auroc_cross"].mean().unstack("method").dropna()
            if len(Ws): per[sc] = float((Ws[ABM] - Ws["GB-native"]).mean())
        out["c_C_no_association_shift"]["mean_delta_by_scenario"] = per
    flags = [out.get("a_N1", {}).get("met"), out.get("b_N2", {}).get("non_inferior"), out.get("c_C_no_association_shift", {}).get("non_inferior")]
    out["margin"] = MARGIN; out["supported"] = bool(all(f is True for f in flags)); out["flags_a_b_c"] = flags
    return out


def secondary(fu: pd.DataFrame, B: int) -> dict:
    """GB-ABM (and GB-ABM-pure) vs the other stage-2 methods: paired Wilcoxon (units), Holm per family; in-site cost; cluster view."""
    out = {}
    for ref in (ABM, ABMP):
        comps = [m for m in STAGE2_METHODS if m != ref]
        fam = {}
        for tb in ("N2", "N3"):
            if (fu.testbed == tb).any():
                fam[tb] = paired_vs_ref(unit_wide(fu, tb), ref=ref, baselines=comps, n_boot=B).to_dict("records")
        if (fu.testbed == "C").any():
            fam["C"] = paired_vs_ref(unit_wide(fu, "C"), ref=ref, baselines=comps, n_boot=B).to_dict("records")
            for sc, g in fu[fu.testbed == "C"].groupby("scenario"):
                fam[f"C:{sc}"] = paired_vs_ref(g.groupby(["unit", "method"])["auroc_cross"].mean().unstack("method"), ref=ref, baselines=comps, n_boot=B).to_dict("records")
        out[ref] = fam
    ins = {}
    for tb in fu.testbed.unique():
        W = unit_wide(fu, tb, "auroc_in")
        for m in (ABM, ABMP):
            if m in W and "GB-native" in W:
                x = (W[m] - W["GB-native"]).dropna(); ins[f"{tb}|{m}"] = {"mean_in_site_delta_vs_native": float(x.mean()), "median": float(x.median()), "n_units": int(len(x))}
    out["in_site_cost"] = ins
    clus = {}
    for tb in ("N2", "N3", "C"):
        if not (fu.testbed == tb).any():
            continue
        W = unit_wide(fu, tb); node = {}
        for b in [m for m in STAGE2_METHODS if m != ABM]:
            if b in W and ABM in W:
                dl = (W[ABM] - W[b]).dropna(); node[b] = cluster_mean_ci(dl.to_numpy(), np.array([_cluster_of(tb, u) for u in dl.index]), B, BOOT_SEED + 8)
        clus[tb] = node
    if (fu.testbed == "C").any():                           # C restricted to the scenarios without an informative-presence shift (the H6c family)
        W = unit_wide(fu, "C"); keep = np.array([str(u).split("|")[-1] in NO_ASSOC_SCENARIOS for u in W.index]); W = W[keep]; node = {}
        for b in [m for m in STAGE2_METHODS if m != ABM]:
            if b in W and ABM in W:
                dl = (W[ABM] - W[b]).dropna(); node[b] = cluster_mean_ci(dl.to_numpy(), np.array([_cluster_of("C", u) for u in dl.index]), B, BOOT_SEED + 9)
        clus["C_no_association_shift"] = node
    out["cluster_sensitivity_ABM"] = clus
    return out


def duplicates(cfg, fu: pd.DataFrame) -> dict:
    try:
        lk = json.load(open(Path(__file__).resolve().parents[3] / "supplementary" / "leakage_checks.json"))
    except Exception:
        return {}
    dupfrac = lk["c_test_rows_with_exact_duplicate_in_train"]; THR = 0.05
    W = unit_wide(fu, "C"); ds = W.index.map(lambda u: str(u).split("|")[0]); out = {"threshold": THR}
    for tag, mask in (("all", np.ones(len(W), bool)), ("without_duplicate_datasets", np.array([dupfrac.get(d, 0) < THR for d in ds])),
                      ("only_duplicate_datasets", np.array([dupfrac.get(d, 0) >= THR for d in ds]))):
        Wm = W[mask]; node = {"n_units": int(len(Wm))}
        for b in ("GB-native", "GB-MCAR", "GB-MRM", "GB-presence"):
            if b in Wm and ABM in Wm:
                dl = (Wm[ABM] - Wm[b]).dropna(); node[b] = {"mean_delta": float(dl.mean()), "wilcoxon_p": float(stats.wilcoxon(dl).pvalue) if (dl != 0).any() else 1.0, "win_rate": float((dl > 0).mean())}
        out[tag] = node
    return out


GAP = {"SC0": 0.0, "SW1": 0.1, "SW2": 0.2, "SC3": 0.3, "SW4": 0.4}      # strength g of the informative-presence pattern (A12); SC0 is g = 0, SC3 is g = 0.3


def sweep_analysis(cfg, fu: pd.DataFrame) -> dict:
    """A12 (descriptive): dose-response of the informative-presence pattern.  Units = (dataset, g), seed-averaged."""
    f = out_dir(cfg, "results") / "raw_results_C_sweep.csv"
    if not f.exists():
        return {}
    sw = pd.read_csv(f).drop_duplicates(["setting", "seed", "method"])
    cols = ["setting", "seed", "method", "dataset", "scenario", "auroc_cross", "ars", "mtrs", "degradation"]
    main = fu[(fu.testbed == "C") & fu.scenario.isin(["SC0", "SC3"])]
    d = pd.concat([sw[cols], main[cols]], ignore_index=True); d = d[d.method.isin(["GB-native", "GB-presence", "GB-MCAR", ABM])]
    d["g"] = d.scenario.map(GAP); d = d.dropna(subset=["g"])
    u = d.groupby(["dataset", "g", "method"])[["auroc_cross", "ars", "mtrs", "degradation"]].mean().reset_index()
    out = {"by_g": {}}
    for g, x in u.groupby("g"):
        W = x.pivot(index="dataset", columns="method", values="auroc_cross")
        node = {"n_datasets": int(len(W)), "mean_cross": {m: float(W[m].mean()) for m in W.columns}}
        if {ABM, "GB-MCAR"} <= set(W.columns): node["abm_minus_mcar"] = float((W[ABM] - W["GB-MCAR"]).mean())
        if {ABM, "GB-native"} <= set(W.columns): node["abm_minus_native"] = float((W[ABM] - W["GB-native"]).mean())
        nat = x[x.method == "GB-native"]
        node["native_mean_ars"] = float(nat.ars.mean()); node["native_mean_mtrs"] = float(nat.mtrs.mean()); node["native_mean_degradation"] = float(nat.degradation.mean())
        a = x[x.method == ABM]; node["abm_mean_ars"] = float(a.ars.mean()) if len(a) else None
        out["by_g"][f"{g:g}"] = node
    gs = sorted(out["by_g"], key=float)
    def rho(key):
        v = [out["by_g"][g].get(key) for g in gs]
        return float(stats.spearmanr([float(g) for g in gs], v)[0]) if all(x is not None for x in v) and len(set(v)) > 1 else None
    out["spearman_over_g_means"] = {k: rho(k) for k in ("abm_minus_mcar", "abm_minus_native", "native_mean_ars", "native_mean_degradation")}
    U = u.pivot_table(index=["dataset", "g"], columns="method", values="auroc_cross").reset_index()
    if {ABM, "GB-MCAR"} <= set(U.columns):
        out["spearman_units_g_vs_abm_minus_mcar"] = spearman_ci(U["g"], U[ABM] - U["GB-MCAR"], 1000)
    return out


def shape_analysis(cfg, fu: pd.DataFrame) -> dict:
    """A13 (descriptive): non-uniform presence patterns (SP3, CV3) and a label-free negative control (NC3), C series; SC0 and SC3 for reference."""
    f = out_dir(cfg, "results") / "raw_results_C_shape.csv"
    if not f.exists():
        return {}
    sh = pd.read_csv(f).drop_duplicates(["setting", "seed", "method"])
    cols = ["setting", "seed", "method", "dataset", "scenario", "auroc_cross", "ars", "mtrs", "degradation"]
    main = fu[(fu.testbed == "C") & fu.scenario.isin(["SC0", "SC3"])]
    d = pd.concat([sh[cols], main[cols]], ignore_index=True); d = d[d.method.isin(["GB-native", "GB-presence", "GB-MCAR", ABM])]
    u = d.groupby(["scenario", "dataset", "method"])[["auroc_cross", "ars", "mtrs", "degradation"]].mean().reset_index()
    gap_f = PKG_ROOT / "supplementary" / "shape_realised_gap.csv"
    gap = pd.read_csv(gap_f).groupby("scenario").mean_gap.mean().to_dict() if gap_f.exists() else {}
    out = {}
    for sc, x in u.groupby("scenario"):
        W = x.pivot(index="dataset", columns="method", values="auroc_cross")
        node = {"n_datasets": int(len(W)), "mean_cross": {m: float(W[m].mean()) for m in W.columns}, "realised_mean_gap": gap.get(sc)}
        cl = np.array(W.index)
        for ref, key in (("GB-MCAR", "abm_minus_mcar"), ("GB-native", "abm_minus_native")):
            if {ABM, ref} <= set(W.columns):
                r = cluster_mean_ci((W[ABM] - W[ref]).to_numpy(), cl, 2000, BOOT_SEED + 13); node[key] = r
        nat = x[x.method == "GB-native"]
        node["native_mean_ars"] = float(nat.ars.mean()); node["native_mean_mtrs"] = float(nat.mtrs.mean()); node["native_mean_degradation"] = float(nat.degradation.mean())
        a = x[x.method == ABM]; node["abm_mean_ars"] = float(a.ars.mean()) if len(a) else None
        out[sc] = node
    return out


def h4_cluster(fu: pd.DataFrame, B: int) -> dict:
    """Post hoc robustness of the H4 correlations: resample whole clusters (N2 source site, N3 source station, C dataset) instead of units."""
    out = {}
    for m in ("GB-native",):
        if not ((fu.method == m) & fu.testbed.isin(["N2", "N3", "C"])).any():
            continue
        d = fu[(fu.method == m) & fu.testbed.isin(["N2", "N3", "C"])].groupby(["testbed", "unit"])[["mtrs", "ars", "exposure", "degradation"]].mean().reset_index()
        d["cluster"] = [f"{tb}:{_cluster_of(tb, u)}" for tb, u in zip(d.testbed, d.unit)]
        d["sc34"] = [str(u).split("|")[-1] in ("SC3", "SC4") for u in d.unit]
        def boot(x, B, seed):
            names = sorted(set(x.cluster)); idx = {c: np.where(x.cluster.to_numpy() == c)[0] for c in names}; rng = np.random.default_rng(seed); r = {"E": [], "M": [], "diff": []}
            for _ in range(B):
                pick = rng.integers(0, len(names), len(names)); i = np.concatenate([idx[names[j]] for j in pick]); s_ = x.iloc[i]
                if s_.degradation.nunique() > 1 and s_.exposure.nunique() > 1 and s_.mtrs.nunique() > 1:
                    e = stats.spearmanr(s_.exposure, s_.degradation)[0]; mm = stats.spearmanr(s_.mtrs, s_.degradation)[0]; r["E"].append(e); r["M"].append(mm); r["diff"].append(e - mm)
            ci = lambda v: {"lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5))}
            return {"rho_E": float(stats.spearmanr(x.exposure, x.degradation)[0]), "rho_MTRS": float(stats.spearmanr(x.mtrs, x.degradation)[0]),
                    "rho_E_ci": ci(r["E"]), "rho_MTRS_ci": ci(r["M"]), "diff_ci": ci(r["diff"]), "n_units": int(len(x)), "n_clusters": int(len(names))}
        out[m] = {"pooled": boot(d, B, BOOT_SEED + 21)}
        x34 = d[d.sc34]
        names = sorted(set(x34.cluster)); idx = {c: np.where(x34.cluster.to_numpy() == c)[0] for c in names}; rng = np.random.default_rng(BOOT_SEED + 22); rs = []
        for _ in range(B):
            pick = rng.integers(0, len(names), len(names)); s_ = x34.iloc[np.concatenate([idx[names[j]] for j in pick])]
            if s_.degradation.nunique() > 1 and s_.exposure.nunique() > 1: rs.append(stats.spearmanr(s_.exposure, s_.degradation)[0])
        out[m]["SC3+SC4"] = {"rho_E": float(stats.spearmanr(x34.exposure, x34.degradation)[0]), "lo": float(np.percentile(rs, 2.5)), "hi": float(np.percentile(rs, 97.5)), "n_units": int(len(x34)), "n_clusters": int(len(names))}
    return out


def run_followup_analysis(cfg, log=print):
    fu = load_followup(cfg)
    if fu.empty:
        log("[followup] no stage-2 rows; skipped"); return None
    B = cfg["bootstrap"]["n_resamples"]; odir = out_dir(cfg, "results")
    fu.to_csv(odir / "raw_results_followup_all.csv", index=False)
    res = {"determinism": determinism_check(cfg, fu), "mean_by_testbed_method": mean_table(fu)}
    res["H4"] = h4_diagnostic(cfg, fu, B)
    if (fu.testbed == "C").any() and fu[fu.testbed == "C"].scenario.isin(["SC3", "SC4"]).any():
        res["H5"] = h5_mechanism(fu, B)
    res["H6"] = h6_cost(cfg, fu, B, log)
    res["secondary"] = secondary(fu, B)
    res["duplicate_sensitivity"] = duplicates(cfg, fu)
    res["sweep"] = sweep_analysis(cfg, fu)
    res["shape"] = shape_analysis(cfg, fu)
    res["H4_cluster_post_hoc"] = h4_cluster(fu, B)
    verd = {"H4": res["H4"]["H4"], "H5": {k: v for k, v in res.get("H5", {}).items()}, "H6": {k: res["H6"][k] for k in ("a_N1", "b_N2", "c_C_no_association_shift", "supported", "flags_a_b_c") if k in res["H6"]}}
    write_json(verd, odir / "hypotheses_followup.json"); write_json(res, odir / "statistics_followup.json")
    log(f"[followup] wrote {odir / 'statistics_followup.json'}")
    return res
