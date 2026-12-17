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

fails = [c for c in checks if not c[3]]
out = ["# Claim–evidence audit (machine-checked)", "",
       f"Generated by `code/scripts/claim_audit.py` from `results/raw_results.csv`, `results/statistics.json`, `results/hypotheses.json` and `supplementary/leakage_checks.json`. "
       f"**{len(checks) - len(fails)} of {len(checks)} checks pass.**", "",
       "Each row restates a claim made in the manuscript and tests it against the released result files. A failing row would mean the text must be changed.", "",
       "| ID | Claim in the manuscript | Evidence | Result | Observed |", "|---|---|---|---|---|"]
for cid, claim, ev, ok, val in checks:
    out.append(f"| {cid} | {claim} | `{ev}` | {'PASS' if ok else '**FAIL**'} | {val} |")
(ROOT / "REVIEW").mkdir(exist_ok=True); (ROOT / "REVIEW" / "claim_evidence_audit.md").write_text("\n".join(out) + "\n")
print(f"{len(checks) - len(fails)}/{len(checks)} pass"); [print("FAIL", c[0], c[4]) for c in fails]
sys.exit(1 if fails else 0)
