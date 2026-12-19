"""All manuscript tables, generated from result files (CSV + Markdown + LaTeX)."""
from __future__ import annotations

import json
import traceback

import numpy as np
import pandas as pd

from ..utils import data_root, out_dir

ORDER = ["LR-imp", "MLP-imp", "XGB-native", "CatBoost-native", "GB-native", "GB-presence", "GB-impute", "GB-MCAR", "GB-IW", "GB-MRM"]


def _md(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]; lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r.to_list()) + " |")
    return "\n".join(lines)


def emit(cfg, df: pd.DataFrame, name: str, caption: str):
    d = out_dir(cfg, "tables"); df.to_csv(d / f"{name}.csv", index=False)
    (d / f"{name}.md").write_text(f"**{caption}**\n\n{_md(df)}\n")
    (d / f"{name}.tex").write_text(df.to_latex(index=False, na_rep="", escape=True, caption=caption, label=f"tab:{name}", float_format=lambda v: f"{v:.3f}"))
    return df


def f3(x, n=3):
    return "" if pd.isna(x) else f"{x:.{n}f}"


def pm(m, s, n=3):
    return "" if pd.isna(m) else (f"{m:.{n}f} ± {s:.{n}f}" if not pd.isna(s) else f"{m:.{n}f}")


def pfmt(p):
    return "" if pd.isna(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def _load(cfg):
    d = out_dir(cfg, "results")
    df = pd.read_csv(d / "raw_results.csv") if (d / "raw_results.csv").exists() else pd.DataFrame()
    st = json.load(open(d / "statistics.json")) if (d / "statistics.json").exists() else {}
    return df, st, d


def t_methods(cfg):
    rows = [("LR-imp", "Logistic regression, median-imputed values + presence block", "no", "no"),
            ("MLP-imp", "2 x 128 ReLU MLP, same inputs, early stopping on source validation", "no", "no"),
            ("XGB-native", "XGBoost, native missing-value routing, value block only", "no", "no"),
            ("CatBoost-native", "CatBoost, missing values as minimum, value block only", "no", "no"),
            ("GB-native", "LightGBM, native missing-value routing, value block only (reference baseline)", "no", "no"),
            ("GB-presence", "GB-native + presence block (indicators / time-since / counts)", "no", "no"),
            ("GB-impute", "LightGBM on median-imputed values (no indicators)", "no", "no"),
            ("GB-MCAR", "GB-native trained on original + K = 3 MCAR-masked copies (rate ~ U(0, 0.5))", "no", "no"),
            ("GB-IW", "GB-native with importance weights on missingness patterns from a source-vs-target domain classifier", "yes: unlabelled target presence features", "no"),
            ("GB-MRM (proposed)", "GB-native trained on original + K = 3 copies masked by a randomly drawn mechanism (MCAR / MAR / MNAR-self / block), events masked before feature rebuild", "no", "no")]
    return emit(cfg, pd.DataFrame(rows, columns=["Method", "Description", "Uses target data?", "Uses target labels?"]), "table00_methods", "Compared methods")


def t_testbeds(cfg):
    from ..data import tabular
    from ..data.sepsis import load_sepsis_site
    root = data_root(cfg); rows = []
    for s in "AB":
        T = load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays"))
        rows.append({"Testbed": "N1 sepsis (PhysioNet/CinC 2019)", "Site": f"Hospital {s}", "Units": f"{len(np.unique(T.groups)):,} stays",
                     "Rows (ICU-hours)": f"{len(T):,}", "Positive rate": f"{T.y.mean()*100:.2f}%", "Variables": T.d, "Mean observation rate": f3(T.observed_rate().mean())})
    for s, T in tabular.load_heart(root).items():
        rows.append({"Testbed": "N2 heart disease (UCI)", "Site": s, "Units": f"{len(T):,} patients", "Rows (ICU-hours)": f"{len(T):,}",
                     "Positive rate": f"{T.y.mean()*100:.1f}%", "Variables": T.d, "Mean observation rate": f3(T.observed_rate().mean())})
    air = tabular.load_air(root, cfg); sp = {s: tabular.split_air(air[s], cfg) for s in sorted(air)}
    obs = np.array([sp[s][2].observed_rate().mean() for s in sp]); n = np.array([len(sp[s][2]) for s in sp]); pr = np.array([sp[s][2].y.mean() for s in sp])
    rows.append({"Testbed": "N3 air quality (low-shift control)", "Site": "12 stations (test window)", "Units": f"{int(n.sum()):,} hours", "Rows (ICU-hours)": f"{n.min():,}–{n.max():,} per station",
                 "Positive rate": f"{pr.min()*100:.1f}–{pr.max()*100:.1f}%", "Variables": sp[sorted(sp)[0]][2].d, "Mean observation rate": f"{obs.min():.3f}–{obs.max():.3f}"})
    from ..data import icu2012
    icu = icu2012.load_icu(root); n4 = np.array([len(T) for T in icu.values()]); d4 = np.array([T.y.mean() for T in icu.values()]); ob = np.array([T.observed_rate().mean() for T in icu.values()])
    rows.append({"Testbed": "N4 ICU units (PhysioNet/CinC 2012)", "Site": "4 unit types (CCU, CSRU, MICU, SICU)", "Units": f"{int(n4.sum()):,} stays", "Rows (ICU-hours)": f"{n4.min():,}–{n4.max():,} per unit",
                 "Positive rate": f"{d4.min()*100:.1f}–{d4.max()*100:.1f}%", "Variables": next(iter(icu.values())).d, "Mean observation rate": f"{ob.min():.3f}–{ob.max():.3f}"})
    for rec in tabular.select_openml_tasks(root, cfg)[: cfg["data"]["controlled"]["n_datasets"]]:
        T = tabular.load_openml(root, rec, cfg["data"]["controlled"]["max_rows"])
        rows.append({"Testbed": "C series (OpenML task %s)" % rec["id"], "Site": rec["name"], "Units": f"{len(T):,} rows", "Rows (ICU-hours)": f"{len(T):,}",
                     "Positive rate": f"{min(T.y.mean(), 1-T.y.mean())*100:.1f}% (minority)", "Variables": T.d, "Mean observation rate": "1.000 (before injection)"})
    return emit(cfg, pd.DataFrame(rows).rename(columns={"Rows (ICU-hours)": "Rows"}), "table01_testbeds", "Testbeds used in the study")


def t_main(cfg):
    df, st, _ = _load(cfg); d = df[df.kind == "main"]; rows = []
    for tb, lab in [("N1", "N1 sepsis"), ("N2", "N2 heart"), ("N3", "N3 air (control)"), ("C", "C injected")]:
        x = d[d.testbed == tb]
        if x.empty: continue
        u = x.groupby(["unit", "method"])[["auroc_cross", "auroc_in", "degradation", "auprc_cross", "brier_cross", "ece_cross"]].mean().reset_index()
        for m in ORDER:
            y = u[u.method == m]
            if y.empty: continue
            rows.append({"Testbed": lab, "Method": m, "Cross-site AUROC": pm(y.auroc_cross.mean(), y.auroc_cross.std()), "In-site AUROC": pm(y.auroc_in.mean(), y.auroc_in.std()),
                         "AUROC loss": pm(y.degradation.mean(), y.degradation.std()), "AUPRC (cross)": pm(y.auprc_cross.mean(), y.auprc_cross.std()),
                         "Brier (cross)": pm(y.brier_cross.mean(), y.brier_cross.std(), 4), "ECE (cross)": pm(y.ece_cross.mean(), y.ece_cross.std(), 4), "Units": len(y)})
    return emit(cfg, pd.DataFrame(rows), "table02_main_results", "Main results: mean ± SD over units of the seed-averaged metric (units: N1 = 2 directions, N2 = 12 site pairs, N3 = 132 station pairs, C = dataset × scenario)")


def t_paired(cfg):
    _, st, _ = _load(cfg); rows = []
    for k, recs in st.get("paired_tests", {}).items():
        for r in recs:
            rows.append({"Family": k, "Baseline": r["baseline"], "Units": r["n_units"], "Mean Δ AUROC [95% CI]": f"{r['mean_delta']:+.4f} [{r['mean_ci_lo']:+.4f}, {r['mean_ci_hi']:+.4f}]",
                         "Median Δ": f"{r['median_delta']:+.4f}", "Win rate": f"{r['win_rate']*100:.0f}%", "Rank-biserial r": f"{r['rank_biserial']:+.2f}",
                         "Wilcoxon p": pfmt(r["wilcoxon_p"]), "Holm p": pfmt(r["p_holm"])})
    return emit(cfg, pd.DataFrame(rows), "table03_paired_tests", "GB-MRM minus baseline, cross-site AUROC: paired two-sided Wilcoxon tests, Holm-adjusted over the nine baselines within each family")


def t_n1_bootstrap(cfg):
    _, st, _ = _load(cfg); cb = pd.DataFrame(st.get("n1_cluster_bootstrap", []))
    if cb.empty: return None
    cb = cb.assign(**{"Δ AUROC [95% CI]": cb.apply(lambda r: f"{r.delta_mean_over_seeds:+.4f} [{r.ci_lo:+.4f}, {r.ci_hi:+.4f}]", axis=1), "p (bootstrap)": cb.p_boot_two_sided.map(pfmt)})
    return emit(cfg, cb[["direction", "baseline", "Δ AUROC [95% CI]", "p (bootstrap)", "n_seeds", "B"]].rename(columns={"direction": "Direction", "baseline": "Baseline"}),
                "table04_n1_cluster_bootstrap", "N1: paired stay-level cluster bootstrap of the cross-site AUROC difference GB-MRM − baseline (resampling hospital-B stays; averaged over seeds)")


def t_ablation(cfg):
    df, st, _ = _load(cfg); ab = st.get("ablation", {}); rows = []
    for tb, v in ab.items():
        m = pd.Series(v["mean_auroc_cross"]); pv = {r["baseline"]: r for r in v.get("paired_vs_full", [])}
        for k in m.sort_values(ascending=False).index:
            r = pv.get(k); rows.append({"Testbed": tb, "Variant": k, "Mean cross AUROC": f3(m[k], 4), "Δ vs full GB-MRM": f"{m[k]-m.get('GB-MRM', np.nan):+.4f}",
                                        "Holm p (paired)": pfmt(r["p_holm"]) if r else ""})
    return emit(cfg, pd.DataFrame(rows), "table05_ablation", "Ablations of the MRM design (mean cross-site AUROC over units; Holm-adjusted Wilcoxon p versus full GB-MRM; N1 has two units so no test is reported)")


def t_robust(cfg):
    _, _, d = _load(cfg); out = []
    f1 = d / "raw_results_N1_robust_severity.csv"
    if f1.exists():
        r = pd.read_csv(f1).groupby(["perturbation", "level", "method"]).auroc_cross.mean().unstack("method")
        r = r.reset_index().rename(columns={"perturbation": "Perturbation", "level": "Level"}); cols = [c for c in ["GB-native", "GB-presence", "GB-MCAR", "GB-MRM"] if c in r]
        r[cols] = r[cols].map(lambda v: f3(v, 4)); out.append(emit(cfg, r, "table06_robustness_severity", "N1 robustness: cross-site AUROC (mean over seeds and both directions) under additional deployment-time perturbation of the target hospital"))
    f2 = d / "raw_results_N1_robust_trainsize.csv"
    if f2.exists():
        r = pd.read_csv(f2).groupby(["train_fraction", "method"]).auroc_cross.mean().unstack("method").reset_index()
        cols = [c for c in r.columns if c != "train_fraction"]; r[cols] = r[cols].map(lambda v: f3(v, 4)); out.append(emit(cfg, r, "table07_robustness_trainsize", "N1: cross-site AUROC versus fraction of source training stays (mean over seeds and both directions)"))
    return out


def t_tuned(cfg):
    _, _, d = _load(cfg); f = d / "raw_results_tuned.csv"
    if not f.exists(): return None
    t = pd.read_csv(f); u = t.groupby(["testbed", "setting", "method"]).agg(auroc_cross=("auroc_cross", "mean"), auroc_in=("auroc_in", "mean")).reset_index()
    W = u.pivot_table(index=["testbed", "setting"], columns="method", values="auroc_cross"); rows = []
    from scipy import stats
    for tb, w in W.groupby(level=0):
        row = {"Testbed": tb, "Units": len(w)}
        for m in ["GB-native", "GB-MCAR", "GB-MRM"]:
            if m in w: row[f"{m} (tuned)"] = f3(w[m].mean(), 4)
        if "GB-MRM" in w and "GB-native" in w:
            diff = (w["GB-MRM"] - w["GB-native"]).dropna(); row["Δ MRM − native"] = f"{diff.mean():+.4f}"
            row["Wilcoxon p"] = pfmt(stats.wilcoxon(diff).pvalue) if (diff != 0).any() and len(diff) > 5 else ""
        rows.append(row)
    return emit(cfg, pd.DataFrame(rows), "table08_tuned_baselines", "Tuned-baseline check: 12-configuration random search per method, configuration chosen on source-validation AUROC only")


def t_efficiency(cfg):
    df, _, _ = _load(cfg); d = df[(df.testbed == "N1") & (df.kind == "main")]
    # NB: the stored column latency_ms_per_1k holds SECONDS per 1,000 rows (historical name); it is displayed in ms below
    g = d.groupby("method").agg(fit=("fit_time_s", "mean"), lat=("latency_ms_per_1k", "mean"), trees=("n_trees", "mean"), params=("n_params", "mean"), rows=("n_train_rows", "mean")).reindex(ORDER).dropna(how="all")
    out = pd.DataFrame({"Method": g.index, "Training rows (mean)": g.rows.map(lambda v: f"{v:,.0f}"), "Fit time (s)": g.fit.map(lambda v: f3(v, 1)), "Latency (ms / 1,000 rows)": g.lat.map(lambda v: f3(v * 1000.0, 2)),
                        "Trees": g.trees.map(lambda v: "" if pd.isna(v) else f"{v:.0f}"), "Parameters": g.params.map(lambda v: "" if pd.isna(v) else f"{v:,.0f}")})
    return emit(cfg, out, "table09_efficiency", "Computational cost on N1 (4 CPU cores, no GPU; mean over seeds and directions)")


def t_diag(cfg):
    _, st, _ = _load(cfg); rows = []
    for k, v in st.get("diagnostic_spearman", {}).items():
        sub, mod = k.split("|", 1)
        if v.get("n", 0) < 5: continue                       # N1 has only two (direction) units: no correlation can be computed
        rows.append({"Subset": sub, "Model": mod, "n": v.get("n"), "Spearman ρ": f3(v.get("rho"), 2), "95% CI": f"[{f3(v.get('lo'), 2)}, {f3(v.get('hi'), 2)}]" if not pd.isna(v.get("lo", np.nan)) else "", "p": pfmt(v.get("p", np.nan))})
    return emit(cfg, pd.DataFrame(rows), "table10_diagnostic", "MTRS versus realised cross-site AUROC loss (Spearman correlation across units, percentile-bootstrap CI)")


def t_hypotheses(cfg):
    _, st, _ = _load(cfg); h = st.get("hypotheses", {}); rows = []
    if not h: return None
    h1 = h["H1"]["per_testbed"]
    for dr, v in h1.get("N1", {}).get("by_direction", {}).items():
        rows.append({"Hypothesis": "H1 natural shift, N1 " + dr.replace("->", "→"), "Pre-registered criterion": "CI of paired AUROC difference > 0 vs every baseline (9)",
                     "Result": f"better than {len(v['significantly_better_than'])}/{v['n_baselines']}; interval includes 0 for {len(v['interval_includes_zero'])}; worse than {len(v['significantly_worse_than'])}", "Verdict": v["verdict"]})
    for tb, lab in (("N2", "H1 natural shift, N2"), ("C", "H1 controlled shift, C (all scenarios pooled)"), ("N3", "Control, N3 (no harm expected)")):
        if tb in h1:
            a, b = h1[tb]["all_nine"], h1[tb]["excluding_GB-IW"]
            rows.append({"Hypothesis": lab, "Pre-registered criterion": "Holm p < 0.05 and Δ > 0 vs every baseline (9)", "Result": f"better than {len(a['significantly_better_than'])}/{a['n_baselines']}, worse than {len(a['significantly_worse_than'])}; without GB-IW: better than {len(b['significantly_better_than'])}/{b['n_baselines']}", "Verdict": a["verdict"]})
    for tb in ("N1", "N2", "C", "N3"):
        if tb in h1 and ("in_site_criterion_met" in h1[tb]):
            d = h1[tb].get("in_site_median_delta", h1[tb].get("in_site_mean_delta"))
            rows.append({"Hypothesis": f"H1 in-site cost, {tb}", "Pre-registered criterion": "median in-site AUROC change vs GB-native ≥ −0.005", "Result": f"{d:+.4f}", "Verdict": "met" if h1[tb]["in_site_criterion_met"] else "not met"})
    h2 = h["H2"]; rows.append({"Hypothesis": "H2 diagnostic (pooled N2+N3+C, GB-native)", "Pre-registered criterion": "lower 95% CI of Spearman ρ > 0.2", "Result": f"ρ = {h2.get('rho', float('nan')):.2f} [{h2.get('lo', float('nan')):.2f}, {h2.get('hi', float('nan')):.2f}], n = {h2.get('n')}", "Verdict": "supported" if h2.get("supported") else "not supported"})
    for sc in ("SC3", "SC4"):
        v = h["H3"].get(sc)
        if v: rows.append({"Hypothesis": f"H3 MRM vs MCAR-only masking, {sc}", "Pre-registered criterion": "Δ > 0 and Holm p < 0.05", "Result": f"Δ = {v['mean_delta_MRM_minus_MCAR']:+.4f}, Holm p {pfmt(v['p_holm'])}", "Verdict": "supported" if v["supported"] else "not supported"})
    return emit(cfg, pd.DataFrame(rows), "table12_hypotheses", "Pre-registered hypotheses and their machine-evaluated verdicts")


def t_decomp(cfg):
    _, st, _ = _load(cfg); dec = st.get("n1_rate_component", {}); rows = []
    for k, v in dec.items():
        dr, m = k.split("|")
        if m in ("GB-native", "GB-presence", "GB-MCAR", "GB-MRM", "GB-IW"):
            rows.append({"Direction": dr.replace("->", "→"), "Method": m, "Realised AUROC loss": f3(v["mean_degradation"], 4), "MTRS (rate component)": f3(v["mean_mtrs"], 4),
                         "MTRS / loss": "" if v["rate_component_share"] is None else f"{v['rate_component_share']*100:.0f}%"})
    return emit(cfg, pd.DataFrame(rows), "table13_n1_rate_component", "N1: realised cross-site AUROC loss (in-site minus cross-site) and the part that a rate-matched mask transplant (MTRS) reproduces")


def t_cluster(cfg):
    _, st, _ = _load(cfg); cs = st.get("cluster_sensitivity", {}); rows = []
    for tb, lab in (("N2", "N2 heart (4 source sites)"), ("N3", "N3 air (12 source stations)"), ("C", "C injected (12 datasets)")):
        node = cs.get(tb)
        if not node: continue
        for b, r in node["by_baseline"].items():
            ph = r.get("p_holm")
            rows.append({"Testbed (clusters)": lab, "Baseline": b, "Mean Δ (GB-MRM − baseline)": f3(r["mean_delta"], 4), "95% cluster-bootstrap CI": f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]",
                         "Clusters favouring GB-MRM": f"{r['clusters_favouring_ref']}/{node['n_clusters']}", "Holm p (Wilcoxon on cluster means)": "n/a (<8 clusters)" if ph is None else ("<0.001" if ph < 0.001 else f"{ph:.3f}")})
    return emit(cfg, pd.DataFrame(rows), "table14_cluster_sensitivity", "Cluster-level sensitivity analysis (post hoc): the resampling unit is the source site (N2), the source station (N3) or the dataset (C) instead of the individual pair or dataset × scenario unit")


def t_maskedval(cfg):
    _, st, _ = _load(cfg); mv = st.get("masked_validation", {}); rows = []
    for tb, lab in (("N2", "N2 heart (12 pairs)"), ("C", "C injected (84 units)")):
        node = mv.get(tb)
        if not node: continue
        for m in ("GB-native", "GB-MCAR", "MCAR-mval", "GB-MRM", "MRM-mval"):
            if m in node["mean_cross"]:
                ref = {"MCAR-mval": "GB-MCAR", "MRM-mval": "GB-MRM"}.get(m); pr = node["pairs"].get(f"{m}|{ref}") if ref else None
                rows.append({"Testbed": lab, "Variant": m, "Early stopping on": "masked validation" if m.endswith("mval") else "unmasked validation",
                             "Mean cross AUROC": f3(node["mean_cross"][m], 4), "Mean in-site AUROC": f3(node["mean_in_site"][m], 4),
                             "Δ vs same recipe, unmasked validation": "" if pr is None else f"{pr['mean_delta']:+.4f}", "Wilcoxon p (unadjusted)": "" if pr is None else pfmt(pr["wilcoxon_p"])})
    return emit(cfg, pd.DataFrame(rows), "table15_masked_validation", "Post hoc (A10): early stopping on a masked validation set (unmasked rows plus three masked copies) for the i.i.d. tabular testbeds; paired differences to the same recipe with unmasked early stopping, unadjusted Wilcoxon p")


def t_scenarios(cfg):
    df, _, _ = _load(cfg); d = df[(df.testbed == "C") & (df.kind == "main")]
    if d.empty: return None
    W = d.groupby(["scenario", "method"]).auroc_cross.mean().unstack("method"); cols = [m for m in ORDER if m in W]
    W = W[cols].reset_index(); W[cols] = W[cols].map(lambda v: f3(v, 4))
    return emit(cfg, W.rename(columns={"scenario": "Scenario"}), "table11_c_scenarios", "C series: mean cross-site AUROC per injected scenario (mean over the 12 datasets and seeds). SC0 = no shift; SC1 = missing-rate increase; SC2 = MCAR→MAR; SC3/SC4 = label-informative presence; SC5 = block outage")


# ------------------------------------------------------------------------------------------------ stage 2 (PREREGISTRATION A11)
S2 = ["GB-native", "GB-presence", "GB-MCAR", "GB-MRM", "GB-ABM", "GB-ABM-pure"]


def _fu(cfg):
    d = out_dir(cfg, "results"); f, r = d / "statistics_followup.json", d / "raw_results_followup_all.csv"
    if not f.exists() or not r.exists():
        return None, None
    return json.load(open(f)), pd.read_csv(r)


def _mean_rows(fu, sel, col):
    g = fu[sel].groupby(["unit", "method"])[col].mean().unstack("method")
    return {m: g[m].mean() for m in S2 if m in g}


def t_s2_main(cfg):
    st, fu = _fu(cfg)
    if st is None: return None
    rows = []
    groups = [("N1 A→B", (fu.testbed == "N1") & (fu.setting == "A->B")), ("N1 B→A", (fu.testbed == "N1") & (fu.setting == "B->A")), ("N2 (12 site pairs)", fu.testbed == "N2"),
              ("N3 (132 station pairs)", fu.testbed == "N3"), ("C, scenarios without informative presence (60 units)", (fu.testbed == "C") & ~fu.scenario.isin(["SC3", "SC4"])),
              ("C, SC3 (informative → MCAR)", (fu.testbed == "C") & (fu.scenario == "SC3")), ("C, SC4 (informative → reversed)", (fu.testbed == "C") & (fu.scenario == "SC4"))]
    for lab, sel in groups:
        for col, nm in (("auroc_cross", "cross-site"), ("auroc_in", "in-site")):
            m = _mean_rows(fu, sel, col); rows.append({"Testbed / scenario": lab, "AUROC": nm, **{k: f3(v, 4) for k, v in m.items()}})
    return emit(cfg, pd.DataFrame(rows), "table16_stage2_main", "Stage 2 (A11): mean cross-site and in-site AUROC of the re-fitted comparators and the two association-breaking variants (mean over units of seed-averaged values)")


def t_s2_stress(cfg):
    st, fu = _fu(cfg)
    if st is None: return None
    rows = []
    groups = [("N1 A→B", (fu.testbed == "N1") & (fu.setting == "A->B")), ("N1 B→A", (fu.testbed == "N1") & (fu.setting == "B->A")), ("N2", fu.testbed == "N2"),
              ("C, SC3 and SC4", (fu.testbed == "C") & fu.scenario.isin(["SC3", "SC4"])), ("C, other scenarios", (fu.testbed == "C") & ~fu.scenario.isin(["SC3", "SC4"]))]
    for lab, sel in groups:
        for col, nm in (("mtrs", "MTRS"), ("ars", "ARS"), ("degradation", "realised degradation")):
            m = _mean_rows(fu, sel, col); rows.append({"Testbed / scenario": lab, "Quantity": nm, **{k: f3(v, 4) for k, v in m.items()}})
    return emit(cfg, pd.DataFrame(rows), "table17_stage2_stress", "Stage 2: mean MTRS (rate-matched transplant, label-free), ARS (association removal, source labels) and realised cross-site degradation per method. ABM is expected to lower ARS by design")


def t_s2_diag(cfg):
    st, _ = _fu(cfg)
    if st is None: return None
    rows = []; byM = st["H4"]["by_method"]
    for m in ("GB-native", "GB-presence", "GB-ABM"):
        if m not in byM: continue
        for key, lab in (("pooled", "N2 + N3 + C (all units)"), ("SC3+SC4", "C, SC3 and SC4 only"), ("N2_only", "N2 only (natural shift)")):
            node = byM[m][key]; r = {"Model": m, "Unit set": lab, "n": node["exposure"]["n"]}
            for k, nm in (("mtrs", "ρ(MTRS)"), ("ars", "ρ(ARS)"), ("exposure", "ρ(E)")):
                x = node[k]; r[nm] = "" if x["rho"] is None or pd.isna(x["rho"]) else f"{x['rho']:+.2f} [{x['lo']:+.2f}, {x['hi']:+.2f}]"
            rows.append(r)
        node = byM[m]["pooled_without_SC3_SC4"]; r = {"Model": m, "Unit set": "N2 + N3 + C without SC3 and SC4", "n": node["exposure"]["n"]}
        for k, nm in (("mtrs", "ρ(MTRS)"), ("ars", "ρ(ARS)"), ("exposure", "ρ(E)")):
            x = node.get(k); r[nm] = "" if not x or pd.isna(x["rho"]) else f"{x['rho']:+.2f} [{x['lo']:+.2f}, {x['hi']:+.2f}]"
        rows.append(r)
    return emit(cfg, pd.DataFrame(rows), "table18_stage2_diagnostic", "Stage 2 (H4): Spearman correlation between the stress-test exposure and realised cross-site degradation; E = max(MTRS, ARS); 95% percentile bootstrap CI over units")


def t_s2_scen(cfg):
    st, fu = _fu(cfg)
    if st is None: return None
    d = fu[fu.testbed == "C"]
    if d.empty: return None
    W = d.groupby(["scenario", "method"]).auroc_cross.mean().unstack("method"); cols = [m for m in S2 if m in W]
    W = W[cols].reset_index(); W[cols] = W[cols].map(lambda v: f3(v, 4))
    return emit(cfg, W.rename(columns={"scenario": "Scenario"}), "table19_stage2_scenarios", "Stage 2: C series, mean cross-site AUROC per injected scenario (12 datasets, five seeds). SC3/SC4 are the informative-presence scenarios the association-breaking recipe was designed for")


def t_s2_hyp(cfg):
    st, _ = _fu(cfg)
    if st is None: return None
    rows = []; h4 = st["H4"]["H4"]; byM = st["H4"]["by_method"].get("GB-native", {})
    pe = byM.get("pooled", {}).get("exposure", {}); se = byM.get("SC3+SC4", {}).get("exposure", {})
    rows.append({"Hypothesis": "H4 diagnostic", "Criterion": "ρ(E, degradation) lower 95% CI > 0.2 (pooled) and > 0 (SC3+SC4), GB-native",
                 "Result": f"pooled ρ = {pe.get('rho', float('nan')):+.2f} [{pe.get('lo', float('nan')):+.2f}, {pe.get('hi', float('nan')):+.2f}]; SC3+SC4 ρ = {se.get('rho', float('nan')):+.2f} [{se.get('lo', float('nan')):+.2f}, {se.get('hi', float('nan')):+.2f}]",
                 "Verdict": "supported" if h4["supported"] else "not supported"})
    h5 = st.get("H5")
    if h5:
        rows.append({"Hypothesis": "H5 mechanism check", "Criterion": "GB-ABM > GB-MCAR on SC3 and SC4, Holm p < 0.05",
                     "Result": "; ".join(f"{sc}: Δ = {h5[sc]['mean_delta']:+.4f}, Holm p {pfmt(h5[sc]['p_holm'])}" for sc in ("SC3", "SC4") if sc in h5), "Verdict": "supported" if h5["supported"] else "not supported"})
    h6 = st["H6"]
    a = h6.get("a_N1", {}).get("by_direction", {})
    rows.append({"Hypothesis": "H6a cost on N1", "Criterion": f"GB-ABM − GB-native, lower 95% stay-level CI > −{h6['margin']}",
                 "Result": "; ".join(f"{k}: {v['mean_delta']:+.4f} [{v['ci_lo']:+.4f}, {v['ci_hi']:+.4f}]" for k, v in a.items()), "Verdict": "supported" if h6["a_N1"].get("met") else "not supported"})
    b = h6.get("b_N2")
    if b: rows.append({"Hypothesis": "H6b cost on N2", "Criterion": "same, resampling source sites", "Result": f"{b['mean_delta']:+.4f} [{b['ci_lo']:+.4f}, {b['ci_hi']:+.4f}], {b['n_clusters']} clusters", "Verdict": "supported" if b["non_inferior"] else "not supported"})
    c = h6.get("c_C_no_association_shift")
    if c: rows.append({"Hypothesis": "H6c cost on C without informative presence", "Criterion": "same, resampling datasets", "Result": f"{c['mean_delta']:+.4f} [{c['ci_lo']:+.4f}, {c['ci_hi']:+.4f}], {c['n_clusters']} clusters", "Verdict": "supported" if c["non_inferior"] else "not supported"})
    rows.append({"Hypothesis": "H6 overall", "Criterion": "a, b and c all hold", "Result": "", "Verdict": "supported" if h6["supported"] else "not supported"})
    return emit(cfg, pd.DataFrame(rows), "table20_stage2_hypotheses", "Stage 2: pre-registered hypotheses H4–H6 (amendment A11) and their machine-evaluated verdicts")


def t_s2_assoc(cfg):
    f = out_dir(cfg, "results").parent / "supplementary" / "association_shift_audit.csv"
    if not f.exists(): return None
    A = pd.read_csv(f); rows = []
    for tb, g in A.groupby("testbed"):
        rows.append({"Testbed": tb, "Pairs": len(g), "Mean rate shift": f3(g.rate_shift.mean(), 3), "Mean source association": f3(g.source_assoc.mean(), 3), "Mean association shift": f3(g.assoc_shift.mean(), 3),
                     "Mean GB-native degradation": f3(g.native_degradation.mean(), 3), "Mean presence gain (GB-presence − GB-native)": f3(g.presence_gain.mean(), 4)})
    return emit(cfg, pd.DataFrame(rows), "table21_association_shift_audit", "Descriptive association-shift audit of the natural pairs (uses target labels; explains, does not diagnose)")


def t_s2_sweep(cfg):
    st, _ = _fu(cfg)
    if st is None or not st.get("sweep"): return None
    rows = []
    for g, n in sorted(st["sweep"]["by_g"].items(), key=lambda kv: float(kv[0])):
        mc = n["mean_cross"]
        rows.append({"Gap g": g, "GB-native": f3(mc.get("GB-native"), 4), "GB-presence": f3(mc.get("GB-presence"), 4), "GB-MCAR": f3(mc.get("GB-MCAR"), 4), "GB-ABM": f3(mc.get("GB-ABM"), 4),
                     "ABM − MCAR": f"{n['abm_minus_mcar']:+.4f}" if "abm_minus_mcar" in n else "", "ABM − native": f"{n['abm_minus_native']:+.4f}" if "abm_minus_native" in n else "", "ARS (native)": f3(n["native_mean_ars"], 3), "MTRS (native)": f3(n["native_mean_mtrs"], 3),
                     "Loss (native)": f3(n["native_mean_degradation"], 3), "ARS (ABM)": f3(n["abm_mean_ars"], 3)})
    return emit(cfg, pd.DataFrame(rows), "table22_stage2_sweep", "Stage 2 (A12): dose–response to the strength g of the class-conditional presence pattern in training (test mechanism MCAR 25%); mean cross-site AUROC over 12 datasets × 5 seeds. g = 0 is SC0 and g = 0.3 is SC3")


def t_s2_shape(cfg):
    st, _ = _fu(cfg)
    if st is None or not st.get("shape"): return None
    lab = {"SC0": "SC0 none (g = 0)", "NC3": "NC3 label-free control", "CV3": "CV3 covariate-driven", "SP3": "SP3 25% of variables", "SC3": "SC3 uniform (g = 0.3)"}
    rows = []
    for sc in ("SC0", "NC3", "CV3", "SP3", "SC3"):
        n = st["shape"].get(sc)
        if not n: continue
        mc = n["mean_cross"]; r = n.get("abm_minus_mcar"); q = n.get("abm_minus_native")
        rows.append({"Scenario": lab[sc], "Class gap": f3(n.get("realised_mean_gap"), 3), "GB-native": f3(mc.get("GB-native"), 4), "GB-MCAR": f3(mc.get("GB-MCAR"), 4), "GB-ABM": f3(mc.get("GB-ABM"), 4),
                     "ABM − MCAR": f"{r['mean_delta']:+.4f}" if r else "", "95% CI": f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]" if r else "",
                     "ABM − native": f"{q['mean_delta']:+.4f}" if q else "", "ARS (native)": f3(n["native_mean_ars"], 3), "Loss (native)": f3(n["native_mean_degradation"], 3), "ARS (ABM)": f3(n["abm_mean_ars"], 3)})
    return emit(cfg, pd.DataFrame(rows), "table23_stage2_shape", "Stage 2 (A13): non-uniform presence patterns and a label-free negative control (test mechanism MCAR 25%); mean cross-site AUROC over 12 datasets × 5 seeds; the interval resamples datasets and refers to ABM − MCAR. SC0 and SC3 are shown for reference")


# ------------------------------------------------------------------------------------------------ stage 3 (A14-A16)
def _s3(cfg):
    f = out_dir(cfg, "results") / "statistics_stage3.json"
    return json.load(open(f)) if f.exists() else None


SC_LAB = {"SC0": "SC0 no shift", "SC1a": "SC1a rate 10→40%", "SC1b": "SC1b rate 10→70%", "SC2": "SC2 mechanism", "SC5": "SC5 block outage", "NC3": "NC3 label-free control",
          "SW1": "SW1 gap 0.1", "SW2": "SW2 gap 0.2", "SC3": "SC3 gap 0.3", "SW4": "SW4 gap 0.4", "SP3": "SP3 25% of variables", "CV3": "CV3 covariate-driven", "SC4": "SC4 gap 0.3, reversed"}
SC_ORDER = ["SC0", "SC1a", "SC1b", "SC2", "SC5", "NC3", "SW1", "SW2", "SC3", "SW4", "SP3", "CV3", "SC4"]


def t_s3_floor(cfg):
    st = _s3(cfg)
    if st is None or not st.get("A16_dev_scenario_means"): return None
    dv, dh = st["A16_dev_scenario_means"], st.get("A16_heldout_scenario_means", {}); nul = st.get("dev_scenario_means", {}); rows = []
    for sc in SC_ORDER:
        a = dv.get(sc)
        if not a: continue
        h = dh.get(sc, {}); n = nul.get(sc, {})
        rows.append({"Scenario": SC_LAB[sc], "ARS (raw)": f3(a.get("ars"), 3), "Null mean (A14)": f3(n.get("ars_null_mean"), 3), "ARS_rev": f3(a.get("ars_rev"), 3),
                     "ARS^val": f3(a.get("ars_val"), 3), "MTRS": f3(a.get("mtrs"), 3), "Loss": f3(a.get("degradation"), 3),
                     "ARS (held-out)": f3(h.get("ars"), 3), "ARS^val (held-out)": f3(h.get("ars_val"), 3)})
    return emit(cfg, pd.DataFrame(rows), "table24_stage3_floor", "Stage 3: the floor of the association-removal stress test (GB-native; mean over datasets, seed-averaged). Raw ARS is about 0.01 when presence carries no information; the permutation null of A14 does not remove it, the reversed-direction variant is negative there, and the validation-table variant ARS^val is close to zero. Development: 12 tasks; held-out: 9 tasks")


def t_s3_heldout(cfg):
    st = _s3(cfg)
    if st is None or not st.get("heldout_secondary"): return None
    sec = st["heldout_secondary"]; ms = st.get("heldout_scenario_means", {}); rows = []
    for sc in SC_ORDER:
        r = sec["abm_minus_mcar"].get(sc); q = sec["abm_minus_native"].get(sc); m = ms.get(sc, {})
        if not r: continue
        rows.append({"Scenario": SC_LAB[sc], "GB-native": f3(m.get("auroc_cross"), 4), "ARS (native)": f3(m.get("ars"), 3), "ABM − MCAR": f"{r['mean_delta']:+.4f}",
                     "95% CI": f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]", "datasets favouring ABM": f"{r['n_favouring_first']}/{r['n_datasets']}",
                     "ABM − native": f"{q['mean_delta']:+.4f}" if q else "", "95% CI ": f"[{q['ci_lo']:+.4f}, {q['ci_hi']:+.4f}]" if q else ""})
    return emit(cfg, pd.DataFrame(rows), "table25_stage3_heldout", "Stage 3 (A15): held-out replication on nine OpenML tasks never fitted before; mean cross-site AUROC difference over datasets (percentile bootstrap over datasets); thirteen scenarios, five seeds")


def t_s3_detect(cfg):
    st = _s3(cfg)
    if st is None: return None
    lab = {"mtrs": "MTRS (rate-matched transplant)", "ars": "ARS (raw, A11)", "ars_excess": "ARS excess (permutation null, A14)", "ars_val": "ARS^val (validation table, A16)",
           "exposure": "E = max(MTRS, ARS)", "exposure_excess": "max(MTRS, ARS excess)", "exposure_val": "max(MTRS, ARS^val)"}
    devs = {**st.get("dev_detection", {}).get("auroc", {}), **st.get("A16_dev_detection", {}).get("auroc", {})}
    hos = {**(st.get("H8") or {}).get("auroc", {}), **(st.get("H10") or {}).get("auroc", {})}
    fd = st.get("A16_dev_flag_rule", {}); fh = (st.get("H10") or {}).get("flag_rule", {}); rows = []
    for k in ("mtrs", "ars", "ars_excess", "ars_val", "exposure", "exposure_excess", "exposure_val"):
        if k not in devs and k not in hos: continue
        a, b = devs.get(k), hos.get(k); fr = fh.get(k); fdv = fd.get(k)
        rows.append({"Score": lab[k], "Detection AUROC (development)": f"{a['auroc']:.3f} [{a['ci_lo']:.3f}, {a['ci_hi']:.3f}]" if a else "",
                     "Detection AUROC (held-out)": f"{b['auroc']:.3f} [{b['ci_lo']:.3f}, {b['ci_hi']:.3f}]" if b else "",
                     "Absent units flagged (> 0.02), development": f"{fdv['fpr']:.2f} [{fdv['fpr_ci_lo']:.2f}, {fdv['fpr_ci_hi']:.2f}]" if fdv else "",
                     "Absent units flagged (> 0.02), held-out": f"{fr['fpr']:.2f} [{fr['fpr_ci_lo']:.2f}, {fr['fpr_ci_hi']:.2f}]" if fr else "",
                     "Present units flagged, development / held-out": (f"{fdv['power']:.2f} / {fr['power']:.2f}" if fdv and fr else "")})
    return emit(cfg, pd.DataFrame(rows), "table26_stage3_detection", "Stage 3: how well each source-only score separates scenarios with a presence-label association (63 present, 54 absent units on the held-out tasks; 84 and 72 on the development tasks) from those without; intervals resample datasets; the flag rule is the fixed threshold 0.02")


def t_s3_hyp(cfg):
    st = _s3(cfg)
    if st is None: return None
    rows = []
    h7 = st.get("H7")
    if h7:
        for sc in ("SC3", "SC4"):
            if sc in h7: rows.append({"Hypothesis": f"H7 {sc}: ABM − MCAR", "Estimate": f"{h7[sc]['mean_delta']:+.4f} (median {h7[sc]['median_delta']:+.4f})", "Criterion": "median > 0 and Holm p < 0.05",
                                     "Result": f"{h7[sc]['n_favouring_first']}/{h7[sc]['n_datasets']} datasets; Holm p = {h7[sc]['p_holm']:.4f}"})
        rows.append({"Hypothesis": "H7 overall", "Estimate": "", "Criterion": "both scenarios", "Result": "supported" if h7.get("supported") else "not supported"})
    h8 = st.get("H8")
    if h8:
        a = h8["auroc"]["ars_excess"]; d = h8["paired"].get("ars_excess_minus_mtrs", {}); f = h8.get("fpr", {})
        rows += [{"Hypothesis": "H8(a) ARS excess detection AUROC", "Estimate": f"{a['auroc']:.3f} [{a['ci_lo']:.3f}, {a['ci_hi']:.3f}]", "Criterion": "lower bound > 0.8", "Result": "met" if h8["flags"]["a_auroc_lower_gt_0.8"] else "not met"},
                 {"Hypothesis": "H8(b) minus MTRS", "Estimate": f"{d.get('delta', float('nan')):+.3f} [{d.get('ci_lo', float('nan')):+.3f}, {d.get('ci_hi', float('nan')):+.3f}]", "Criterion": "lower bound > 0", "Result": "met" if h8["flags"]["b_better_than_mtrs_lower_gt_0"] else "not met"},
                 {"Hypothesis": "H8(c) false-positive rate of the permutation test", "Estimate": f"{f.get('rate', float('nan')):.3f} [{f.get('ci_lo', float('nan')):.3f}, {f.get('ci_hi', float('nan')):.3f}]", "Criterion": "upper bound ≤ 0.15", "Result": "met" if h8["flags"]["c_fpr_upper_le_0.15"] else "not met"},
                 {"Hypothesis": "H8 overall", "Estimate": "", "Criterion": "(a), (b), (c)", "Result": "supported" if h8.get("supported") else "not supported"}]
    h9 = st.get("H9")
    if h9: rows.append({"Hypothesis": "H9 ABM − native, no-association scenarios", "Estimate": f"{h9['mean_delta']:+.4f} [{h9['ci_lo']:+.4f}, {h9['ci_hi']:+.4f}]", "Criterion": "lower bound > −0.005", "Result": "supported" if h9.get("supported") else "not supported"})
    h10 = st.get("H10")
    if h10:
        a = h10["auroc"]["ars_val"]; d = h10["paired"].get("ars_val_minus_mtrs", {}); f = h10["flag_rule"].get("ars_val", {})
        rows += [{"Hypothesis": "H10(a) ARS^val detection AUROC", "Estimate": f"{a['auroc']:.3f} [{a['ci_lo']:.3f}, {a['ci_hi']:.3f}]", "Criterion": "lower bound > 0.8", "Result": "met" if h10["flags"]["a_auroc_lower_gt_0.8"] else "not met"},
                 {"Hypothesis": "H10(b) minus MTRS", "Estimate": f"{d.get('delta', float('nan')):+.3f} [{d.get('ci_lo', float('nan')):+.3f}, {d.get('ci_hi', float('nan')):+.3f}]", "Criterion": "lower bound > 0", "Result": "met" if h10["flags"]["b_better_than_mtrs_lower_gt_0"] else "not met"},
                 {"Hypothesis": "H10(c) absent units flagged (> 0.02)", "Estimate": f"{f.get('fpr', float('nan')):.3f} [{f.get('fpr_ci_lo', float('nan')):.3f}, {f.get('fpr_ci_hi', float('nan')):.3f}]", "Criterion": "upper bound ≤ 0.15", "Result": "met" if h10["flags"]["c_flag_fpr_upper_le_0.15"] else "not met"},
                 {"Hypothesis": "H10 overall", "Estimate": "", "Criterion": "(a), (b), (c)", "Result": "supported" if h10.get("supported") else "not supported"}]
    return emit(cfg, pd.DataFrame(rows), "table27_stage3_hypotheses", "Stage 3: pre-registered held-out hypotheses H7-H10 (A15, A16) and their verdicts") if rows else None


def t_s3_natural(cfg):
    st = _s3(cfg)
    if st is None or not st.get("A16_natural"): return None
    nat, dec = st["A16_natural"], st.get("decomposition", {}); rows = []
    for tb, lab in (("N1", "N1 sepsis A↔B (2 directions)"), ("N2", "N2 heart disease (12 pairs)"), ("N3", "N3 air quality (132 pairs)")):
        a, d = nat.get(tb), dec.get(tb, {})
        if not a: continue
        rows.append({"Testbed": lab, "Loss": f3(a["degradation"], 3), "MTRS": f3(a["mtrs"], 3), "ARS (raw)": f3(a["ars"], 3), "Null mean (A14)": f3(d.get("ars_null_mean"), 3), "ARS excess (A14)": f3(d.get("ars_excess"), 3),
                     "ARS_rev": f3(a["ars_rev"], 3), "ARS^val": f3(a["ars_val"], 3), "Fits with p < 0.05": f3(d.get("share_fits_p_lt_0.05"), 2)})
    return emit(cfg, pd.DataFrame(rows), "table28_stage3_natural", "Stage 3: association exposure of GB-native on the natural testbeds; mean over source-target units; the permutation test of A14 treats rows as independent, which they are not in N1 and N3")


def t_s3_policy(cfg):
    st = _s3(cfg)
    if st is None or not st.get("policy"): return None
    rows = []
    for gate, key in (("max(MTRS, ARS excess)", "policy"), ("max(MTRS, ARS^val)", "policy_val")):
        for k, v in (st.get(key) or {}).items():
            if not isinstance(v, dict): continue
            rows.append({"Gate": gate, "Testbed": k.replace("dev_", "development ").replace("heldout_C", "held-out C"), "Units": v["n_units"], "Share ABM": f3(v["share_abm"], 2), "Always native": f3(v["always_native"], 4),
                         "Always ABM": f3(v["always_abm"], 4), "Policy": f3(v["policy"], 4), "Best of the two": f3(v["oracle_native_or_abm"], 4)})
    return emit(cfg, pd.DataFrame(rows), "table29_stage3_policy", "Stage 3 (exploratory): diagnose-then-treat, use GB-ABM only when the gate exceeds 0.02; mean cross-site AUROC over units") if rows else None


def t_s3_tau(cfg):
    st = _s3(cfg)
    if st is None or not st.get("A16_flag_sensitivity_dev"): return None
    rows = []
    for tau in st["A16_flag_sensitivity_dev"]:
        for sc, lab in (("ars", "ARS (raw)"), ("ars_val", "ARS^val")):
            d = st["A16_flag_sensitivity_dev"][tau].get(sc); h = (st.get("A16_flag_sensitivity_heldout") or {}).get(tau, {}).get(sc)
            if not d: continue
            rows.append({"Threshold": tau, "Score": lab, "Absent flagged, development": f"{d['fpr']:.2f} [{d['fpr_ci_lo']:.2f}, {d['fpr_ci_hi']:.2f}]", "Present flagged, development": f"{d['power']:.2f}",
                         "Absent flagged, held-out": f"{h['fpr']:.2f} [{h['fpr_ci_lo']:.2f}, {h['fpr_ci_hi']:.2f}]" if h else "", "Present flagged, held-out": f"{h['power']:.2f}" if h else ""})
    return emit(cfg, pd.DataFrame(rows), "table30_stage3_threshold", "Stage 3 (descriptive): sensitivity of the flagging rule 'score > threshold' to the threshold; units are dataset × scenario (development: 72 absent, 84 present; held-out: 54 absent, 63 present); intervals resample datasets")



# ------------------------------------------------------------------------------------------------ stage 4 (A17-A18)
def _s4(cfg):
    f = out_dir(cfg, "results") / "statistics_stage4.json"
    return json.load(open(f)) if f.exists() else None


S4_LAB = {"MH0": "MH0 no pattern", "MH1": "MH1 stable only", "MH2": "MH2 habits only", "MH3": "MH3 half stable, half habit", "MH4": "MH4 shared habit (unidentifiable)",
          "MH5": "MH5 weak habits (0.15)", "MH6": "MH6 sparse: d/8 stable, d/8 habit"}
S4_METH = ["MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-CPM", "MS-CPM-pure", "MS-ABM-site-pure", "MS-oracle"]


def t_s4_hyp(cfg):
    st = _s4(cfg)
    if st is None: return None
    rows = []
    def pr(h, scen, lab):
        for o in ("MS-native", "MS-ABM", "MS-ABM-site"):
            r = st.get(h, {}).get(o)
            if r: rows.append({"Hypothesis": f"{lab} {scen}: CPM − {o[3:]}", "Estimate": f"{r['mean_delta']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]", "Criterion": "lower bound > 0 and Holm p < 0.05",
                               "Result": f"{r['n_favouring_first']}/{r['n_datasets']} tasks; Holm p = {r['p_holm']:.4f}"})
        if st.get(h): rows.append({"Hypothesis": f"{lab} overall", "Estimate": "", "Criterion": "all three comparisons", "Result": "supported" if st[h].get("supported") else "not supported"})
    pr("H11", "MH3", "H11"); pr("H11b", "MH6", "H11b")
    h12 = st.get("H12")
    if h12:
        for sc in ("MH0", "MH1"):
            r = h12.get(sc)
            if r: rows.append({"Hypothesis": f"H12 {sc}: CPM − native", "Estimate": f"{r['mean_delta']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]", "Criterion": "lower bound > −0.005", "Result": "met" if r["ci_lo"] > -0.005 else "not met"})
        rows.append({"Hypothesis": "H12 overall", "Estimate": "", "Criterion": "MH0 and MH1", "Result": "supported" if h12.get("supported") else "not supported"})
    h13 = st.get("H13")
    if h13:
        a, b, c = h13.get("MH3_sensitivity", {}), h13.get("MH0_flagged_share", {}), h13.get("MH1_flagged_share", {})
        if a: rows.append({"Hypothesis": "H13(a) MH3: true habits flagged", "Estimate": f"{a['mean']:.3f} [{a['ci_lo']:.3f}, {a['ci_hi']:.3f}]", "Criterion": "lower bound > 0.8", "Result": "met" if h13["a_sensitivity_lower_gt_0.8"] else "not met"})
        if b and c: rows.append({"Hypothesis": "H13(b) variables flagged when no habit exists (MH0, MH1)", "Estimate": f"{b['mean']:.3f} [{b['ci_lo']:.3f}, {b['ci_hi']:.3f}]; {c['mean']:.3f} [{c['ci_lo']:.3f}, {c['ci_hi']:.3f}]",
                                                                               "Criterion": "upper bounds ≤ 0.10", "Result": "met" if h13["b_null_flag_upper_le_0.10"] else "not met"})
        rows.append({"Hypothesis": "H13 overall", "Estimate": "", "Criterion": "(a), (b)", "Result": "supported" if h13.get("supported") else "not supported"})
    h15 = st.get("H15")
    if h15:
        for sc in ("MH0", "MH1"):
            r = h15["cost"].get(sc)
            if r: rows.append({"Hypothesis": f"H15 {sc}: CPM-pure − native", "Estimate": f"{r['mean_delta']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]", "Criterion": "lower bound > −0.005", "Result": "met" if r["ci_lo"] > -0.005 else "not met"})
        for k, lab in (("MH6_vs_native", "MH6: CPM-pure − native"), ("MH3_vs_abm_site_pure", "MH3: CPM-pure − ABM-site-pure"), ("MH6_vs_abm_site_pure", "MH6: CPM-pure − ABM-site-pure")):
            r = h15["benefit"].get(k)
            if r: rows.append({"Hypothesis": f"H15 {lab}", "Estimate": f"{r['mean_delta']:+.4f} [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]", "Criterion": "lower bound > 0 and Holm p < 0.05", "Result": f"{r['n_favouring_first']}/{r['n_datasets']} tasks; Holm p = {r['p_holm']:.4f}"})
        rows.append({"Hypothesis": "H15 overall", "Estimate": "", "Criterion": "cost and benefit parts", "Result": "supported" if h15.get("supported") else "not supported"})
    h14 = st.get("H14")
    if h14:
        for tb, lab in (("N2", "N2 heart disease, 4 target sites"), ("N3", "N3 air quality, 12 target stations")):
            r = h14.get(tb)
            if r: d = r[f"cpm_minus_MS-native"]; rows.append({"Hypothesis": f"H14 {lab}: CPM − native", "Estimate": f"{d['mean_delta']:+.4f} [{d['ci_lo']:+.4f}, {d['ci_hi']:+.4f}]", "Criterion": "lower bound > −0.005",
                                                              "Result": "supported" if r["non_inferior_to_native"] else "not supported"})
    h16 = st.get("H16")
    if h16:
        for k, lab, crit, ver in (("cpm_pure_minus_native", "H16a N4: CPM-pure − native", "95% lower bound > −0.005", "H16a"), ("cpm_pure_minus_native", "H16b N4: CPM-pure − native", "97.5% lower bound > 0, all 4 targets", "H16b"),
                                  ("cpm_pure_minus_abm_site_pure", "H16c N4: CPM-pure − ABM-site-pure", "97.5% lower bound > 0, all 4 targets", "H16c")):
            r = h16[k]; lo, hi = (r["ci_lo"], r["ci_hi"]) if ver == "H16a" else (r["ci975_lo"], r["ci975_hi"])
            rows.append({"Hypothesis": lab, "Estimate": f"{r['mean_delta']:+.4f} [{lo:+.4f}, {hi:+.4f}]", "Criterion": crit,
                         "Result": ("supported" if h16["supported"][ver] else "not supported") + f"; {r['n_favouring_first']}/{h16['n_targets']} targets favour the first"})
    return emit(cfg, pd.DataFrame(rows), "table31_stage4_hypotheses", "Stage 4: pre-registered hypotheses H11-H15 (A17-A19) and H16 (stage 5, A21) and their verdicts; confirmatory data are the nine held-out tasks (H11-H13, H15), the natural leave-one-site-out testbeds (H14) and the four ICU unit types (H16); intervals resample tasks (H14, H16: target sites)") if rows else None


def t_s4_scen(cfg):
    st = _s4(cfg)
    if st is None: return None
    rows = []
    for tag, lab in (("heldout_scenario_means", "held-out"), ("dev_scenario_means", "development")):
        m = st.get(tag)
        if not m: continue
        for sc in S4_LAB:
            if sc not in m: continue
            a = m[sc]["auroc_cross"]; i = m[sc]["auroc_in"]
            rows.append({"Tasks": lab, "Scenario": S4_LAB[sc], **{k[3:]: f3(a.get(k), 4) for k in S4_METH if k in a or k == "MS-oracle"}, "CPM in-site": f3(i.get("MS-CPM"), 4), "Native in-site": f3(i.get("MS-native"), 4), "CPM flags": f3(m[sc].get("cpm_flagged_share"), 3)})
    return emit(cfg, pd.DataFrame(rows), "table32_stage4_scenarios", "Stage 4: mean cross-site AUROC by multi-site scenario and method (mean over tasks × 5 seeds; target = shifted site); in-site AUROC on pooled source test rows; 'CPM flags' is the mean share of variables that the habit screen flagged") if rows else None


def t_s4_natural(cfg):
    st = _s4(cfg)
    if st is None or not st.get("H14"): return None
    rows = []
    for tb, lab in (("N2", "N2 heart disease (leave one site out)"), ("N3", "N3 air quality (4 random source stations)"), ("N4", "N4 ICU unit types (leave one unit type out)")):
        r = st["H14"].get(tb)
        if not r: continue
        d = r["cpm_minus_MS-native"]; top = "; ".join(f"{x['variable']} ({x['share_of_fits']:.2f})" for x in r.get("top_flagged", [])[:4])
        rows.append({"Testbed": lab, "Targets": r["n_targets"], "native": f3(r["mean_MS-native"], 4), "MCAR": f3(r.get("mean_MS-MCAR"), 4), "ABM": f3(r.get("mean_MS-ABM"), 4), "ABM-site": f3(r.get("mean_MS-ABM-site"), 4),
                     "CPM": f3(r["mean_MS-CPM"], 4), "CPM − native": f"{d['mean_delta']:+.4f} [{d['ci_lo']:+.4f}, {d['ci_hi']:+.4f}]", "CPM-pure − native": (lambda e: f"{e['mean_delta']:+.4f} [{e['ci_lo']:+.4f}, {e['ci_hi']:+.4f}]")(r["cpm_pure_minus_MS-native"]) if r.get("cpm_pure_minus_MS-native") else "", "Variables flagged": f3(r["flagged_share_mean"], 3), "Most often flagged (share of fits)": top})
    return emit(cfg, pd.DataFrame(rows), "table33_stage4_natural", "Stage 4 and 5: natural multi-site testbeds; mean cross-site AUROC over target sites × 5 seeds; intervals resample target sites; 'variables flagged' is the mean share of variables that the habit screen flags in the source sites") if rows else None


def t_s5_icu(cfg):
    st = _s4(cfg)
    if st is None or not st.get("H16"): return None
    h = st["H16"]; rows = []
    for tg in h["targets"]:
        a = h["auroc_by_target"][tg]; d = h["cpm_pure_minus_native"]["by_target"][tg]; lo, hi = h["cpm_pure_minus_native"]["seed_range_by_target"].get(tg, [np.nan, np.nan])
        rows.append({"Target unit": tg, **{k[3:]: f3(a.get(k), 4) for k in ("MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-CPM", "MS-CPM-pure", "MS-ABM-site-pure")},
                     "CPM-pure − native": f"{d:+.4f}", "Range over 5 seeds": f"[{lo:+.4f}, {hi:+.4f}]", "Variables flagged": f3(h["flagged_share_by_target"].get(tg), 3)})
    m = h["mean_auroc"]
    rows.append({"Target unit": "Mean over the four units", **{k[3:]: f3(m.get(k), 4) for k in ("MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-CPM", "MS-CPM-pure", "MS-ABM-site-pure")},
                 "CPM-pure − native": f"{h['cpm_pure_minus_native']['mean_delta']:+.4f}", "Range over 5 seeds": "", "Variables flagged": f3(h["flagged_share_mean"], 3)})
    return emit(cfg, pd.DataFrame(rows), "table35_icu_targets", "Stage 5 (A21): AUROC at the target ICU unit type, mean over five seeds, for each method; the other three unit types are the source sites; the last column is the share of the 38 variables flagged by the habit screen on the source units")


REGISTRY = [("methods", t_methods), ("testbeds", t_testbeds), ("main", t_main), ("paired", t_paired), ("n1_bootstrap", t_n1_bootstrap), ("ablation", t_ablation), ("robust", t_robust),
            ("tuned", t_tuned), ("efficiency", t_efficiency), ("diag", t_diag), ("scenarios", t_scenarios), ("hypotheses", t_hypotheses), ("decomp", t_decomp), ("cluster", t_cluster), ("maskedval", t_maskedval),
            ("s2_main", t_s2_main), ("s2_stress", t_s2_stress), ("s2_diag", t_s2_diag), ("s2_scen", t_s2_scen), ("s2_hyp", t_s2_hyp), ("s2_assoc", t_s2_assoc), ("s2_sweep", t_s2_sweep), ("s2_shape", t_s2_shape),
            ("s3_floor", t_s3_floor), ("s3_heldout", t_s3_heldout), ("s3_detect", t_s3_detect), ("s3_hyp", t_s3_hyp), ("s3_natural", t_s3_natural), ("s3_policy", t_s3_policy), ("s3_tau", t_s3_tau), ("s4_hyp", t_s4_hyp), ("s4_scen", t_s4_scen), ("s4_natural", t_s4_natural), ("s5_icu", t_s5_icu)]


def make_all_tables(cfg, log=print):
    ok, bad = [], []
    for name, fn in REGISTRY:
        try:
            fn(cfg); ok.append(name); log(f"[tab] {name} ok")
        except Exception as e:
            bad.append(name); log(f"[tab] {name} FAILED: {e!r}\n{traceback.format_exc()}")
    return ok, bad
