# Review round 4 — baselines and experimental fairness

**Reviewer persona.** Reviewer who has seen many "proposed method wins because baselines were handicapped" papers and looks for the opposite here (is the proposal handicapped?) and for hidden asymmetries.

| # | Finding | Severity | Verdict | Action |
|---|---|---|---|---|
| 4.1 | GB-MRM trains on four times as many rows as GB-native; any gain could come from volume or regularisation. | Major | **Valid.** | Already controlled: `MRM-dup` (three stacked *unmasked* copies, A8). C: 0.7100 vs native 0.7068 vs GB-MRM 0.7552, so volume is not the explanation in C. On N1 the duplicate control recovers most of the gap to GB-native (−0.0041 vs −0.0056), which the Discussion states as a warning about stacking-based augmentation. |
| 4.2 | Default hyper-parameters might favour one method. | Major | **Valid, partly checked.** | A pre-specified tuned-baseline check (12-configuration random search chosen on source validation only) covers GB-native, GB-MCAR and GB-MRM on N2, four N3 stations and four C tasks; conclusions unchanged (C: MRM − native +0.0473, MCAR 0.789 vs MRM 0.784). XGBoost, CatBoost, LR and MLP were not tuned (Limitations "Tuning"). |
| 4.3 | Baseline integrity: LR/MLP earlier looked implausibly bad. | Major | **Real defect found and repaired before the C series.** | A5: division by the standard deviation of source-constant features. Repaired; affected rows recomputed in full; superseded rows are kept in `results/superseded_before_A5/`; disclosed in Deviations and Limitations "Process". |
| 4.4 | Early stopping on *unmasked* validation data may handicap masked training. | Major | **Valid. New experiment requested.** | Carried to round 10 (amendment A10, `MRM-mval`, `MCAR-mval` on N2 and C). |
| 4.5 | GB-IW uses unlabelled target data while the proposal does not; unfair in the other direction. | Minor | **By design.** | Table 1 has an explicit "Uses target data?" column; the Discussion says GB-IW is below GB-native on N1. |
| 4.6 | Strong tabular baselines such as tabular foundation models are missing. | Minor | **Valid.** | Limitations: not CPU-feasible on this machine (gated weights, four cores). |
| 4.7 | The MLP baseline has very large seed variance on N1 (A→B 0.644). | Minor | **Valid.** | Reported with seed spread in Table 5; the MLP does not drive any conclusion. |
| 4.8 | The in-site test is drawn from the same hospital as training, so "in-site cost" is estimated with a different test-set size than cross-site. | Minor | **Acceptable.** | AUROC does not depend on size except through variance; loss differences use the same models. |

**Residual risk after round 4.** The baseline set is unusually complete (nine baselines, two controls, one tuned check). The remaining asymmetry that could change the headline result is the early-stopping choice (4.4, tested in round 10) and untuned non-LightGBM baselines.
