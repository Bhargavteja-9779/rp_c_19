# Appendix: additional results

## A1. What drives the stage-1 gain under injected shift? Ablations (RQ4)

The ablation variants (Table <<TAB_ABLATION>>, Fig. <<FIG_ABLATION>>) separate three possible explanations for the gain of GB-MRM over GB-native in C. *Data volume* is not the explanation: stacking three unmasked copies (MRM-dup) gives <<@ab|C|MRM-dup>> against <<@ab|C|GB-native>> for GB-native and <<@ab|C|GB-MRM>> for GB-MRM. *Mechanism diversity* is not the explanation either: removing the block-outage mechanism improves the full recipe (MRM-noBlock <<@abd|C|MRM-noBlock>> relative to GB-MRM, Holm p <<@abp|C|MRM-noBlock>>), removing MAR or MNAR changes it by <<@abd|C|MRM-noMAR>> and <<@abd|C|MRM-noMNAR>>, and MCAR-only masking is at least as good (GB-MCAR <<@ab|C|GB-MCAR>>). What does matter is the *amount* of masking: relative to GB-MRM, the mean AUROC changes by <<@abd|C|MRM-K1>> with one copy instead of three (Holm p <<@abp|C|MRM-K1>>), by <<@abd|C|MRM-K6>> with six copies (<<@abp|C|MRM-K6>>), by <<@abd|C|MRM-rho75>> when the maximum masking rate is raised from 0.5 to 0.75 (<<@abp|C|MRM-rho75>>) and by <<@abd|C|MRM-rho25>> when it is lowered to 0.25 (<<@abp|C|MRM-rho25>>). Masking the derived features instead of the raw events (MRM-featlevel) is no different from the full recipe (<<@abd|C|MRM-featlevel>>), and adding the presence block (MRM-presence) loses most of the gain (<<@ab|C|MRM-presence>>), plausibly because the model can again rely on the signal that the deployment shift destroys (not tested separately). On N1 no variant exceeds GB-native (<<@ab|N1|GB-native>>); the unmasked duplicate control alone already lowers the N1 AUROC to <<@ab|N1|MRM-dup>> (GB-MRM <<@ab|N1|GB-MRM>>, GB-native <<@ab|N1|GB-native>>), so most of the N1 gap between GB-MRM and GB-native is attributable to stacking copies (which changes how early stopping and the regularisation of the trees behave) rather than to the masking itself. N1 has only two units, so these N1 comparisons are descriptive.

The pre-registered recipe draws the mechanism of each of the three copies independently, so a single model often sees few mechanisms. Replaying the random stream (Supplementary, `mrm_mechanism_coverage_N1.csv`), a GB-MRM model on N1 contains on average <<@cov|GB-MRM|n_distinct|%.1f>> distinct mechanisms among its three masked copies; MAR was drawn in <<@cov|GB-MRM|has_mar|pct>> of the ten (direction, seed) models, MNAR in <<@cov|GB-MRM|has_mnar|pct>> and block outage in <<@cov|GB-MRM|has_block|pct>>. The leave-one-mechanism-out ablations are therefore partly confounded by which mechanisms happened to be realised (in the first N1 seed the MRM-noMAR and MRM-noMNAR models were identical because both drew three block outages), and they should be read as a sensitivity analysis of the recipe, not as a clean attribution.

**Early stopping on masked validation data (post hoc, A10).** A reviewer objection to the recipe is that early stopping on the *unmasked* validation split selects a model that is too reliant on the signals masking tries to remove. For the i.i.d. tabular testbeds we therefore reran GB-MRM and GB-MCAR with an early-stopping set made of the unmasked validation rows plus three copies masked with the same mixture (MRM-mval, MCAR-mval; Table <<TAB_MASKEDVAL>>). In C this helps both recipes slightly (MRM-mval versus GB-MRM <<@mv|C|MRM-mval|GB-MRM|mean_delta|%+.4f>>, Wilcoxon p <<@mv|C|MRM-mval|GB-MRM|wilcoxon_p|peq>>, ahead in <<@mv|C|MRM-mval|GB-MRM|clusters_favouring_first|%d>> of <<@mv|C|MRM-mval|GB-MRM|n_clusters|%d>> datasets; MCAR-mval versus GB-MCAR <<@mv|C|MCAR-mval|GB-MCAR|mean_delta|%+.4f>>, p <<@mv|C|MCAR-mval|GB-MCAR|wilcoxon_p|peq>>), but it does not change the ranking: MRM-mval remains below MCAR-mval (<<@mv|C|MRM-mval|MCAR-mval|mean_delta|%+.4f>>, p <<@mv|C|MRM-mval|MCAR-mval|wilcoxon_p|peq>>, ahead in only <<@mv|C|MRM-mval|MCAR-mval|clusters_favouring_first|%d>> of <<@mv|C|MRM-mval|MCAR-mval|n_clusters|%d>> datasets) and both remain far above GB-native (<<@mvm|C|MRM-mval|mean_cross|%.3f>> and <<@mvm|C|MCAR-mval|mean_cross|%.3f>> versus <<@mvm|C|GB-native|mean_cross|%.3f>>). In N2, MRM-mval raises the mean cross-site AUROC from <<@mvm|N2|GB-MRM|mean_cross|%.3f>> to <<@mvm|N2|MRM-mval|mean_cross|%.3f>> (p <<@mv|N2|MRM-mval|GB-MRM|wilcoxon_p|peq>>) and the in-site AUROC from <<@mvm|N2|GB-MRM|mean_in_site|%.3f>> to <<@mvm|N2|MRM-mval|mean_in_site|%.3f>>, against <<@mvm|N2|GB-native|mean_in_site|%.3f>> for GB-native, so part of the in-site cost in small sites is an early-stopping effect; MCAR-mval is unchanged (<<@mv|N2|MCAR-mval|GB-MCAR|mean_delta|%+.4f>>). The N1 features are derived from event sequences and this variant is not defined there. None of these comparisons is part of the pre-registered hypotheses, none is corrected for multiplicity, and none changes a verdict on H1–H3.

![[fig:ablation|Ablations of the MRM design. Difference in mean cross-site AUROC to the full GB-MRM (positive = better than full GB-MRM); blue: MRM variants, orange: GB-native and GB-MCAR. N2 and C show the mean paired difference over units with a 95% percentile-bootstrap interval; N1 has two units and shows point differences only. MRM-dup: three unmasked copies (volume control); MRM-strat: post hoc variant with mechanisms drawn without replacement.]]

## A2. Robustness, training size and tuning (RQ5)

Adding random missingness to the target hospital (Fig. <<FIG_ROBUST>>a, Table <<TAB_ROBUST>>) reproduces the premise of the study for the presence variant. Relative to GB-native, GB-presence is <<@rob|sev|mcar|0.0|GB-presence|mean_delta_vs_native|%+.4f>> AUROC without extra missingness, <<@rob|sev|mcar|0.5|GB-presence|mean_delta_vs_native|%+.4f>> with 50% and <<@rob|sev|mcar|0.7|GB-presence|mean_delta_vs_native|%+.4f>> with 70% extra missingness (paired over the ten direction × seed cells; at 70% it is lower in every cell). Masked training does not overtake native handling at any level: GB-MRM is <<@rob|sev|mcar|0.0|GB-MRM|mean_delta_vs_native|%+.4f>>, <<@rob|sev|mcar|0.3|GB-MRM|mean_delta_vs_native|%+.4f>> and <<@rob|sev|mcar|0.7|GB-MRM|mean_delta_vs_native|%+.4f>> at 0%, 30% and 70% extra missingness, and GB-MCAR <<@rob|sev|mcar|0.0|GB-MCAR|mean_delta_vs_native|%+.4f>>, <<@rob|sev|mcar|0.3|GB-MCAR|mean_delta_vs_native|%+.4f>> and <<@rob|sev|mcar|0.7|GB-MCAR|mean_delta_vs_native|%+.4f>>. Full outage of the laboratory feed changes all methods by less than 0.002 AUROC relative to GB-native (GB-MRM <<@rob|sev|lab_outage|1.0|GB-MRM|mean_delta_vs_native|%+.4f>>), and under measurement noise the presence variant gains (<<@rob|sev|noise|0.3|GB-presence|mean_delta_vs_native|%+.4f>> at 0.3 SD) while GB-MRM loses (<<@rob|sev|noise|0.3|GB-MRM|mean_delta_vs_native|%+.4f>>). With ten paired cells per level these sweeps are descriptive; no formal test was planned for them.

Reducing the number of source training stays (Fig. <<FIG_ROBUST>>d, Table <<TAB_TRAINSIZE>>) did not reveal a small-sample regime in which masking helps: GB-MRM relative to GB-native is <<@rob|size|0.05|GB-MRM|mean_delta_vs_native|%+.4f>> with 5% of the training stays, <<@rob|size|0.1|GB-MRM|mean_delta_vs_native|%+.4f>> with 10%, <<@rob|size|0.25|GB-MRM|mean_delta_vs_native|%+.4f>> with 25% and <<@rob|size|0.5|GB-MRM|mean_delta_vs_native|%+.4f>> with 50%.

The tuned-baseline check (Table <<TAB_TUNED>>) selected one of twelve LightGBM configurations per method by source-validation AUROC on N2, four N3 stations and four C tasks. It does not change the conclusions: on C the tuned GB-MRM exceeds the tuned GB-native by <<@csv|table08_tuned_baselines|Testbed|C|Δ MRM − native|s>> AUROC but not the tuned MCAR-only model (<<@csv|table08_tuned_baselines|Testbed|C|GB-MCAR (tuned)|s>> versus <<@csv|table08_tuned_baselines|Testbed|C|GB-MRM (tuned)|s>>), and the N2 and N3 differences to GB-native are small (<<@csv|table08_tuned_baselines|Testbed|N2|Δ MRM − native|s>> and <<@csv|table08_tuned_baselines|Testbed|N3|Δ MRM − native|s>>).

*Post hoc*, to test whether the instability of independent mechanism draws explains the weak performance of the recipe, MRM-strat draws the three mechanisms without replacement (every model then sees three different families). It did not help: its mean cross-site AUROC is <<@ab|N1|MRM-strat>> on N1 (GB-MRM <<@ab|N1|GB-MRM>>), <<@ab|N2|MRM-strat>> on N2 (<<@ab|N2|GB-MRM>>) and <<@ab|C|MRM-strat>> on C (<<@ab|C|GB-MRM>>; Holm p <<@abp|C|MRM-strat>> against GB-MRM). The instability is a property of the recipe that should be understood by users, but it does not account for the negative result.

![[fig:robust|Robustness of the N1 result, paired with GB-native over the ten direction × seed cells (mean and t-based 95% interval). **a** Extra random missingness added to the target hospital. **b** Fraction of target stays with a complete laboratory-feed outage. **c** Gaussian measurement noise (in units of each variable's SD). **d** Training-set size (share of source training stays); **e** GB-native cross-site AUROC by training-set size and direction.]]

![[fig:error|Error analysis. **a** N1 A→B AUROC by hours since ICU admission. **b** N1 A→B AUROC by tercile of stay-level laboratory measurement density in the target hospital. **c** C series: per-unit AUROC difference GB-MRM − GB-native, sorted. **d** C series: mean AUROC difference to GB-native per scenario for GB-MRM and GB-MCAR.]]

## A3. Cluster-level and duplicate-row sensitivity, and the N1 loss decomposition (stage 1, post hoc)

**Cluster-level sensitivity (post hoc).** The units of N2, N3 and C are not independent: pairs share a source site or station, and the seven scenarios of C share a dataset. When the dataset (C), the source station (N3) or the source site (N2) is resampled as a cluster instead (Table <<TAB_CLUSTER>>), GB-MRM remains ahead of GB-native in C in <<@cl|C|GB-native|clusters_favouring_ref|%d>> of <<@cln|C>> datasets (<<@clci|C|GB-native>>). It is, however, no longer distinguishable from GB-impute (<<@clci|C|GB-impute>>) or GB-MCAR (<<@clci|C|GB-MCAR>>), so the statement that GB-MRM beats eight of nine baselines holds for the unit-level tests but not for the dataset-level analysis. In N3, GB-MRM is below GB-native in all but <<@cl|N3|GB-native|clusters_favouring_ref|%d>> of <<@cln|N3>> source-station clusters (<<@clci|N3|GB-native>>). With four source sites the N2 intervals are wide (GB-MRM − GB-MCAR: <<@clci|N2|GB-MCAR>>) and we draw no conclusion from them.

![[fig:mtrs|MTRS against realised cross-site AUROC loss for GB-native (**a**) and GB-MRM (**b**); one point per unit (N2 site pairs, N3 station pairs, C dataset × scenario) and the two N1 directions. The points at MTRS ≈ 0 with a large realised loss are the label-informative scenarios of C, where the target is observed more often than the source and the association between presence and outcome changes; a rate-matched transplant cannot reproduce such a shift.]]

[[tab:decomp|Natural shift in N1: realised cross-site AUROC loss and the part reproduced by the rate-matched mask transplant (MTRS), mean over five seeds.]]

## A4. Stage-2 stress-test values

[[tab:s2stress|Stage 2: mean MTRS (rate-matched transplant, label-free), ARS (association removal, source labels) and realised cross-site degradation per method, for the natural testbeds and for C with and without the informative-presence scenarios. ABM lowers ARS by design.]]

## A5. Stage-3 details

[[tab:s3heldout|Stage 3 (A15): held-out replication on nine OpenML tasks, mean cross-site AUROC of GB-native and the paired differences GB-ABM − GB-MCAR and GB-ABM − GB-native per scenario (percentile bootstrap over the datasets; ARS of GB-native for reference).]]

[[tab:s3detect|Stage 3: how well each source-only score separates units with an injected presence–label association from units without one (detection AUROC, intervals resample datasets), and the share of units flagged by the fixed rule score > 0.02.]]

[[tab:s3tau|Stage 3 (descriptive): sensitivity of the flagging rule "score > threshold" to the threshold; units are dataset × scenario; intervals resample datasets.]]

[[tab:s3natural|Stage 3: association exposure of GB-native on the natural testbeds; the permutation test of A14 treats rows as independent, which they are not in N1 and N3.]]

[[tab:s3policy|Stage 3 (exploratory): diagnose-then-treat policy, GB-ABM only when the gate exceeds 0.02, mean cross-site AUROC over units.]]

## A6. Further tables and figures

[[tab:main|Main results for every method and testbed: mean ± SD over units of the seed-averaged metric (units: N1 = 2 directions, N2 = 12 site pairs, N3 = 132 station pairs, C = dataset × scenario).]]

[[tab:paired|Paired comparisons of GB-MRM with each baseline (mean difference of cross-site AUROC over units, bootstrap interval, two-sided Wilcoxon p with Holm adjustment over nine baselines, rank-biserial correlation and win rate).]]

[[tab:n1boot|N1: paired stay-level cluster bootstrap of the cross-site AUROC difference GB-MRM − baseline (resampling the stays of the target hospital; mean over five seeds; 500 resamples per seed).]]

[[tab:scen|C series: mean cross-site AUROC per injected scenario (mean over the 12 datasets and seeds). SC0 = no shift; SC1a/SC1b = missing-rate increase (10% to 40% / 70%); SC2 = MCAR to MAR; SC3 = label-informative presence lost at deployment; SC4 = association between presence and label reversed; SC5 = block outage.]]

![[fig:degradation|Realised AUROC loss (in-site minus cross-site; mean ± SD over units) per testbed and method.]]

![[fig:curves|ROC and precision–recall curves of the focal methods on N1 (first seed, 11, shown).]]

![[fig:calibration|Calibration on N1 (reliability curves of the focal methods).]]

![[fig:cd|Mean ranks of the ten methods over units with the Nemenyi critical difference (lower rank = better).]]

![[fig:efficiency|Training time and inference latency per method (N1, mean over runs; log scale).]]

[[tab:efficiency|Training time, inference latency and model size.]]

[[tab:diag|MTRS versus realised cross-site AUROC loss (Spearman correlation across units, percentile-bootstrap interval). C:SCx rows are the secondary per-scenario analyses; "pooled-without-SC3-SC4" is post hoc.]]

[[tab:robust|N1 robustness: cross-site AUROC (mean over seeds and both directions) under additional deployment-time perturbation of the target hospital.]]

[[tab:trainsize|N1: cross-site AUROC versus fraction of source training stays (mean over seeds and both directions).]]

[[tab:cluster|Cluster-level sensitivity analysis (post hoc): resampling unit = source site (N2), source station (N3) or dataset (C). The Holm-adjusted p value is from a Wilcoxon test on the cluster means (not computed with fewer than eight clusters).]]

[[tab:maskedval|Post hoc (A10): early stopping on a masked validation set for the i.i.d. tabular testbeds. Δ is the paired difference to the same recipe with early stopping on the unmasked validation split (mean over units); p values are unadjusted Wilcoxon tests and exploratory.]]

[[tab:tuned|Tuned-baseline check: 12-configuration random search per method, configuration chosen on source-validation AUROC only.]]

[[tab:ablation|Ablations of the MRM design (mean cross-site AUROC over units; Holm-adjusted Wilcoxon p versus full GB-MRM; N1 has two units so no test is reported).]]
