"""Stage-3 analysis exactly as pre-registered in PREREGISTRATION.md amendments A14 (permutation-calibrated ARS) and A15
(held-out replication; H7-H9).

Inputs: `raw_results_{N1,N2,N3,C}_arsnull.csv` (GB-native re-fitted with the ARS null on the development testbeds) and
`raw_results_C_heldout.csv` (nine held-out OpenML tasks x thirteen scenarios x {GB-native, GB-MCAR, GB-ABM}).
Everything is exploratory relative to stages 1-2 except H7-H9, which are confirmatory for the held-out data.
"""
from __future__ import annotations

import glob

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score
from statsmodels.stats.multitest import multipletests

from ..utils import out_dir, write_json
from .analysis import BOOT_SEED, rank_biserial

ABM, MCAR, NAT = "GB-ABM", "GB-MCAR", "GB-native"
PRESENT = ["SC3", "SC4", "SW1", "SW2", "SW4", "SP3", "CV3"]           # an association between presence and label was injected (A14)
ABSENT = ["SC0", "SC1a", "SC1b", "SC2", "SC5", "NC3"]
SCORES = ["mtrs", "ars", "ars_excess", "exposure", "exposure_excess", "ars_val", "exposure_val"]
TAU = 0.02                                                              # fixed a priori (A15/A16)
SCENARIOS = ["SC0", "SC1a", "SC1b", "SC2", "SC5", "NC3", "SW1", "SW2", "SC3", "SW4", "SP3", "CV3", "SC4"]
MARGIN = 0.005
ALPHA_P = 0.05


def _load(cfg, pattern: str) -> pd.DataFrame:
    d = out_dir(cfg, "results"); fr = [pd.read_csv(f) for f in sorted(glob.glob(str(d / pattern)))]
    df = pd.concat(fr, ignore_index=True) if fr else pd.DataFrame()
    if len(df):
        df = df.drop_duplicates(["testbed", "setting", "seed", "method"], keep="first").reset_index(drop=True)
        df["unit"] = df["setting"].astype(str)
    return df


def load_arsnull(cfg) -> pd.DataFrame:
    return _load(cfg, "raw_results_*_arsnull.csv")


def load_heldout(cfg) -> pd.DataFrame:
    return _load(cfg, "raw_results_C_heldout.csv")


def load_arsval(cfg) -> pd.DataFrame:
    d = out_dir(cfg, "results"); fr = [pd.read_csv(d / f"raw_results_{tb}_arsval.csv") for tb in ("N1", "N2", "N3", "C") if (d / f"raw_results_{tb}_arsval.csv").exists()]
    df = pd.concat(fr, ignore_index=True) if fr else pd.DataFrame()                 # development files only: the held-out file is loaded separately
    if len(df):
        df = df.drop_duplicates(["testbed", "setting", "seed", "method"], keep="first").reset_index(drop=True); df["unit"] = df["setting"].astype(str)
    return df


def load_heldout_arsval(cfg) -> pd.DataFrame:
    return _load(cfg, "raw_results_C_heldout_arsval.csv")


def _ds(unit: str) -> str:
    return str(unit).split("|")[0]


def _sc(unit: str) -> str:
    return str(unit).split("|")[-1]


# ------------------------------------------------------------------------------------------------ units and detection
def c_units(df: pd.DataFrame, method: str = NAT) -> pd.DataFrame:
    """Seed-averaged (dataset, scenario) units of the C series for one method, with the presence/absence label of A14."""
    d = df[(df.testbed == "C") & (df.method == method)]
    cols = [c for c in SCORES + ["ars_rev", "auroc_cross", "auroc_in", "degradation", "ars_p"] if c in d.columns]
    u = d.groupby(["dataset", "scenario"])[cols].mean().reset_index()
    u["present"] = u.scenario.isin(PRESENT).astype(int); u = u[u.scenario.isin(PRESENT + ABSENT)]
    return u.reset_index(drop=True)


def _auc(y, s):
    return float(roc_auc_score(y, s)) if len(np.unique(y)) == 2 else np.nan


def detection(df: pd.DataFrame, B: int, seed: int, scores=SCORES) -> dict:
    """Detection accuracy of each score for 'association present' vs 'absent' units, with a dataset-cluster bootstrap, plus the
    false-positive rate and power of the permutation test (fit-level p value)."""
    u = c_units(df)
    if u.empty or u.present.nunique() < 2:
        return {}
    scores = [s for s in scores if s in u.columns and u[s].notna().any()]
    dsets = sorted(u.dataset.unique()); idx = {d: np.where(u.dataset.values == d)[0] for d in dsets}
    y = u.present.to_numpy(); rng = np.random.default_rng(seed); boots = {s: np.full(B, np.nan) for s in scores}
    for b in range(B):
        pick = rng.integers(0, len(dsets), len(dsets)); ii = np.concatenate([idx[dsets[i]] for i in pick])
        for s in scores:
            boots[s][b] = _auc(y[ii], u[s].to_numpy()[ii])
    out = {"n_units": int(len(u)), "n_present": int(y.sum()), "n_absent": int((1 - y).sum()), "n_datasets": len(dsets), "auroc": {}}
    for s in scores:
        lo, hi = np.nanpercentile(boots[s], [2.5, 97.5])
        out["auroc"][s] = {"auroc": _auc(y, u[s].to_numpy()), "ci_lo": float(lo), "ci_hi": float(hi)}
    out["paired"] = {}
    for a, b_ in (("ars_excess", "mtrs"), ("ars_excess", "ars"), ("exposure_excess", "exposure"), ("exposure_excess", "mtrs"),
                  ("ars_val", "mtrs"), ("ars_val", "ars"), ("exposure_val", "exposure"), ("exposure_val", "mtrs")):
        if a in boots and b_ in boots:
            dd = boots[a] - boots[b_]
            out["paired"][f"{a}_minus_{b_}"] = {"delta": out["auroc"][a]["auroc"] - out["auroc"][b_]["auroc"],
                                                "ci_lo": float(np.nanpercentile(dd, 2.5)), "ci_hi": float(np.nanpercentile(dd, 97.5))}
    # fit-level permutation test: reject when the observed ARS exceeds every null replicate (p < 0.05)
    f = df[(df.testbed == "C") & (df.method == NAT) & df.scenario.isin(PRESENT + ABSENT)].copy()
    if "ars_p" in f.columns and f.ars_p.notna().any():
        f["rej"] = (f.ars_p < ALPHA_P).astype(float); f["present"] = f.scenario.isin(PRESENT)
        ab = f[~f.present]; idx_ab = {d: np.where(ab.dataset.values == d)[0] for d in sorted(ab.dataset.unique())}
        names = sorted(idx_ab); rng = np.random.default_rng(seed + 1); fpr_b = np.empty(B); v = ab.rej.to_numpy()
        for b in range(B):
            pick = rng.integers(0, len(names), len(names)); fpr_b[b] = v[np.concatenate([idx_ab[names[i]] for i in pick])].mean()
        out["fpr"] = {"rate": float(ab.rej.mean()), "ci_lo": float(np.percentile(fpr_b, 2.5)), "ci_hi": float(np.percentile(fpr_b, 97.5)),
                      "n_fits": int(len(ab)), "null_R": int(f.ars_null_R.max()) if "ars_null_R" in f else None, "nominal": float(1.0 / (int(f.ars_null_R.max()) + 1))}
        out["power_by_scenario"] = {sc: float(g.rej.mean()) for sc, g in f.groupby("scenario")}
        out["fpr_by_scenario"] = {sc: float(ab[ab.scenario == sc].rej.mean()) for sc in ABSENT if (ab.scenario == sc).any()}
    return out


def flag_rates(df: pd.DataFrame, scores, B: int, seed: int, tau: float = TAU) -> dict:
    """Unit-level rule 'score > tau': share of absent units flagged (false-positive rate, cluster bootstrap over datasets) and of present units."""
    u = c_units(df); out = {}
    for sc in scores:
        if sc not in u.columns or u[sc].isna().all():
            continue
        f = (u[sc] > tau).astype(float).to_numpy(); ab = (u.present == 0).to_numpy()
        names = sorted(u.dataset.unique()); idx = {d: np.where((u.dataset.values == d) & ab)[0] for d in names}; rng = np.random.default_rng(seed)
        boots = np.array([f[np.concatenate([idx[names[i]] for i in rng.integers(0, len(names), len(names))])].mean() for _ in range(B)])
        out[sc] = {"fpr": float(f[ab].mean()), "fpr_ci_lo": float(np.percentile(boots, 2.5)), "fpr_ci_hi": float(np.percentile(boots, 97.5)),
                   "power": float(f[~ab].mean()), "n_absent": int(ab.sum()), "n_present": int((~ab).sum()), "tau": tau}
    return out


def flag_sensitivity(df: pd.DataFrame, scores, taus, B: int, seed: int) -> dict:
    """Sensitivity of the unit-level flagging rule 'score > tau' to the threshold (descriptive; the rule of A16 fixes tau = 0.02)."""
    return {f"{t:g}": flag_rates(df, scores, B, seed, tau=t) for t in taus}


def scenario_means(df: pd.DataFrame) -> dict:
    """Mean raw ARS, permutation-null mean, ARS excess, MTRS and loss of GB-native by scenario (C series)."""
    d = df[(df.testbed == "C") & (df.method == NAT)]
    cols = [c for c in ["mtrs", "ars", "ars_null_mean", "ars_excess", "ars_rev", "ars_val", "exposure", "exposure_excess", "exposure_val", "degradation", "auroc_cross"] if c in d.columns]
    u = d.groupby(["dataset", "scenario"])[cols].mean().reset_index()
    return {sc: {c: float(g[c].mean()) for c in cols} | {"n_datasets": int(len(g))} for sc, g in u.groupby("scenario")}


# ------------------------------------------------------------------------------------------------ determinism
def determinism(cfg, an: pd.DataFrame) -> dict:
    """The re-fitted GB-native rows with the ARS null must reproduce the stored stage-2 rows (null uses a separate RNG stream)."""
    d = out_dir(cfg, "results"); out = {}; keys = ["testbed", "setting", "seed", "method"]
    stored = []
    for f in sorted(glob.glob(str(d / "raw_results_*_followup.csv"))) + [str(d / "raw_results_C_sweep.csv"), str(d / "raw_results_C_shape.csv")]:
        try:
            stored.append(pd.read_csv(f))
        except FileNotFoundError:
            continue
    if not stored:
        return out
    st = pd.concat(stored, ignore_index=True).drop_duplicates(keys)
    for tb in sorted(an.testbed.unique()):
        j = an[an.testbed == tb].merge(st[st.testbed == tb], on=keys, suffixes=("_n", "_s"))
        if j.empty:
            continue
        rec = {"n_rows_compared": int(len(j))}
        for c in ("auroc_cross", "auroc_in", "mtrs", "ars", "degradation"):
            dev = (j[f"{c}_n"] - j[f"{c}_s"]).abs(); rec[f"max_abs_dev_{c}"] = float(dev.max())
        out[tb] = rec
    return out


# ------------------------------------------------------------------------------------------------ natural-shift decomposition
def decomposition(an: pd.DataFrame) -> dict:
    """Split the mean cross-site loss of GB-native into rate/mechanism exposure (MTRS), association exposure (ARS excess) and a remainder."""
    out = {}
    for tb in ("N1", "N2", "N3"):
        d = an[(an.testbed == tb) & (an.method == NAT)]
        if d.empty or "ars_excess" not in d:
            continue
        u = d.groupby("unit")[["degradation", "mtrs", "ars", "ars_null_mean", "ars_excess", "ars_p", "exposure_excess"]].mean()
        rej = d.assign(rej=(d.ars_p < ALPHA_P).astype(float)).groupby("unit").rej.mean()
        rec = {"n_units": int(len(u)), **{c: float(u[c].mean()) for c in u.columns}, "remainder": float((u.degradation - u.mtrs.clip(lower=0) - u.ars_excess.clip(lower=0)).mean()),
               "share_fits_p_lt_0.05": float((d.ars_p < ALPHA_P).mean()), "share_units_any_rejection": float((rej > 0).mean())}
        if tb == "N1":
            rec["by_direction"] = {k: {c: float(v[c].mean()) for c in ["degradation", "mtrs", "ars", "ars_excess", "ars_p"]} for k, v in d.groupby("unit")}
        out[tb] = rec
    return out


# ------------------------------------------------------------------------------------------------ held-out replication
def _wide(df: pd.DataFrame, scenarios, metric="auroc_cross") -> pd.DataFrame:
    d = df[(df.testbed == "C") & df.scenario.isin(scenarios)]
    return d.groupby(["dataset", "scenario", "method"])[metric].mean().unstack("method")


def paired_scenario(df: pd.DataFrame, a: str, b: str, scenarios, B: int, seed: int) -> dict:
    W = _wide(df, scenarios); out = {}
    for sc in scenarios:
        if sc not in W.index.get_level_values("scenario"):
            continue
        w = W.xs(sc, level="scenario")
        if not {a, b} <= set(w.columns):
            continue
        diff = (w[a] - w[b]).dropna().to_numpy()
        if len(diff) == 0:
            continue
        rng = np.random.default_rng(seed); bs = rng.integers(0, len(diff), (B, len(diff))); ci = np.percentile(diff[bs].mean(1), [2.5, 97.5])
        p = float(stats.wilcoxon(diff).pvalue) if np.any(diff != 0) else 1.0
        out[sc] = {"n_datasets": int(len(diff)), "mean_delta": float(diff.mean()), "median_delta": float(np.median(diff)),
                   "ci_lo": float(ci[0]), "ci_hi": float(ci[1]), "wilcoxon_p": p, "n_favouring_first": int((diff > 0).sum()),
                   "rank_biserial": rank_biserial(diff)}
    return out


def h7(ho: pd.DataFrame, B: int) -> dict:
    res = paired_scenario(ho, ABM, MCAR, ["SC3", "SC4"], B, BOOT_SEED + 31)
    done = [s for s in ("SC3", "SC4") if s in res]
    if done:
        for sc, ph in zip(done, multipletests([res[s]["wilcoxon_p"] for s in done], method="holm")[1]):
            res[sc]["p_holm"] = float(ph)
    res["supported"] = bool(len(done) == 2 and all(res[s]["median_delta"] > 0 and res[s]["p_holm"] < 0.05 for s in done))
    return res


def h8(ho: pd.DataFrame, B: int) -> dict:
    det = detection(ho, B, BOOT_SEED + 32)
    if not det:
        return {}
    a = det["auroc"]["ars_excess"]; pd_ = det["paired"].get("ars_excess_minus_mtrs", {}); fpr = det.get("fpr", {})
    flags = {"a_auroc_lower_gt_0.8": bool(a["ci_lo"] > 0.8), "b_better_than_mtrs_lower_gt_0": bool(pd_.get("ci_lo", -1) > 0),
             "c_fpr_upper_le_0.15": bool(fpr.get("ci_hi", 1) <= 0.15)}
    det["flags"] = flags; det["supported"] = bool(all(flags.values()))
    return det


def h9(ho: pd.DataFrame, B: int) -> dict:
    d = ho[(ho.testbed == "C") & ho.scenario.isin(ABSENT) & ho.method.isin([ABM, NAT])]
    if d.empty:
        return {}
    W = d.groupby(["dataset", "method"]).auroc_cross.mean().unstack("method").dropna()
    diff = (W[ABM] - W[NAT]).to_numpy(); rng = np.random.default_rng(BOOT_SEED + 33)
    bs = rng.integers(0, len(diff), (B, len(diff))); ci = np.percentile(diff[bs].mean(1), [2.5, 97.5])
    out = {"mean_delta": float(diff.mean()), "ci_lo": float(ci[0]), "ci_hi": float(ci[1]), "n_datasets": int(len(diff)), "margin": MARGIN,
           "non_inferior": bool(ci[0] > -MARGIN), "scenarios": ABSENT}
    out["by_scenario"] = paired_scenario(ho, ABM, NAT, ABSENT, B, BOOT_SEED + 34)
    out["supported"] = out["non_inferior"]
    return out


def h10(hv: pd.DataFrame, B: int) -> dict:
    """A16: floor-free ARS^val on the held-out units (statistic designed on development data only)."""
    det = detection(hv, B, BOOT_SEED + 40, scores=["mtrs", "ars", "ars_val", "exposure", "exposure_val"])
    if not det or "ars_val" not in det["auroc"]:
        return {}
    det["flag_rule"] = flag_rates(hv, ["mtrs", "ars", "ars_val", "exposure", "exposure_val"], B, BOOT_SEED + 41)
    u = c_units(hv); det["flag_rate_by_scenario"] = {sc: float((g.ars_val > TAU).mean()) for sc, g in u.groupby("scenario")}
    pd_ = det["paired"].get("ars_val_minus_mtrs") or {}
    a = det["auroc"]["ars_val"]; fr = det["flag_rule"].get("ars_val", {})
    flags = {"a_auroc_lower_gt_0.8": bool(a["ci_lo"] > 0.8), "b_better_than_mtrs_lower_gt_0": bool(pd_.get("ci_lo", -1) > 0),
             "c_flag_fpr_upper_le_0.15": bool(fr.get("fpr_ci_hi", 1) <= 0.15)}
    det["flags"] = flags; det["supported"] = bool(all(flags.values()))
    return det


def secondary_heldout(ho: pd.DataFrame, B: int) -> dict:
    """ABM - MCAR and ABM - native in all thirteen scenarios (descriptive; per-scenario Wilcoxon p values are unadjusted)."""
    return {"abm_minus_mcar": paired_scenario(ho, ABM, MCAR, SCENARIOS, B, BOOT_SEED + 35),
            "abm_minus_native": paired_scenario(ho, ABM, NAT, SCENARIOS, B, BOOT_SEED + 36),
            "mcar_minus_native": paired_scenario(ho, MCAR, NAT, SCENARIOS, B, BOOT_SEED + 37)}


# ------------------------------------------------------------------------------------------------ exploratory policy
def _policy_table(units: pd.DataFrame, tau: float) -> dict:
    """units: one row per unit with e (E_excess of GB-native), and AUROC columns for the strategies."""
    use = units.e > tau
    pol = np.where(use, units[ABM], units[NAT])
    out = {"n_units": int(len(units)), "share_abm": float(use.mean()), "always_native": float(units[NAT].mean()), "always_abm": float(units[ABM].mean()),
           "policy": float(np.mean(pol)), "oracle_native_or_abm": float(np.maximum(units[ABM], units[NAT]).mean())}
    if MCAR in units:
        out["always_mcar"] = float(units[MCAR].mean())
    return out


def policy(cfg, an: pd.DataFrame, ho: pd.DataFrame, tau: float = TAU, e_col: str = "exposure_excess", ho_perf: pd.DataFrame | None = None) -> dict:
    """Diagnose-then-treat: use GB-ABM iff the gate e_col of GB-native exceeds tau (fixed a priori), else GB-native (exploratory, no verdict).
    The AUROCs of GB-native / GB-MCAR / GB-ABM come from the stage-2 rows (development) and from the held-out rows."""
    d = out_dir(cfg, "results"); out = {"tau": tau, "gate": e_col}
    st = []
    for f in sorted(glob.glob(str(d / "raw_results_*_followup.csv"))) + [str(d / "raw_results_C_sweep.csv"), str(d / "raw_results_C_shape.csv")]:
        try:
            st.append(pd.read_csv(f))
        except FileNotFoundError:
            continue
    if st and not an.empty and e_col in an.columns:
        s = pd.concat(st, ignore_index=True).drop_duplicates(["testbed", "setting", "seed", "method"])
        s = s[s.method.isin([NAT, MCAR, ABM])]
        e = an[an.method == NAT].groupby(["testbed", "setting"])[e_col].mean().rename("e")
        for tb in ("N1", "N2", "N3", "C"):
            u = s[s.testbed == tb].groupby(["testbed", "setting", "method"]).auroc_cross.mean().unstack("method").join(e, on=["testbed", "setting"]).dropna(subset=["e", NAT, ABM])
            if len(u):
                out[f"dev_{tb}"] = _policy_table(u, tau)
    perf = ho if ho_perf is None else ho_perf
    if not ho.empty and e_col in ho.columns and not perf.empty:
        hh = ho[ho.method == NAT]
        e = hh.groupby(["dataset", "scenario"])[e_col].mean().rename("e")
        u = perf[perf.method.isin([NAT, MCAR, ABM])].groupby(["dataset", "scenario", "method"]).auroc_cross.mean().unstack("method").join(e).dropna(subset=["e", NAT, ABM])
        out["heldout_C"] = _policy_table(u, tau)
    return out


# ------------------------------------------------------------------------------------------------ A16 (post hoc) analyses
def natural_val(av: pd.DataFrame) -> dict:
    """ARS, ARS_rev and ARS^val of GB-native on the natural testbeds, next to MTRS and the realised loss (descriptive)."""
    out = {}
    for tb in ("N1", "N2", "N3"):
        d = av[(av.testbed == tb) & (av.method == NAT)]
        if d.empty or "ars_val" not in d:
            continue
        u = d.groupby("unit")[["degradation", "mtrs", "ars", "ars_rev", "ars_val", "exposure_val"]].mean()
        out[tb] = {"n_units": int(len(u)), **{c: float(u[c].mean()) for c in u.columns}}
        if tb == "N1":
            out[tb]["by_direction"] = {k: {c: float(v[c].mean()) for c in u.columns} for k, v in d.groupby("unit")}
    return out


def h4_val(av: pd.DataFrame, B: int) -> dict:
    """Post hoc: the H4 statistics of A11 with ARS^val in place of ARS.  'same_units_as_H4' uses exactly the units of the A11 H4 (pooled N2 + N3 + the
    seven original C scenarios, seed-averaged); 'all_thirteen' adds the six scenarios of A12/A13.  SC3 + SC4 is the same 24-unit subset in both."""
    from .analysis import spearman_ci
    out = {}
    base = av[(av.method == NAT) & av.testbed.isin(["N2", "N3", "C"])]
    if base.empty or "ars_val" not in base:
        return out
    seven = ["SC0", "SC1a", "SC1b", "SC2", "SC3", "SC4", "SC5"]
    sets = {"same_units_as_H4": base[(base.testbed != "C") | base.scenario.isin(seven)], "all_thirteen": base}
    for name, d0 in sets.items():
        d = d0.assign(E=np.maximum(d0.mtrs, d0.ars)).groupby(["testbed", "unit"])[["mtrs", "ars", "ars_val", "exposure_val", "E", "degradation"]].mean()
        sc34 = np.array([str(u).split("|")[-1] in ("SC3", "SC4") for u in d.index.get_level_values("unit")])
        node = {"n_units": int(len(d)), "pooled": {}, "SC3+SC4": {}, "N2_only": {}}
        for k in ("E", "exposure_val", "ars", "ars_val", "mtrs"):
            node["pooled"][k] = spearman_ci(d[k], d["degradation"], B); node["SC3+SC4"][k] = spearman_ci(d[sc34][k], d[sc34]["degradation"], B)
            if "N2" in d.index.get_level_values("testbed"):
                dn = d.xs("N2", level="testbed")
                if len(dn) > 3: node["N2_only"][k] = spearman_ci(dn[k], dn["degradation"], B)
        out[name] = node
    return out


def floor_summary(an: pd.DataFrame, av: pd.DataFrame, ho: pd.DataFrame, hv: pd.DataFrame, cfg=None) -> dict:
    """Mean over the six association-free scenarios of every stress-test variant (development and held-out), and the dependence of the raw ARS floor on the
    size of the training table (post hoc, descriptive)."""
    out = {}
    for tag, df in (("dev", an), ("dev_A16", av), ("heldout", ho), ("heldout_A16", hv)):
        if df.empty:
            continue
        d = df[(df.testbed == "C") & (df.method == NAT) & df.scenario.isin(ABSENT)]
        cols = [c for c in ["ars", "ars_null_mean", "ars_excess", "ars_rev", "ars_val"] if c in d.columns]
        u = d.groupby(["dataset", "scenario"])[cols].mean().reset_index().groupby("scenario")[cols].mean()
        out[tag] = {c: float(u[c].mean()) for c in cols}
        out[tag]["by_scenario_abs_max_ars_val"] = float(u["ars_val"].abs().max()) if "ars_val" in u else None
    d = pd.concat([x[(x.testbed == "C") & (x.method == NAT) & x.scenario.isin(ABSENT)].assign(src=t) for t, x in (("dev", an), ("heldout", ho)) if not x.empty], ignore_index=True)
    if len(d):
        g = d.groupby("dataset").agg(ars=("ars", "mean"), n=("n_train_rows", "mean")).reset_index()
        if len(g) > 4:
            r = stats.spearmanr(g.n, g.ars)
            out["floor_vs_train_size"] = {"spearman_rho": float(r[0]), "p": float(r[1]), "n_datasets": int(len(g)),
                                          "mean_ars_below_2000_rows": float(g[g.n < 2000].ars.mean()), "n_below_2000": int((g.n < 2000).sum()),
                                          "mean_ars_at_least_4000_rows": float(g[g.n >= 4000].ars.mean()), "n_at_least_4000": int((g.n >= 4000).sum())}
            try:                                                           # does the floor depend on the number of variables instead? (rank-based partial correlations)
                import json as _json
                from ..utils import data_root
                sel = {r["name"]: r for r in _json.loads((data_root(cfg) / "openml" / "selection.json").read_text())}
                g["d"] = g.dataset.map(lambda x: sel[x]["d"]); rk = g[["n", "d", "ars"]].rank()
                c = np.corrcoef(rk.values.T)                               # order: n, d, ars
                pr = lambda xy, xz, yz: (xy - xz * yz) / np.sqrt((1 - xz ** 2) * (1 - yz ** 2))
                out["floor_vs_train_size"].update({"spearman_rho_vs_n_variables": float(stats.spearmanr(g.d, g.ars)[0]),
                                                   "partial_rho_ars_n_given_d": float(pr(c[0, 2], c[0, 1], c[1, 2])), "partial_rho_ars_d_given_n": float(pr(c[1, 2], c[0, 1], c[0, 2]))})
            except Exception:                                              # pragma: no cover - selection file missing (quick mode)
                pass
    return out


# ------------------------------------------------------------------------------------------------ driver
def run_stage3_analysis(cfg, log=print):
    an, ho = load_arsnull(cfg), load_heldout(cfg)
    av, hv = load_arsval(cfg), load_heldout_arsval(cfg)
    if an.empty and ho.empty and av.empty and hv.empty:
        log("[stage3] no stage-3 rows; skipped"); return None
    B = cfg["bootstrap"]["n_resamples"]; odir = out_dir(cfg, "results"); res = {}
    if not an.empty:
        an.to_csv(odir / "raw_results_arsnull_all.csv", index=False)
        res["determinism"] = determinism(cfg, an)
        res["dev_scenario_means"] = scenario_means(an)
        res["dev_detection"] = detection(an, B, BOOT_SEED + 30, scores=["mtrs", "ars", "ars_excess", "exposure", "exposure_excess"])
        res["decomposition"] = decomposition(an)
    if not ho.empty:
        ho.to_csv(odir / "raw_results_heldout_all.csv", index=False)
        res["heldout_scenario_means"] = scenario_means(ho)
        res["H7"] = h7(ho, B); res["H8"] = h8(ho, B); res["H9"] = h9(ho, B)
        res["heldout_secondary"] = secondary_heldout(ho, B)
    res["policy"] = policy(cfg, an, ho)
    if not av.empty:                                                          # A16 (post hoc)
        av.to_csv(odir / "raw_results_arsval_all.csv", index=False)
        res["A16_determinism"] = determinism(cfg, av)
        res["A16_dev_scenario_means"] = scenario_means(av)
        res["A16_dev_detection"] = detection(av, B, BOOT_SEED + 42, scores=["mtrs", "ars", "ars_val", "exposure", "exposure_val"])
        res["A16_dev_flag_rule"] = flag_rates(av, ["mtrs", "ars", "ars_val", "exposure", "exposure_val"], B, BOOT_SEED + 43)
        res["A16_natural"] = natural_val(av); res["A16_H4_post_hoc"] = h4_val(av, B)
        res["A16_flag_sensitivity_dev"] = flag_sensitivity(av, ["ars", "ars_val"], [0.005, 0.01, 0.02, 0.03, 0.05], B, BOOT_SEED + 44)
    if not hv.empty:
        hv.to_csv(odir / "raw_results_heldout_arsval_all.csv", index=False)
        res["A16_heldout_scenario_means"] = scenario_means(hv)
        res["H10"] = h10(hv, B)
        res["A16_flag_sensitivity_heldout"] = flag_sensitivity(hv, ["ars", "ars_val"], [0.005, 0.01, 0.02, 0.03, 0.05], B, BOOT_SEED + 45)
    if not (av.empty and hv.empty):
        res["policy_val"] = policy(cfg, av, hv, e_col="exposure_val", ho_perf=ho)
    res["floor_summary"] = floor_summary(an, av, ho, hv, cfg)
    verd = {k: res[k].get("supported") for k in ("H7", "H8", "H9", "H10") if k in res and res[k]}
    write_json(verd, odir / "hypotheses_stage3.json"); write_json(res, odir / "statistics_stage3.json")
    log(f"[stage3] wrote {odir / 'statistics_stage3.json'}; verdicts {verd}")
    return res
