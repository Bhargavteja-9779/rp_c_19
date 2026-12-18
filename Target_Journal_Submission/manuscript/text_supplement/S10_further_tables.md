## S10. Further tables and figures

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
