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
| Stage 2 follow-up: ARS and ABM (A11; H4–H6) on N1, N2, N3, C | RQ6, RQ7 | `--stages followup` | `results/raw_results_{N1,N2,N3,C}_followup.csv` |
| Dose–response sweep over the strength of the informative-presence gap (A12) | RQ7 | `--stages sweep` | `results/raw_results_C_sweep.csv` |
| Non-uniform patterns and a label-free negative control (A13) | RQ7 | `--stages shape` | `results/raw_results_C_shape.csv`, `supplementary/shape_realised_gap.csv` (`python experiments/shape_realised_gap.py`) |
| Stage-2 statistics (determinism check, H4–H6, sweep, shape, post hoc cluster-level H4) | RQ6–RQ8 | `--stages analysis` (calls `src/statistics/followup.py`) | `results/statistics_followup.json`, `results/hypotheses_followup.json` |
| Association-shift audit (descriptive; uses target labels) | RQ8 | `python experiments/association_shift_audit.py` | `supplementary/association_shift_audit.{csv,json}` |

`results/superseded_before_A5/` holds the LR-imp and MLP-imp rows computed before the pre-processing repair of amendment A5. They are kept for transparency and are never read by the analysis code.
