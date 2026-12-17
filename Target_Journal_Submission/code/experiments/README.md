# Experiments

Each experiment of the manuscript is a stage or a script; all of them read `../config/default.yaml` and write to `../../results/`.

| Experiment | Research question | Entry point | Output |
|---|---|---|---|
| Main comparison on N1, N2, N3, C | RQ1, RQ3 | `python run_all.py --mode full --stages main` | `results/raw_results_{N1,N2,N3,C}_main.csv` |
| MRM component ablations and sensitivity (mixture, K, rho_max, event vs feature masking, weight) | RQ4, RQ5 | `--stages ablation` | `results/raw_results_{N1,N2,C}_ablation.csv` |
| Severity sweeps (extra MCAR, laboratory outage, noise) and training-size sweep on N1 | RQ5 | `--stages robustness` (`src/training/robustness.py`, R1/R2) | `results/raw_results_N1_robust_*.csv` |
| Tuned-baseline check (12 configurations, selected on source validation only) | RQ5 | `--stages robustness` (R3) | `results/raw_results_tuned.csv` |
| Diagnostic (MTRS vs realised degradation) | RQ2 | computed inside every run; tested in `--stages analysis` | `results/statistics.json` (`diagnostic_spearman`) |
| Statistics | all | `--stages analysis` | `results/{metrics,statistics}.json`, `results/summary_by_testbed_method.csv` |
| Figures and tables | all | `--stages report` | `figures/`, `tables/` |
| Leakage / integrity checks | audit | `python experiments/leakage_checks.py` | `supplementary/leakage_checks.json` |
| Mechanism coverage of GB-MRM (post hoc, A9) | diagnosis | `python experiments/mrm_mechanism_coverage.py` | `supplementary/mrm_mechanism_coverage_N1.csv` |
| Masked-validation early stopping (post hoc, A10) | review round 10 | `--stages ablation` (variants `MRM-mval`, `MCAR-mval`; N2 and C only) | `results/raw_results_{N2,C}_ablation.csv` |

`results/superseded_before_A5/` holds the LR-imp and MLP-imp rows computed before the pre-processing repair of amendment A5. They are kept for transparency and are never read by the analysis code.
