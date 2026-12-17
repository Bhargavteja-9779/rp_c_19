# Experiment logs

* `run_full.log` — log written by `run_all.py --mode full` itself (all stages, appended over every invocation, including resumed runs).
* `stdout_*.log` — console output of the individual invocations, in the order they were run (the full run was resumed several times: a container restart interrupted the main stage, and later stages were added after review rounds):
  1. `stdout_01_main_first_segment.log`, `stdout_02_main_resumed.log` — main stage (N1, N2, N3, C).
  2. `stdout_03_ablation_robustness_tuned.log` — ablation, robustness and tuned-baseline stages.
  3. `stdout_04_ablation_MRM-strat_A9.log` — resumable rerun of the ablation stage that added the post hoc `MRM-strat` variant (amendment A9).
  4. `stdout_05_ablation_masked_validation_A10.log` — resumable rerun that added the post hoc `MRM-mval` / `MCAR-mval` variants (amendment A10; N2 and C only).
  5. `stdout_06_final_analysis_and_report.log` — final statistics, tables and figures.
  6. `stdout_07_leakage_checks.log` — leakage checks including the ten-draw permuted-label control.
  7. `stdout_08_quick_mode_clean_run.log`, `quick_mode_timing.txt`, `environment_quick.json` — a from-scratch `run_all.py --mode quick` (2 min 13 s wall-clock on four CPU cores, exit status 0, no traceback).
* `environment_full.json` — Python, platform and library versions of the full run.
* Rows computed before the baseline repair (amendment A5) are kept, never analysed, in `../superseded_before_A5/`.
* Log lines in the first segment that show near-chance LR/MLP baselines are the ones that led to amendment A5 and are discussed in `PREREGISTRATION.md`.
