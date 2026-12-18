"""Statistical analysis exactly as pre-registered (PREREGISTRATION.md section 5).

Inference unit for cross-method tests = (testbed, pair | dataset x scenario), seed-averaged.
Tests: paired two-sided Wilcoxon signed-rank (units), Holm correction over the baselines of one family, rank-biserial
effect size, percentile-bootstrap CIs (units resampled), Friedman + Nemenyi critical difference, Spearman rho (MTRS vs
realised degradation).  N1 additionally uses a paired stay-level cluster bootstrap of AUROC differences.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from ..evaluation.metrics import cluster_bootstrap_auc, percentile_ci
from ..utils import out_dir, write_json

REF = "GB-MRM"
BASELINES = ["LR-imp", "MLP-imp", "XGB-native", "CatBoost-native", "GB-native", "GB-presence", "GB-impute", "GB-MCAR",
             "GB-IW"]
BOOT_SEED = 20261217


# ------------------------------------------------------------------------------------------------ loading
def load_results(cfg, kinds=("main", "ablation")) -> pd.DataFrame:
    d = out_dir(cfg, "results"); frames = []
    for f in sorted(glob.glob(str(d / "raw_results_*_*.csv"))):
        tag = Path(f).stem.split("_")[-1]
        if tag in kinds:
            df = pd.read_csv(f); df["kind"] = tag; frames.append(df)
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if len(df):
        df["unit"] = df["setting"].astype(str)
    return df


def unit_wide(df, testbed, metric="auroc_cross", methods=None, kinds=None) -> pd.DataFrame:
    """units x methods table of seed-averaged *metric* for one testbed."""
    d = df[df.testbed == testbed]
    if kinds is not None:
        d = d[d.kind.isin(kinds)]
    w = d.groupby(["unit", "method"])[metric].mean().unstack("method")
    return w[[m for m in methods if m in w.columns]] if methods else w   # quick mode runs a reduced method list


# ------------------------------------------------------------------------------------------------ paired tests
def rank_biserial(diff: np.ndarray) -> float:
    d = diff[diff != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d)); wp, wm = r[d > 0].sum(), r[d < 0].sum()
    return float((wp - wm) / (wp + wm))


def paired_vs_ref(W: pd.DataFrame, ref=REF, baselines=BASELINES, n_boot=2000, seed=BOOT_SEED) -> pd.DataFrame:
    """Wilcoxon + effect sizes + bootstrap CIs of (ref - baseline) over units; Holm over the baselines."""
    rng = np.random.default_rng(seed); rows = []
    for b in baselines:
        if b not in W or ref not in W:
            continue
        both = W[[ref, b]].dropna(); diff = (both[ref] - both[b]).to_numpy()
        n = len(diff)
        if n < 2:
            continue
        try:
            p = stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided").pvalue if np.any(diff != 0) else 1.0
        except ValueError:
            p = 1.0
        bs = rng.integers(0, n, (n_boot, n))
        mean_ci = np.percentile(diff[bs].mean(1), [2.5, 97.5]); med_ci = np.percentile(np.median(diff[bs], 1), [2.5, 97.5])
        rows.append({"baseline": b, "n_units": n, "mean_delta": diff.mean(), "mean_ci_lo": mean_ci[0], "mean_ci_hi": mean_ci[1],
                     "median_delta": float(np.median(diff)), "median_ci_lo": med_ci[0], "median_ci_hi": med_ci[1],
                     "wilcoxon_p": p, "rank_biserial": rank_biserial(diff), "win_rate": float((diff > 0).mean()),
                     "tie_rate": float((diff == 0).mean())})
    out = pd.DataFrame(rows)
    if len(out):
        out["p_holm"] = multipletests(out["wilcoxon_p"].to_numpy(), method="holm")[1]
    return out


def friedman_nemenyi(W: pd.DataFrame) -> dict:
    W = W.dropna(); N, k = W.shape
    chi, p = stats.friedmanchisquare(*[W[c].to_numpy() for c in W.columns])
    ranks = W.rank(axis=1, ascending=False).mean()
    q = stats.studentized_range.ppf(0.95, k, 1e6) / np.sqrt(2)
    cd = float(q * np.sqrt(k * (k + 1) / (6 * N)))
    iman = (N - 1) * chi / (N * (k - 1) - chi)                      # Iman-Davenport F statistic
    p_iman = float(stats.f.sf(iman, k - 1, (k - 1) * (N - 1)))
    return {"N": int(N), "k": int(k), "friedman_chi2": float(chi), "friedman_p": float(p), "iman_davenport_F": float(iman),
            "iman_davenport_p": p_iman, "nemenyi_cd_0.05": cd, "avg_ranks": {c: float(ranks[c]) for c in W.columns}}


def spearman_ci(x, y, n_boot=2000, seed=BOOT_SEED):
    x, y = np.asarray(x, float), np.asarray(y, float); m = ~(np.isnan(x) | np.isnan(y)); x, y = x[m], y[m]
    if len(x) < 4 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return {"n": int(len(x)), "rho": np.nan, "lo": np.nan, "hi": np.nan, "p": np.nan}
    rho, p = stats.spearmanr(x, y); rng = np.random.default_rng(seed)
    bs = rng.integers(0, len(x), (n_boot, len(x)))
    r = np.array([stats.spearmanr(x[i], y[i])[0] for i in bs])
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return {"n": int(len(x)), "rho": float(rho), "lo": float(lo), "hi": float(hi), "p": float(p)}


# ------------------------------------------------------------------------------------------------ N1 cluster bootstrap
def n1_cluster_bootstrap(cfg, methods=None, B=None, log=print, ref=REF, pred_dir="preds") -> pd.DataFrame:
    """Paired stay-level cluster bootstrap of cross-site AUROC differences (ref - baseline) on N1 (default: GB-MRM vs the stage-1 baselines;
    stage 2 uses ref='GB-ABM' and pred_dir='preds_followup')."""
    pdir = out_dir(cfg, "results") / pred_dir; B = B or cfg["bootstrap"]["n_resamples_cluster"]
    methods = methods or ([ref] + BASELINES); rows = []
    for src, tgt in (("A", "B"), ("B", "A")):
        lab = np.load(pdir / f"N1_labels_{tgt}.npz"); y, g = lab["y"], lab["g"]
        per_seed = []
        for seed in cfg["seeds"]:
            scores = []
            for m in methods:
                f = pdir / f"N1_{src}{tgt}_s{seed}_{m}.npz"
                if not f.exists():
                    scores = None; break
                scores.append(np.load(f)["p"])
            if scores is None:
                continue
            per_seed.append(cluster_bootstrap_auc(y, g, scores, B=B, seed=BOOT_SEED + seed))   # (B, methods)
        if not per_seed:
            continue
        A = np.mean(np.stack(per_seed), axis=0)                     # average over seeds, same resample index b
        iref = methods.index(ref)
        for k, m in enumerate(methods):
            if m == ref:
                continue
            d = A[:, iref] - A[:, k]; lo, hi = np.percentile(d, [2.5, 97.5])
            rows.append({"direction": f"{src}->{tgt}", "baseline": m, "delta_mean_over_seeds": float(d.mean()),
                         "ci_lo": float(lo), "ci_hi": float(hi), "p_boot_two_sided": float(2 * min((d <= 0).mean(), (d >= 0).mean())),
                         "n_seeds": len(per_seed), "B": B})
        log(f"[stats] N1 cluster bootstrap {src}->{tgt} done")
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------ summary tables
def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """mean +- SD over units of seed-averaged metrics, per testbed x method."""
    keys = ["auroc_cross", "auroc_in", "degradation", "auprc_cross", "brier_cross", "ece_cross", "fit_time_s",
            "latency_ms_per_1k"]
    seed_avg = df.groupby(["testbed", "unit", "method"])[keys].mean().reset_index()
    g = seed_avg.groupby(["testbed", "method"])[keys]
    mean, sd = g.mean().add_suffix("_mean"), g.std().add_suffix("_sd")
    n = seed_avg.groupby(["testbed", "method"]).size().rename("n_units")
    return pd.concat([mean, sd, n], axis=1).reset_index()


def seed_sd_table(df: pd.DataFrame) -> pd.DataFrame:
    """Training-randomness SD: SD over seeds of the unit-averaged AUROC (reported next to unit-level spread)."""
    per_seed = df.groupby(["testbed", "method", "seed"])["auroc_cross"].mean().reset_index()
    return per_seed.groupby(["testbed", "method"])["auroc_cross"].agg(["mean", "std"]).reset_index().rename(
        columns={"mean": "seed_mean", "std": "seed_sd"})


def _h1_family(recs, label, excl=()):
    r = [x for x in recs if x["baseline"] not in excl]
    if not r: return {"family": label, "verdict": "no data"}
    beats = [x["baseline"] for x in r if x["mean_delta"] > 0 and x["p_holm"] < 0.05]
    worse = [x["baseline"] for x in r if x["mean_delta"] < 0 and x["p_holm"] < 0.05]
    other = [x["baseline"] for x in r if x["baseline"] not in beats + worse]
    return {"family": label, "n_baselines": len(r), "significantly_better_than": beats, "significantly_worse_than": worse, "no_significant_difference": other,
            "verdict": "supported" if len(beats) == len(r) else ("contradicted" if worse else "not supported")}


def evaluate_hypotheses(res: dict, cfg) -> dict:
    """Machine-evaluated verdicts for the pre-registered criteria (PREREGISTRATION.md section 1, 5; A4, A7)."""
    pt = res.get("paired_tests", {}); out = {}; thr = 0.005
    h1 = {}
    for fam in ("N2", "C", "N3"):
        if fam in pt:
            h1[fam] = {"all_nine": _h1_family(pt[fam], fam), "excluding_GB-IW": _h1_family(pt[fam], fam, excl=("GB-IW",))}
            ins = res.get("in_site_cost_vs_GB-native", {}).get(fam)
            if ins: h1[fam]["in_site_median_delta"] = ins["median_in_site_delta"]; h1[fam]["in_site_criterion_met"] = bool(ins["median_in_site_delta"] >= -thr)
    cb = res.get("n1_cluster_bootstrap")
    if cb:
        n1 = {}
        for dr in sorted({r["direction"] for r in cb}):
            rr = [r for r in cb if r["direction"] == dr]
            n1[dr] = {"significantly_better_than": [r["baseline"] for r in rr if r["ci_lo"] > 0], "significantly_worse_than": [r["baseline"] for r in rr if r["ci_hi"] < 0],
                      "interval_includes_zero": [r["baseline"] for r in rr if r["ci_lo"] <= 0 <= r["ci_hi"]], "n_baselines": len(rr)}
            n1[dr]["verdict"] = "supported" if len(n1[dr]["significantly_better_than"]) == len(rr) else ("contradicted" if n1[dr]["significantly_worse_than"] else "not supported")
        ins = res.get("in_site_cost_vs_GB-native", {}).get("N1")
        h1["N1"] = {"by_direction": n1, **({"in_site_mean_delta": ins["mean_in_site_delta"], "in_site_criterion_met": bool(ins["mean_in_site_delta"] >= -thr)} if ins else {})}
    natural = [h1.get("N1", {}).get("by_direction", {}), h1.get("N2", {}).get("all_nine", {}), h1.get("C", {}).get("all_nine", {})]
    verd = [all(v.get("verdict") == "supported" for v in natural[0].values()) if natural[0] else False, natural[1].get("verdict") == "supported", natural[2].get("verdict") == "supported"]
    ins_ok = all(h1.get(k, {}).get("in_site_criterion_met", False) for k in ("N1", "N2", "C") if k in h1)
    out["H1"] = {"per_testbed": h1, "supported_on_N1_N2_C_conjunction": bool(all(verd) and ins_ok), "per_testbed_flags": dict(zip(["N1", "N2", "C"], verd)), "in_site_criterion_met_everywhere": bool(ins_ok)}
    d = res.get("diagnostic_spearman", {}); key = "pooled(N2+N3+C)|GB-native"
    out["H2"] = {"primary_key": key, **d.get(key, {}), "supported": bool(d.get(key, {}).get("lo", -1) is not None and d.get(key, {}).get("lo", -1) > 0.2), "threshold_lower_ci": 0.2}
    h3 = {}
    for sc in ("SC3", "SC4"):
        recs = pt.get(f"C:{sc}", []); r = [x for x in recs if x["baseline"] == "GB-MCAR"]
        if r: h3[sc] = {"mean_delta_MRM_minus_MCAR": r[0]["mean_delta"], "p_holm": r[0]["p_holm"], "wilcoxon_p": r[0]["wilcoxon_p"], "supported": bool(r[0]["mean_delta"] > 0 and r[0]["p_holm"] < 0.05)}
    out["H3"] = {**h3, "supported": bool(h3 and all(v["supported"] for v in h3.values()))}
    return out


def run_analysis(cfg, log=print):
    odir = out_dir(cfg, "results"); res = {}
    df = load_results(cfg)
    if df.empty:
        log("no results to analyse"); return
    df.to_csv(odir / "raw_results.csv", index=False)
    summ = summarize(df); summ.to_csv(odir / "summary_by_testbed_method.csv", index=False)
    seed_sd_table(df).to_csv(odir / "seed_sd_by_testbed_method.csv", index=False)
    metrics = {tb: {r["method"]: {k: (None if pd.isna(v) else float(v)) for k, v in r.items() if k not in ("testbed", "method")}
                    for _, r in summ[summ.testbed == tb].iterrows()} for tb in summ.testbed.unique()}
    write_json(metrics, odir / "metrics.json")
    # ---- RQ1 / RQ3: paired tests per testbed (and per scenario family in C)
    pv = {}
    for tb in ("N2", "N3", "C"):
        if (df.testbed == tb).any():
            pv[tb] = paired_vs_ref(unit_wide(df, tb, kinds=["main"]), n_boot=cfg["bootstrap"]["n_resamples"])
    if (df.testbed == "C").any():
        d = df[(df.testbed == "C") & (df.kind == "main")]
        for sc in sorted(d.scenario.dropna().unique()):
            W = d[d.scenario == sc].groupby(["unit", "method"])["auroc_cross"].mean().unstack("method")
            pv[f"C:{sc}"] = paired_vs_ref(W, n_boot=cfg["bootstrap"]["n_resamples"])
        W = unit_wide(df, "C", kinds=["main"], methods=[REF] + BASELINES)
        res["friedman_nemenyi_C"] = friedman_nemenyi(W)
    for tb in ("N2", "N3"):
        if (df.testbed == tb).any():
            res[f"friedman_nemenyi_{tb}"] = friedman_nemenyi(unit_wide(df, tb, kinds=["main"], methods=[REF] + BASELINES))
    res["paired_tests"] = {k: v.to_dict("records") for k, v in pv.items()}
    # ---- in-site cost of robustness (success criterion: median in-site loss vs GB-native <= 0.005)
    ins = {}
    for tb in df.testbed.unique():
        W = unit_wide(df, tb, "auroc_in", kinds=["main"])
        if REF in W and "GB-native" in W:
            d = (W[REF] - W["GB-native"]).dropna(); ins[tb] = {"median_in_site_delta": float(d.median()), "mean_in_site_delta": float(d.mean()), "n_units": int(len(d))}
    res["in_site_cost_vs_GB-native"] = ins
    # ---- RQ2: diagnostic
    diag = {}
    for tb in df.testbed.unique():
        for m in ("GB-native", "GB-presence", "GB-MRM"):
            d = df[(df.testbed == tb) & (df.method == m) & (df.kind == "main")].groupby("unit")[["mtrs", "degradation"]].mean()
            diag[f"{tb}|{m}"] = spearman_ci(d["mtrs"], d["degradation"], cfg["bootstrap"]["n_resamples"])
    for m in ("GB-native", "GB-presence", "GB-MRM"):
        d = df[(df.method == m) & (df.kind == "main") & df.testbed.isin(["N2", "N3", "C"])].groupby(["testbed", "unit"])[["mtrs", "degradation"]].mean()
        diag[f"pooled(N2+N3+C)|{m}"] = spearman_ci(d["mtrs"], d["degradation"], cfg["bootstrap"]["n_resamples"])
    # POST HOC (A9 section of PREREGISTRATION.md): the same pooled correlation without the two label-informative scenarios, whose shift is an
    # *association* shift that a rate-only transplant cannot see by construction
    for m in ("GB-native", "GB-presence", "GB-MRM"):
        d = df[(df.method == m) & (df.kind == "main") & df.testbed.isin(["N2", "N3", "C"]) & ~df.scenario.isin(["SC3", "SC4"])].groupby(["testbed", "unit"])[["mtrs", "degradation"]].mean()
        diag[f"pooled-without-SC3-SC4(N2+N3+C)|{m}"] = spearman_ci(d["mtrs"], d["degradation"], cfg["bootstrap"]["n_resamples"])
    if (df.testbed == "C").any():                                # by scenario family: where is the diagnostic blind?
        for sc in sorted(df[df.testbed == "C"].scenario.dropna().unique()):
            d = df[(df.testbed == "C") & (df.method == "GB-native") & (df.kind == "main") & (df.scenario == sc)].groupby("unit")[["mtrs", "degradation"]].mean()
            diag[f"C:{sc}|GB-native"] = {**spearman_ci(d["mtrs"], d["degradation"], 1000), "mean_mtrs": float(d["mtrs"].mean()), "mean_degradation": float(d["degradation"].mean())}
    res["diagnostic_spearman"] = diag
    # ---- N1: how much of the realised cross-site loss can the measurement-rate component (MTRS) account for?  (descriptive, post-hoc framing of pre-registered quantities)
    dec = {}
    d1 = df[(df.testbed == "N1") & (df.kind == "main")]
    for dr in sorted(d1.setting.unique()):
        for m in sorted(d1.method.unique()):
            x = d1[(d1.setting == dr) & (d1.method == m)]
            dec[f"{dr}|{m}"] = {"mean_degradation": float(x.degradation.mean()), "mean_mtrs": float(x.mtrs.mean()),
                                "rate_component_share": float(x.mtrs.mean() / x.degradation.mean()) if x.degradation.mean() > 0 else None}
    res["n1_rate_component"] = dec
    # ---- RQ5: N1 robustness sweeps as paired differences to GB-native over the (direction, seed) cells
    rob = {}
    fs, ft = odir / "raw_results_N1_robust_severity.csv", odir / "raw_results_N1_robust_trainsize.csv"
    for fpath, keycols, tag in ((fs, ["perturbation", "level"], "sev"), (ft, ["train_fraction"], "size")):
        if not fpath.exists(): continue
        r = pd.read_csv(fpath); r["dir"] = r["setting"].str.split("|").str[0]
        w = r.pivot_table(index=keycols + ["dir", "seed"], columns="method", values="auroc_cross").reset_index()
        for key, g in w.groupby(keycols):
            key = key if isinstance(key, tuple) else (key,)
            for m in [c for c in w.columns if c in ("GB-MRM", "GB-MCAR", "GB-presence")]:
                d = (g[m] - g["GB-native"]).dropna().to_numpy()
                rob[f"{tag}|" + "|".join(str(k) for k in key) + f"|{m}"] = {"mean_delta_vs_native": float(d.mean()), "win_rate": float(np.mean(d > 0)), "n": int(len(d)),
                                                                       "mean_auroc": float(g[m].mean()), "native_auroc": float(g["GB-native"].mean())}
    res["n1_robustness_vs_native"] = rob
    # ---- POST HOC sensitivity (review round 2): the units of N2 / N3 / C are not independent (pairs share a source site or station; the 7 scenarios of C share a dataset),
    #      so repeat the paired comparison with the *cluster* as the unit of resampling (N2, N3: source site; C: dataset)
    clus = {}
    rngc = np.random.default_rng(BOOT_SEED + 1)
    for tb, cl_of in (("N2", lambda u: str(u).split("->")[0]), ("N3", lambda u: str(u).split("->")[0]), ("C", lambda u: str(u).split("|")[0])):
        if not (df.testbed == tb).any():
            continue
        W = unit_wide(df, tb, kinds=["main"]); cl = np.array([cl_of(u) for u in W.index]); names = sorted(set(cl)); node = {"n_clusters": len(names)}
        rows = []
        for b in BASELINES:
            if b not in W or REF not in W:
                continue
            dl = (W[REF] - W[b]).to_numpy(); ok = ~np.isnan(dl); dl, c2 = dl[ok], cl[ok]
            idx = {c: np.where(c2 == c)[0] for c in names}
            boots = []
            for _ in range(cfg["bootstrap"]["n_resamples"]):
                pick = rngc.integers(0, len(names), len(names)); sel = np.concatenate([idx[names[i]] for i in pick]); boots.append(dl[sel].mean())
            cm = np.array([dl[idx[c]].mean() for c in names])
            p = float(stats.wilcoxon(cm).pvalue) if (len(names) >= 8 and np.any(cm != 0)) else float("nan")
            rows.append({"baseline": b, "mean_delta": float(dl.mean()), "ci_lo": float(np.percentile(boots, 2.5)), "ci_hi": float(np.percentile(boots, 97.5)),
                         "clusters_favouring_ref": int((cm > 0).sum()), "wilcoxon_p_cluster_means": p})
        ps = np.array([r["wilcoxon_p_cluster_means"] for r in rows], float)
        if np.isfinite(ps).all():
            for r, ph in zip(rows, multipletests(ps, method="holm")[1]):
                r["p_holm"] = float(ph)
        node["by_baseline"] = {r["baseline"]: r for r in rows}; clus[tb] = node
    res["cluster_sensitivity"] = clus
    # ---- POST HOC sensitivity (review round 3): C datasets whose clean test rows often have an exact duplicate in the training split
    try:
        lk = json.load(open(Path(__file__).resolve().parents[3] / "supplementary" / "leakage_checks.json"))
        dupfrac = lk["c_test_rows_with_exact_duplicate_in_train"]; THR = 0.05
        if (df.testbed == "C").any():
            W = unit_wide(df, "C", kinds=["main"]); ds = W.index.map(lambda u: str(u).split("|")[0])
            sens = {"threshold": THR, "datasets_with_duplicates": sorted(k for k, v in dupfrac.items() if v >= THR)}
            for tag, mask in (("all", np.ones(len(W), bool)), ("without_duplicate_datasets", np.array([dupfrac.get(d, 0) < THR for d in ds])),
                              ("only_duplicate_datasets", np.array([dupfrac.get(d, 0) >= THR for d in ds]))):
                Wm = W[mask]; node = {"n_units": int(len(Wm))}
                for b in [m for m in ("GB-native", "GB-MCAR", "GB-impute", "GB-presence") if m in Wm]:
                    dlt = (Wm[REF] - Wm[b]).dropna()
                    node[b] = {"mean_delta": float(dlt.mean()), "wilcoxon_p": float(stats.wilcoxon(dlt).pvalue) if (dlt != 0).any() else 1.0,
                               "win_rate": float((dlt > 0).mean())}
                sens[tag] = node
            res["c_duplicate_sensitivity"] = sens
    except Exception as e:
        log(f"duplicate sensitivity skipped: {e!r}")
    # ---- A10 (POST HOC, exploratory): early stopping on a masked validation set; i.i.d. tabular testbeds only (N2, C)
    mv = {}
    for tb in ("N2", "C"):
        d = df[df.testbed == tb]
        if not d.method.isin(["MRM-mval", "MCAR-mval"]).any():
            continue
        W = d.groupby(["unit", "method"])["auroc_cross"].mean().unstack("method"); Wi = d.groupby(["unit", "method"])["auroc_in"].mean().unstack("method")
        names = [m for m in ("GB-native", "GB-MCAR", "GB-MRM", "MRM-mval", "MCAR-mval") if m in W]
        node = {"n_units": int(len(W)), "mean_cross": {m: float(W[m].mean()) for m in names}, "mean_in_site": {m: float(Wi[m].mean()) for m in names}, "pairs": {}}
        cl = np.array([str(u).split("|")[0] if tb == "C" else str(u).split("->")[0] for u in W.index])
        for a, b in (("MRM-mval", "GB-MRM"), ("MCAR-mval", "GB-MCAR"), ("MRM-mval", "GB-native"), ("MCAR-mval", "GB-native"), ("MRM-mval", "MCAR-mval")):
            if a not in W or b not in W:
                continue
            dl = (W[a] - W[b]).dropna(); cm = dl.groupby(cl[[W.index.get_loc(i) for i in dl.index]]).mean()
            node["pairs"][f"{a}|{b}"] = {"mean_delta": float(dl.mean()), "wilcoxon_p": float(stats.wilcoxon(dl).pvalue) if (dl != 0).any() else 1.0,
                                         "win_rate": float((dl > 0).mean()), "clusters_favouring_first": int((cm > 0).sum()), "n_clusters": int(len(cm))}
        mv[tb] = node
    res["masked_validation"] = mv
    # ---- N1 paired cluster bootstrap
    try:
        cbf = odir / "n1_cluster_bootstrap.csv"; src_files = [odir / "raw_results_N1_main.csv"] + list((odir / "preds").glob("N1_*.npz"))
        if cbf.exists() and cbf.stat().st_mtime > max(p.stat().st_mtime for p in src_files):
            cb = pd.read_csv(cbf); log("[stats] N1 cluster bootstrap: reusing cached table (inputs unchanged)")
        else:
            cb = n1_cluster_bootstrap(cfg, log=log); cb.to_csv(cbf, index=False)
        res["n1_cluster_bootstrap"] = cb.to_dict("records")
    except Exception as e:
        log(f"N1 cluster bootstrap skipped: {e!r}")
    # ---- ablations (RQ4): MRM variants vs full MRM, per testbed with paired tests
    abl_names = [m for m in df.method.unique() if m.startswith("MRM-") and not m.endswith("-mval")]
    ab = {}
    for tb in ("N1", "N2", "C"):
        d = df[(df.testbed == tb) & df.method.isin([REF] + abl_names + ["GB-MCAR", "GB-native"])]
        if d.empty: continue
        W = d.groupby(["unit", "method"])["auroc_cross"].mean().unstack("method")
        if tb == "N1":
            ab[tb] = {"mean_auroc_cross": W.mean().to_dict(), "units": list(W.index)}
        else:
            ab[tb] = {"mean_auroc_cross": W.mean().to_dict(),
                      "paired_vs_full": paired_vs_ref(W, ref=REF, baselines=[m for m in W.columns if m != REF], n_boot=cfg["bootstrap"]["n_resamples"]).to_dict("records")}
    res["ablation"] = ab
    res["hypotheses"] = evaluate_hypotheses(res, cfg); write_json(res["hypotheses"], odir / "hypotheses.json")
    write_json(res, odir / "statistics.json")
    log(f"[stats] wrote {odir/'statistics.json'}")
    from .followup import run_followup_analysis          # stage 2 (A11): separate output files, never mixed into the stage-1 statistics
    run_followup_analysis(cfg, log=log)
    from .stage3 import run_stage3_analysis              # stage 3 (A14/A15): permutation-calibrated ARS and held-out replication
    run_stage3_analysis(cfg, log=log)
    from .stage4 import run_stage4_analysis              # stage 4 (A17/A18): consensus-presence masking
    run_stage4_analysis(cfg, log=log)
    return res
