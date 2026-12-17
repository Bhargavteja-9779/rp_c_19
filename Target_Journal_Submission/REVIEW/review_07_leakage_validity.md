# Review round 7 — data leakage and internal validity

**Reviewer persona.** Reviewer whose first question is "where could the test set have leaked into training, early stopping, tuning or augmentation?".
**Method.** Re-read `supplementary/leakage_audit.md`, `code/experiments/leakage_checks.py`, the runners (`runner_sepsis.py`, `runner_tabular.py`) and the masking code; ran the leakage script again with a 10-draw permutation control.

| # | Finding | Severity | Verdict | Action |
|---|---|---|---|---|
| 7.1 | Single-draw permuted-label AUROCs (GB-native 0.424, GB-MRM 0.439) looked like a failed check. | Moderate | **Not a leak, but the original criterion was invalid.** | Positive test rows cluster in a few septic stays, so the AUROC of an uninformative score has large variance (SD ≈ 0.035 across permutations). Replaced by 10 permutations per method: GB-native mean 0.486 (t-test vs 0.5, p = 0.235), GB-MRM 0.487 (p = 0.343); pass criterion "mean within 0.03 of 0.5". The first failing draw and the reason are recorded in `supplementary/leakage_audit.md` §6 (transparency). |
| 7.2 | C series: many exact duplicate rows between train and test in some OpenML tables (kc1 45.5%, pc1 17.1%, spambase 10.3%, pc3 9.3%, pc4 8.9%; the others ≤ 1%). A model that fits training rows closely gains on such rows. | Major | **Valid.** | Identical for every method, so no method is favoured per se, but the margin between GB-MRM and GB-MCAR could depend on it. **Post hoc sensitivity added** (`analysis.py`, key `c_duplicate_sensitivity`; Results paragraph): GB-MRM − GB-MCAR is −0.0083 on the five duplicate-heavy datasets (35 units, p = 0.019) and −0.0008 on the other seven (49 units, p = 0.29); GB-MRM stays ahead of GB-native in both subsets (+0.0524, +0.0456). The nominal disadvantage versus MCAR-only masking is thus carried by the duplicate-heavy datasets. Limitations bullet "Duplicate rows in C" added. |
| 7.3 | Early stopping and MTRS both use the source validation split. | Minor | **Acceptable.** | Neither touches target labels; MTRS also needs target observation rates, declared as a use of target information in Table 1. |
| 7.4 | GB-IW uses unlabelled target presence features. | Minor | **By design,** declared. | Table 1 "Uses target data?" column. |
| 7.5 | N1 cohort rule uses the label. | Moderate | **Disclosed.** | Applied identically to both hospitals and to all methods; limitation stated. |
| 7.6 | Row sub-sampling of non-septic hours in N1. | Minor | **Checked.** | Applied to training and validation rows only (inverse-probability weights); every evaluation set is complete. |
| 7.7 | Unit tests cover stay-grouped splits, causal features (perturbation test) and the absence of a label argument in `mrm_drop`. | — | **Re-run after the code changes of this session: 18/18 pass.** | — |

**Residual risk after round 7.** No leak found. Exact-duplicate rows remain a property of three small defect-prediction tables and are now disclosed and bounded by the sensitivity analysis. The permutation control cannot prove the absence of every leakage path (stated in the audit).
