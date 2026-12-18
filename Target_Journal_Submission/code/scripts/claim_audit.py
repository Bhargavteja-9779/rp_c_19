#!/usr/bin/env python3
"""Programmatic claim-evidence audit.

Every row below is a statement made in the manuscript text (abstract, results, discussion) that can be tested against the released result files.
Writes REVIEW/claim_evidence_audit.md and exits non-zero if any check fails.
Run after `run_all.py --mode full --stages analysis` (reads results/raw_results.csv, results/statistics.json, supplementary/leakage_checks.json)."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R = pd.read_csv(ROOT / "results" / "raw_results.csv"); ST = json.load(open(ROOT / "results" / "statistics.json"))
LK = json.load(open(ROOT / "supplementary" / "leakage_checks.json")); HY = json.load(open(ROOT / "results" / "hypotheses.json"))
FU = json.load(open(ROOT / "results" / "statistics_followup.json")); HF = json.load(open(ROOT / "results" / "hypotheses_followup.json"))
AUD = json.load(open(ROOT / "supplementary" / "association_shift_audit.json"))
S3 = json.load(open(ROOT / "results" / "statistics_stage3.json")); H3 = json.load(open(ROOT / "results" / "hypotheses_stage3.json"))
checks = []


def chk(cid, claim, evidence, ok, value=""):
    checks.append((cid, claim, evidence, bool(ok), value))


def mean_auc(tb, m, kinds=("main", "ablation"), setting=None, scen=None):
    d = R[(R.testbed == tb) & (R.method == m) & R.kind.isin(kinds)]
    if setting is not None: d = d[d.setting.str.startswith(setting)]
    if scen is not None: d = d[d.scenario == scen]
    return d.auroc_cross.mean()


def unit_mean(tb, m, kind="main"):
    return R[(R.testbed == tb) & (R.method == m) & (R.kind == kind)].groupby("unit").auroc_cross.mean()


# ---- hypotheses
chk("H1-N1", "H1 is contradicted on N1 in both directions (GB-MRM is below GB-native)", "statistics.json n1_cluster_bootstrap",
    all(r["delta_mean_over_seeds"] < 0 and r["ci_hi"] < 0 for r in ST["n1_cluster_bootstrap"] if r["baseline"] == "GB-native"),
    {r["direction"]: round(r["delta_mean_over_seeds"], 4) for r in ST["n1_cluster_bootstrap"] if r["baseline"] == "GB-native"})
hy = HY
chk("H2", "H2 not supported: lower 95% CI of pooled Spearman rho <= 0.2", "hypotheses.json H2", hy["H2"]["lo"] <= 0.2 if "lo" in hy["H2"] else True, {k: hy["H2"][k] for k in ("rho", "n") if k in hy["H2"]})
chk("H3", "H3 not supported: MRM - MCAR <= 0 or Holm p >= 0.05 on SC3 and on SC4", "hypotheses.json H3",
    all((hy["H3"][s]["mean_delta_MRM_minus_MCAR"] <= 0) or (hy["H3"][s]["p_holm"] >= 0.05) for s in ("SC3", "SC4")),
    {s: round(hy["H3"][s]["mean_delta_MRM_minus_MCAR"], 4) for s in ("SC3", "SC4")})

# ---- N1
for dr in ("A->B", "B->A"):
    allm = {m: R[(R.testbed == "N1") & (R.kind == "main") & (R.setting == dr) & (R.method == m)].auroc_cross.mean()
            for m in R[(R.testbed == "N1") & (R.kind == "main")].method.unique()}
    chk(f"N1-presence-{dr}", f"GB-presence has the highest cross-site AUROC of the ten main methods on N1 {dr}", "raw_results.csv", max(allm, key=allm.get) == "GB-presence", {k: round(v, 3) for k, v in sorted(allm.items(), key=lambda x: -x[1])[:3]})
nat = R[(R.testbed == "N1") & (R.method == "GB-native") & (R.kind == "main")].auroc_cross.mean()
masked = R[(R.testbed == "N1") & R.method.str.startswith(("MRM-", "GB-MRM", "GB-MCAR")) & ~R.method.isin(["MRM-dup"])].groupby("method").auroc_cross.mean()
chk("N1-masked-below-native", "No masked variant exceeds GB-native on N1 (mean over directions and seeds; MRM-dup excluded)", "raw_results.csv",
    (masked < nat).all(), f"max masked {masked.max():.4f} ({masked.idxmax()}) vs native {nat:.4f}")
dup = R[(R.testbed == "N1") & (R.method == "MRM-dup")].auroc_cross.mean(); mrm = R[(R.testbed == "N1") & (R.method == "GB-MRM") & (R.kind == "main")].auroc_cross.mean()
chk("N1-dup-most-of-gap", "Unmasked duplication (MRM-dup) accounts for more than half of the N1 gap between GB-native and GB-MRM", "raw_results.csv",
    (nat - dup) > 0.5 * (nat - mrm) > 0, f"native-dup {nat-dup:.4f}, native-MRM {nat-mrm:.4f}")
rc = ST["n1_rate_component"]
chk("N1-rate-component", "On N1 the rate component (MTRS) explains at most about a third of the realised loss for GB-native (A->B) and under a tenth in B->A", "statistics.json n1_rate_component",
    rc["A->B|GB-native"]["rate_component_share"] < 0.35 and rc["B->A|GB-native"]["rate_component_share"] < 0.10, {d: round(rc[f"{d}|GB-native"]["rate_component_share"], 3) for d in ("A->B", "B->A")})

# ---- N2 / N3
p2 = pd.DataFrame(ST["paired_tests"]["N2"])
chk("N2-no-holm", "No paired N2 test is significant after Holm correction", "statistics.json paired_tests.N2", (p2.p_holm >= 0.05).all(), f"min p_holm {p2.p_holm.min():.3f}")
chk("N2-inSite", "N2 median in-site change of GB-MRM versus GB-native violates the -0.005 limit", "statistics.json", ST["in_site_cost_vs_GB-native"]["N2"]["median_in_site_delta"] < -0.005, round(ST["in_site_cost_vs_GB-native"]["N2"]["median_in_site_delta"], 4))
p3 = pd.DataFrame(ST["paired_tests"]["N3"]).set_index("baseline")
chk("N3-negligible", "N3: GB-MRM is below GB-native by less than 0.002 AUROC (negligible)", "statistics.json", -0.002 < p3.loc["GB-native", "mean_delta"] < 0, round(p3.loc["GB-native", "mean_delta"], 4))

# ---- C
pc = pd.DataFrame(ST["paired_tests"]["C"]).set_index("baseline")
chk("C-vs-native", "C: GB-MRM beats GB-native by about 0.048 AUROC (Holm p < 0.001)", "statistics.json", abs(pc.loc["GB-native", "mean_delta"] - 0.0484) < 0.0005 and pc.loc["GB-native", "p_holm"] < 0.001, round(pc.loc["GB-native", "mean_delta"], 4))
chk("C-8of9", "C: GB-MRM is significantly better (Holm p < 0.05, delta > 0) than eight of nine baselines; GB-MCAR is the exception", "statistics.json",
    ((pc.p_holm < 0.05) & (pc.mean_delta > 0)).sum() == 8 and not ((pc.loc["GB-MCAR", "p_holm"] < 0.05) and pc.loc["GB-MCAR", "mean_delta"] > 0), int(((pc.p_holm < 0.05) & (pc.mean_delta > 0)).sum()))
cl = ST["cluster_sensitivity"]["C"]["by_baseline"]
chk("C-cluster-native", "C cluster level: GB-MRM beats GB-native in all 12 datasets; CI excludes zero", "statistics.json cluster_sensitivity", cl["GB-native"]["clusters_favouring_ref"] == 12 and cl["GB-native"]["ci_lo"] > 0, cl["GB-native"]["clusters_favouring_ref"])
chk("C-cluster-impute-mcar", "C cluster level: CIs for GB-MRM - GB-impute and GB-MRM - GB-MCAR include zero", "statistics.json cluster_sensitivity",
    cl["GB-impute"]["ci_lo"] < 0 < cl["GB-impute"]["ci_hi"] and cl["GB-MCAR"]["ci_lo"] < 0 < cl["GB-MCAR"]["ci_hi"], "")
sc = R[(R.testbed == "C") & (R.kind == "main")].groupby(["scenario", "method"]).auroc_cross.mean().unstack()
chk("C-SC4", "SC4: GB-native falls far below chance (0.204) while GB-MRM reaches 0.450 and GB-presence 0.061", "raw_results.csv",
    abs(sc.loc["SC4", "GB-native"] - 0.204) < 0.002 and abs(sc.loc["SC4", "GB-MRM"] - 0.450) < 0.002 and abs(sc.loc["SC4", "GB-presence"] - 0.061) < 0.002, sc.loc["SC4", ["GB-native", "GB-MRM", "GB-presence", "GB-MCAR"]].round(3).to_dict())
chk("C-MCAR-within-0.02", "In the mean of every scenario GB-MCAR is within 0.02 AUROC of GB-MRM", "raw_results.csv", ((sc["GB-MRM"] - sc["GB-MCAR"]).abs() < 0.02).all(), round((sc["GB-MRM"] - sc["GB-MCAR"]).abs().max(), 4))
ab = ST["ablation"]["C"]["mean_auroc_cross"]
chk("C-dup", "C: unmasked duplication does not reproduce the gain (|MRM-dup - GB-native| < 0.01)", "statistics.json ablation.C", abs(ab["MRM-dup"] - ab["GB-native"]) < 0.01, f"{ab['MRM-dup']:.4f} vs {ab['GB-native']:.4f}")
chk("C-amount", "C: more copies and a higher maximum rate help (K6 > full > K1; rho75 > full > rho25)", "statistics.json ablation.C", ab["MRM-K6"] > ab["GB-MRM"] > ab["MRM-K1"] and ab["MRM-rho75"] > ab["GB-MRM"] > ab["MRM-rho25"], {k: round(ab[k], 4) for k in ("MRM-K1", "GB-MRM", "MRM-K6", "MRM-rho25", "MRM-rho75")})
chk("C-noBlock", "C: removing block outage from the mixture does not hurt (noBlock >= full)", "statistics.json ablation.C", ab["MRM-noBlock"] >= ab["GB-MRM"], f"{ab['MRM-noBlock']:.4f} vs {ab['GB-MRM']:.4f}")
chk("C-presence-loses-gain", "C: adding presence features to MRM loses most of the gain (MRM-presence closer to native than to GB-MRM)", "statistics.json ablation.C", abs(ab["MRM-presence"] - ab["GB-native"]) < abs(ab["MRM-presence"] - ab["GB-MRM"]), round(ab["MRM-presence"], 4))
d = ST["diagnostic_spearman"]
chk("MTRS-SC1b", "SC1b: mean MTRS equals mean realised loss (within 0.01) and Spearman rho is high", "statistics.json diagnostic_spearman", abs(d["C:SC1b|GB-native"]["mean_mtrs"] - d["C:SC1b|GB-native"]["mean_degradation"]) < 0.01 and d["C:SC1b|GB-native"]["rho"] > 0.7, {k: round(d["C:SC1b|GB-native"][k], 3) for k in ("mean_mtrs", "mean_degradation", "rho")})
chk("MTRS-blind", "SC3 and SC4: MTRS is near zero while the realised loss is large (> 0.2)", "statistics.json diagnostic_spearman", all(abs(d[f"C:{s}|GB-native"]["mean_mtrs"]) < 0.02 and d[f"C:{s}|GB-native"]["mean_degradation"] > 0.2 for s in ("SC3", "SC4")), {s: (round(d[f"C:{s}|GB-native"]["mean_mtrs"], 3), round(d[f"C:{s}|GB-native"]["mean_degradation"], 3)) for s in ("SC3", "SC4")})

mv = ST.get("masked_validation", {})
if "C" in mv and "N2" in mv:
    chk("A10-C-ranking", "A10 (C): masked-validation early stopping leaves MRM-mval below MCAR-mval and both far above GB-native", "statistics.json masked_validation",
        mv["C"]["pairs"]["MRM-mval|MCAR-mval"]["mean_delta"] < 0 and mv["C"]["mean_cross"]["MRM-mval"] - mv["C"]["mean_cross"]["GB-native"] > 0.04, {k: round(v, 4) for k, v in mv["C"]["mean_cross"].items()})
    chk("A10-N2-insite", "A10 (N2): MRM-mval has a higher in-site AUROC than GB-MRM but still below GB-native", "statistics.json masked_validation",
        mv["N2"]["mean_in_site"]["GB-MRM"] < mv["N2"]["mean_in_site"]["MRM-mval"] < mv["N2"]["mean_in_site"]["GB-native"], {k: round(v, 4) for k, v in mv["N2"]["mean_in_site"].items()})

# ---- robustness, tuned, leakage
rb = ST["n1_robustness_vs_native"]
k0 = [k for k in rb if k.startswith("sev|mcar|0.0|GB-presence")]; k5 = [k for k in rb if k.startswith("sev|mcar|0.5|GB-presence")]; k7 = [k for k in rb if k.startswith("sev|mcar|0.7|GB-presence")]
if k0 and k5 and k7:
    chk("N1-presence-fragile", "N1 robustness: GB-presence is ahead of GB-native with no extra missingness and behind it at 50% and 70% extra MCAR missingness", "statistics.json n1_robustness_vs_native",
        rb[k0[0]]["mean_delta_vs_native"] > 0 > rb[k5[0]]["mean_delta_vs_native"] and rb[k7[0]]["mean_delta_vs_native"] < rb[k5[0]]["mean_delta_vs_native"], [round(rb[k][("mean_delta_vs_native")], 4) for k in (k0[0], k5[0], k7[0])])
chk("leak-permutation", "Permuted-label control: mean in-site AUROC within 0.03 of 0.5 for GB-native and GB-MRM", "leakage_checks.json", LK["n1_permuted_label_pass_mean_within_0.03_of_0.5"], {m: round(v["mean"], 3) for m, v in LK["n1_permuted_label_summary"].items()})
chk("leak-splits", "N1 splits are disjoint over stays for all seeds and hospitals share no stay id; N2 splits are disjoint; N3 is chronological", "leakage_checks.json",
    LK["n1_split_disjoint_all_seeds"] and LK["n1_hospitals_share_no_stay_id"] and LK["n2_row_splits_disjoint"] and LK["n3_chronological_train_val_test"], "")
chk("leak-no-label-arg", "The masking function has no label argument", "leakage_checks.json", not LK["mrm_drop_has_label_argument"], LK["mrm_drop_signature"])
tuned = ROOT / "results" / "raw_results_tuned.csv"
if tuned.exists():
    t = pd.read_csv(tuned); tc = t[t.testbed == "C"].groupby("method").auroc_cross.mean()
    chk("tuned-C", "Tuned-baseline check on C: GB-MRM still ahead of GB-native", "raw_results_tuned.csv", tc["GB-MRM"] > tc["GB-native"], tc.round(4).to_dict())

# ---- stage 2 (A11, A12): re-fit determinism, H4-H6, sweep, audit
det = FU["determinism"]
chk("S2-determinism", "The stage-2 re-fit reproduces the stage-1 rows of GB-native, GB-presence, GB-MCAR and GB-MRM exactly on all four testbeds (cross-site AUROC, in-site AUROC, MTRS, degradation)", "statistics_followup.json determinism",
    all(v[k] == 0.0 for v in det.values() for k in v if k.startswith("max_abs_dev")), {tb: v["n_rows_compared"] for tb, v in det.items()})
h4 = FU["H4"]["by_method"]["GB-native"]
chk("S2-H4-verdict", "H4 is NOT supported: the pooled criterion is met (lower limit of rho(E) > 0.2) but the lower limit within SC3+SC4 is not above 0", "hypotheses_followup.json H4",
    HF["H4"]["pooled_lower_ci_gt_0.2"] and not HF["H4"]["SC3+SC4_lower_ci_gt_0"] and not HF["H4"]["supported"] and h4["pooled"]["exposure"]["lo"] > 0.2 and h4["SC3+SC4"]["exposure"]["lo"] <= 0,
    {"pooled_lo": round(h4["pooled"]["exposure"]["lo"], 3), "SC34_lo": round(h4["SC3+SC4"]["exposure"]["lo"], 4)})
chk("S2-H4-gain", "Pooled rho(E) exceeds rho(MTRS) and the paired bootstrap interval of the difference excludes zero", "statistics_followup.json H4",
    h4["pooled_rho_E_minus_rho_MTRS"]["lo"] > 0 and h4["pooled"]["exposure"]["rho"] > h4["pooled"]["mtrs"]["rho"], {"rho_E": round(h4["pooled"]["exposure"]["rho"], 3), "rho_MTRS": round(h4["pooled"]["mtrs"]["rho"], 3)})
chk("S2-ARS-adds-only-in-SC34", "Without SC3 and SC4, rho(E) is not clearly above rho(MTRS) (ARS adds nothing where MTRS was informative; difference of point estimates < 0.1)", "statistics_followup.json H4",
    abs(h4["pooled_without_SC3_SC4"]["exposure"]["rho"] - h4["pooled_without_SC3_SC4"]["mtrs"]["rho"]) < 0.1, {k: round(h4["pooled_without_SC3_SC4"][k]["rho"], 3) for k in ("exposure", "mtrs")})
C34 = FU["mean_by_testbed_method"]["C_by_scenario"]
chk("S2-ARS-sees-SC34", "SC3 and SC4: ARS of GB-native is large (> 0.2) while MTRS is near zero (< 0.02)", "statistics_followup.json mean_by_testbed_method",
    all(C34[s_]["GB-native"]["ars"] > 0.2 and abs(C34[s_]["GB-native"]["mtrs"]) < 0.02 for s_ in ("SC3", "SC4")), {s_: (round(C34[s_]["GB-native"]["ars"], 3), round(C34[s_]["GB-native"]["mtrs"], 3)) for s_ in ("SC3", "SC4")})
h5 = HF["H5"]
chk("S2-H5", "H5 is supported: GB-ABM beats GB-MCAR on SC3 and on SC4 with Holm p < 0.05, in all twelve datasets", "hypotheses_followup.json H5",
    h5["supported"] and all(h5[s_]["p_holm"] < 0.05 and h5[s_]["mean_delta"] > 0 and h5[s_]["win_rate"] == 1.0 for s_ in ("SC3", "SC4")), {s_: round(h5[s_]["mean_delta"], 4) for s_ in ("SC3", "SC4")})
h6 = HF["H6"]
chk("S2-H6", "H6 is NOT supported: (a) fails in A->B, (b) fails (N2 interval too wide), (c) holds", "hypotheses_followup.json H6",
    (not h6["supported"]) and h6["flags_a_b_c"] == [False, False, True] and h6["a_N1"]["by_direction"]["A->B"]["ci_lo"] < -0.005 and h6["b_N2"]["ci_lo"] < -0.005 and h6["c_C_no_association_shift"]["ci_lo"] > -0.005,
    {"a_A->B": round(h6["a_N1"]["by_direction"]["A->B"]["mean_delta"], 4), "b_N2_lo": round(h6["b_N2"]["ci_lo"], 4), "c": round(h6["c_C_no_association_shift"]["mean_delta"], 4)})
bg = FU["sweep"]["by_g"]; gs = ["0", "0.1", "0.2", "0.3", "0.4"]
chk("S2-sweep-monotone", "Dose-response: GB-native ARS and realised loss, and the gain of GB-ABM over GB-MCAR and over GB-native, increase monotonically with the gap g", "statistics_followup.json sweep",
    all(all(bg[a_][k] < bg[b_][k] for a_, b_ in zip(gs[:-1], gs[1:])) for k in ("native_mean_ars", "native_mean_degradation", "abm_minus_mcar", "abm_minus_native")), {g_: round(bg[g_]["abm_minus_mcar"], 4) for g_ in gs})
chk("S2-sweep-MTRS-zero", "Dose-response: the MTRS of GB-native stays below 0.01 at every g", "statistics_followup.json sweep", all(bg[g_]["native_mean_mtrs"] < 0.01 for g_ in gs), {g_: round(bg[g_]["native_mean_mtrs"], 4) for g_ in gs})
chk("S2-sweep-g0.1-outside-band", "The recorded expectation (|gain over MCAR| <= 0.005 at g <= 0.1) holds at g = 0 and is exceeded at g = 0.1 (reported as such in the text)", "statistics_followup.json sweep",
    abs(bg["0"]["abm_minus_mcar"]) <= 0.005 and abs(bg["0.1"]["abm_minus_mcar"]) > 0.005, {g_: round(bg[g_]["abm_minus_mcar"], 4) for g_ in ("0", "0.1")})
n1 = {r["direction"] + "|" + r["baseline"]: r for r in FU["H6"]["N1_cluster_bootstrap"]}
chk("S2-N1-ABM-vs-native", "N1: GB-ABM is below GB-native in A->B (interval excludes zero) and not distinguishable from it in B->A; GB-presence is ahead of GB-ABM in A->B", "statistics_followup.json H6.N1_cluster_bootstrap",
    n1["A->B|GB-native"]["ci_hi"] < 0 and n1["B->A|GB-native"]["ci_lo"] < 0 < n1["B->A|GB-native"]["ci_hi"] and n1["A->B|GB-presence"]["ci_hi"] < 0, {k: round(v["delta_mean_over_seeds"], 4) for k, v in n1.items() if k.endswith("GB-native")})
cs = FU["secondary"]["cluster_sensitivity_ABM"]
chk("S2-N3-small-cost", "N3: GB-ABM is below GB-native by a small, consistent amount (interval excludes zero, |delta| < 0.002, favoured in at most 2 of 12 stations)", "statistics_followup.json secondary",
    cs["N3"]["GB-native"]["ci_hi"] < 0 and abs(cs["N3"]["GB-native"]["mean_delta"]) < 0.002 and cs["N3"]["GB-native"]["clusters_favouring_first"] <= 2, round(cs["N3"]["GB-native"]["mean_delta"], 4))
ins = FU["secondary"]["in_site_cost"]
chk("S2-pure-in-site", "GB-ABM-pure loses more in-site AUROC than GB-ABM on C and on N2", "statistics_followup.json secondary.in_site_cost",
    all(ins[f"{tb}|GB-ABM-pure"]["mean_in_site_delta_vs_native"] < ins[f"{tb}|GB-ABM"]["mean_in_site_delta_vs_native"] for tb in ("C", "N2")), {k: round(v["mean_in_site_delta_vs_native"], 4) for k, v in ins.items() if k.startswith(("C|", "N2|"))})
at = AUD["by_testbed_mean"]
chk("S2-audit-natural-weak", "Natural class-wise observation gaps are weak: mean source association < 0.06 on N1, N2 and N3 (injected sweep: 0.1-0.4)", "association_shift_audit.json",
    all(at[tb]["source_assoc"] < 0.06 for tb in ("N1", "N2", "N3")), {tb: round(at[tb]["source_assoc"], 4) for tb in ("N1", "N2", "N3")})

sh = FU["shape"]
chk("S2-A13-SP3-CV3", "A13: in SP3 and CV3 the ARS of GB-native is above 0.02 and GB-ABM beats GB-MCAR (interval excludes zero), by less than in SC3 (SP3) and less in CV3 than in SP3", "statistics_followup.json shape",
    all(sh[k]["native_mean_ars"] > 0.02 and sh[k]["abm_minus_mcar"]["ci_lo"] > 0 for k in ("SP3", "CV3")) and sh["SP3"]["abm_minus_mcar"]["mean_delta"] < sh["SC3"]["abm_minus_mcar"]["mean_delta"] and sh["CV3"]["abm_minus_mcar"]["mean_delta"] < sh["SP3"]["abm_minus_mcar"]["mean_delta"],
    {k: round(sh[k]["abm_minus_mcar"]["mean_delta"], 4) for k in ("SP3", "CV3", "SC3")})
chk("S2-A13-NC3-part2", "A13 negative control: |GB-ABM - GB-MCAR| <= 0.005 in NC3 and the interval of the difference includes zero", "statistics_followup.json shape",
    abs(sh["NC3"]["abm_minus_mcar"]["mean_delta"]) <= 0.005 and sh["NC3"]["abm_minus_mcar"]["ci_lo"] < 0 < sh["NC3"]["abm_minus_mcar"]["ci_hi"], round(sh["NC3"]["abm_minus_mcar"]["mean_delta"], 4))
chk("S2-A13-NC3-part1-missed", "A13 recorded expectation 'NC3 ARS within 0.01 of zero' was MISSED (reported as such); NC3 ARS equals the SC0 floor within 0.005", "statistics_followup.json shape",
    sh["NC3"]["native_mean_ars"] > 0.01 and abs(sh["NC3"]["native_mean_ars"] - sh["SC0"]["native_mean_ars"]) < 0.005, {k: round(sh[k]["native_mean_ars"], 4) for k in ("NC3", "SC0")})
hc = FU["H4_cluster_post_hoc"]["GB-native"]
chk("S2-H4-cluster-posthoc", "Post hoc cluster-level H4: pooled lower limit > 0.2 (28 clusters) and the SC3+SC4 lower limit > 0 (12 dataset clusters), while the pre-registered unit-level verdict stays 'not supported'", "statistics_followup.json H4_cluster_post_hoc",
    hc["pooled"]["rho_E_ci"]["lo"] > 0.2 and hc["pooled"]["n_clusters"] == 28 and hc["SC3+SC4"]["lo"] > 0 and not HF["H4"]["supported"], {"pooled_lo": round(hc["pooled"]["rho_E_ci"]["lo"], 3), "SC34_lo": round(hc["SC3+SC4"]["lo"], 3)})
import inspect, sys as _sys
_sys.path.insert(0, str(ROOT / "code"))
from src.preprocessing.masking import abm_drop, class_rates
chk("S2-ABM-source-only", "ABM and ARS take only source arrays: abm_drop and class_rates have no target argument (signature check)", "src/preprocessing/masking.py",
    not any("target" in p_ for fn in (abm_drop, class_rates) for p_ in inspect.signature(fn).parameters), str(inspect.signature(abm_drop)))

# ---------------------------------------------------------------- stage 3 (A14-A16)
chk("S3-determinism", "The stage-3 re-fits (permutation null; ARS variants) reproduce the stored stage-2 AUROC, MTRS and ARS exactly on all four testbeds", "statistics_stage3.json determinism, A16_determinism",
    all(v[k] == 0.0 for blk in ("determinism", "A16_determinism") for v in S3[blk].values() for k in v if k.startswith("max_abs_dev")), {b: {t: v["n_rows_compared"] for t, v in S3[b].items()} for b in ("determinism", "A16_determinism")})
chk("S3-H7", "H7 holds: on the nine held-out tasks GB-ABM beats GB-MCAR in SC3 and SC4 in all nine tasks, Holm p < 0.05", "statistics_stage3.json H7",
    S3["H7"]["supported"] and all(S3["H7"][k]["n_favouring_first"] == 9 and S3["H7"][k]["p_holm"] < 0.05 for k in ("SC3", "SC4")), {k: round(S3["H7"][k]["mean_delta"], 4) for k in ("SC3", "SC4")})
chk("S3-H8-not-supported", "H8 is NOT supported: criteria (a) and (b) hold but the permutation test rejects in more than 15% of association-free fits (upper bound above 0.15)", "statistics_stage3.json H8",
    (not S3["H8"]["supported"]) and S3["H8"]["flags"]["a_auroc_lower_gt_0.8"] and S3["H8"]["flags"]["b_better_than_mtrs_lower_gt_0"] and (not S3["H8"]["flags"]["c_fpr_upper_le_0.15"]) and S3["H8"]["fpr"]["rate"] > 0.3, round(S3["H8"]["fpr"]["rate"], 3))
chk("S3-H9", "H9 holds: GB-ABM is non-inferior to GB-native on the held-out association-free scenarios (lower bound > -0.005)", "statistics_stage3.json H9",
    S3["H9"]["supported"] and S3["H9"]["ci_lo"] > -0.005, round(S3["H9"]["mean_delta"], 4))
chk("S3-H10", "H10 holds: ARS^val detection AUROC lower bound > 0.8, better than MTRS (lower bound > 0), and the rule ARS^val > 0.02 flags at most 15% (upper bound) of association-free held-out units", "statistics_stage3.json H10",
    S3["H10"]["supported"] and all(S3["H10"]["flags"].values()), {"auroc": round(S3["H10"]["auroc"]["ars_val"]["auroc"], 3), "fpr_hi": round(S3["H10"]["flag_rule"]["ars_val"]["fpr_ci_hi"], 3)})
chk("S3-A14-expectation-missed", "A14 recorded expectation (i) was MISSED on the development tasks: the mean ARS excess of an association-free scenario exceeds 0.005 in at least four of six scenarios, and the false-positive rate of the permutation test is above 0.15", "statistics_stage3.json dev_scenario_means, dev_detection",
    sum(S3["dev_scenario_means"][k]["ars_excess"] > 0.005 for k in ("SC0", "SC1a", "SC1b", "SC2", "SC5", "NC3")) >= 4 and S3["dev_detection"]["fpr"]["rate"] > 0.15, round(S3["dev_detection"]["fpr"]["rate"], 3))
chk("S3-floor-size", "The raw ARS floor in association-free scenarios falls with training-set size (Spearman rho < -0.5, 21 tasks) and is above 0.01 on tasks with < 2000 training rows but below 0.003 with >= 4000", "statistics_stage3.json floor_summary",
    S3["floor_summary"]["floor_vs_train_size"]["spearman_rho"] < -0.5 and S3["floor_summary"]["floor_vs_train_size"]["n_datasets"] == 21 and S3["floor_summary"]["floor_vs_train_size"]["mean_ars_below_2000_rows"] > 0.01 and S3["floor_summary"]["floor_vs_train_size"]["mean_ars_at_least_4000_rows"] < 0.003,
    {k: round(v, 4) for k, v in S3["floor_summary"]["floor_vs_train_size"].items() if isinstance(v, float)})
chk("S3-A16-rev-negative", "A16 expectation (i) met narrowly: ARS_rev averages below -0.005 over the association-free development scenarios", "statistics_stage3.json floor_summary", S3["floor_summary"]["dev_A16"]["ars_rev"] < -0.005, round(S3["floor_summary"]["dev_A16"]["ars_rev"], 4))
chk("S3-A16-NC3-missed", "A16 expectation (ii) MISSED narrowly: of the six association-free development scenarios five have a mean ARS^val within 0.005 of zero and NC3 is just outside (0.005 < value < 0.006)", "statistics_stage3.json A16_dev_scenario_means",
    sum(abs(S3["A16_dev_scenario_means"][k]["ars_val"]) <= 0.005 for k in ("SC0", "SC1a", "SC1b", "SC2", "SC5", "NC3")) == 5 and 0.005 < S3["A16_dev_scenario_means"]["NC3"]["ars_val"] < 0.006, round(S3["A16_dev_scenario_means"]["NC3"]["ars_val"], 4))
dd = S3["A16_dev_detection"]
chk("S3-A16-dev-vs-raw", "Post hoc, development tasks: ARS^val has a higher detection AUROC than the raw ARS (paired interval excludes zero) and flags far fewer association-free units at 0.02 (raw >= 0.10, ARS^val <= 0.05)", "statistics_stage3.json A16_dev_detection, A16_dev_flag_rule",
    dd["paired"]["ars_val_minus_ars"]["ci_lo"] > 0 and S3["A16_dev_flag_rule"]["ars"]["fpr"] >= 0.10 and S3["A16_dev_flag_rule"]["ars_val"]["fpr"] <= 0.05, {"delta": round(dd["paired"]["ars_val_minus_ars"]["delta"], 3), "fpr_raw": round(S3["A16_dev_flag_rule"]["ars"]["fpr"], 3), "fpr_val": round(S3["A16_dev_flag_rule"]["ars_val"]["fpr"], 3)})
chk("S3-heldout-raw-ties", "On the held-out tasks the raw ARS is not distinguishable from ARS^val (paired difference interval includes values within 0.01 of zero; the manuscript says the advantage rests on the development tasks)", "statistics_stage3.json H10.paired",
    abs(S3["H10"]["paired"]["ars_val_minus_ars"]["delta"]) < 0.01 and S3["H10"]["paired"]["ars_val_minus_ars"]["ci_hi"] < 0.02, {k: round(v, 4) for k, v in S3["H10"]["paired"]["ars_val_minus_ars"].items()})
chk("S3-CV3-missed", "The fixed rule ARS^val > 0.02 flags none of the CV3 units on the held-out tasks (power 0.86 overall)", "statistics_stage3.json H10.flag_rate_by_scenario",
    S3["H10"]["flag_rate_by_scenario"]["CV3"] == 0.0 and abs(S3["H10"]["flag_rule"]["ars_val"]["power"] - 54 / 63) < 1e-9, round(S3["H10"]["flag_rule"]["ars_val"]["power"], 3))
hv_ = S3["A16_H4_post_hoc"]["same_units_as_H4"]
chk("S3-H4-posthoc-replicates-A11", "The post hoc recomputation of H4 reproduces the A11 numbers for E (pooled 0.49 [0.35, 0.61]) on the same 228 units and gives a lower SC3+SC4 limit just above zero for max(MTRS, ARS^val), while the A11 verdict stays 'not supported'", "statistics_stage3.json A16_H4_post_hoc, statistics_followup.json H4",
    hv_["n_units"] == 228 and abs(hv_["pooled"]["E"]["rho"] - FU["H4"]["by_method"]["GB-native"]["pooled"]["exposure"]["rho"]) < 1e-9 and 0 < hv_["SC3+SC4"]["exposure_val"]["lo"] < 0.05 and not HF["H4"]["supported"], {"rho_val": round(hv_["pooled"]["exposure_val"]["rho"], 3), "sc34_lo": round(hv_["SC3+SC4"]["exposure_val"]["lo"], 3)})
pn = S3["A16_natural"]
chk("S3-natural-pattern", "Natural testbeds: ARS^val is below 0.02 on N1 and N3 and above 0.02 on N2; in N2 MTRS + ARS^val overshoot the realised loss", "statistics_stage3.json A16_natural",
    pn["N1"]["ars_val"] < 0.02 and pn["N3"]["ars_val"] < 0.02 and pn["N2"]["ars_val"] > 0.02 and pn["N2"]["mtrs"] + pn["N2"]["ars_val"] > pn["N2"]["degradation"], {k: round(pn[k]["ars_val"], 4) for k in ("N1", "N2", "N3")})
chk("S3-held-out-disjoint", "The nine held-out tasks are disjoint from the twelve development tasks", "results/raw_results_C_heldout.csv, raw_results_C_arsnull.csv",
    (lambda a, b: len(a) == 12 and len(b) == 9 and not (a & b))(set(pd.read_csv(ROOT / "results" / "raw_results_C_arsnull.csv").dataset), set(pd.read_csv(ROOT / "results" / "raw_results_C_heldout.csv").dataset)), "12 / 9")

fails = [c for c in checks if not c[3]]
out = ["# Claim–evidence audit (machine-checked)", "",
       f"Generated by `code/scripts/claim_audit.py` from `results/raw_results.csv`, `results/statistics.json`, `results/hypotheses.json`, `results/statistics_followup.json`, `results/hypotheses_followup.json`, `results/statistics_stage3.json`, `results/hypotheses_stage3.json`, `supplementary/association_shift_audit.json` and `supplementary/leakage_checks.json`. "
       f"**{len(checks) - len(fails)} of {len(checks)} checks pass.**", "",
       "Each row restates a claim made in the manuscript and tests it against the released result files. A failing row would mean the text must be changed.", "",
       "| ID | Claim in the manuscript | Evidence | Result | Observed |", "|---|---|---|---|---|"]
for cid, claim, ev, ok, val in checks:
    out.append(f"| {cid} | {claim} | `{ev}` | {'PASS' if ok else '**FAIL**'} | {val} |")
(ROOT / "REVIEW").mkdir(exist_ok=True); (ROOT / "REVIEW" / "claim_evidence_audit.md").write_text("\n".join(out) + "\n")
print(f"{len(checks) - len(fails)}/{len(checks)} pass"); [print("FAIL", c[0], c[4]) for c in fails]
sys.exit(1 if fails else 0)
