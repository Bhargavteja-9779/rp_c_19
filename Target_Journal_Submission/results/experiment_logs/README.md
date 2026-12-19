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
  8. `stdout_09_stage2_followup.log` — stage 2 follow-up (A11): N1, N2, N3, C with ARS (36 minutes; resumed C jobs re-ran methods, duplicates are dropped by the loader).
  9. `stdout_10_stage2_sweep_A12.log` — dose–response sweep (A12).
  10. `stdout_11_stage2_analysis.log`, `stdout_12_report_stage2.log` — stage-2 statistics (first pass) and tables/figures.
  11. `stdout_13_stage2_shape_A13.log` — shape scenarios and negative control (A13), run after A13 was committed.
  12. `stdout_14_stage2_analysis_A13.log` — stage-2 statistics re-run including the A13 analysis and the post hoc cluster-level H4.
  13. `stdout_15_quick_mode_stage2_clean_run.log` — from-scratch quick-mode run after stage 2 was added (2 min 19 s, exit 0).
  14. `stdout_16_report_final.log` — final tables and figures of stage 2.
  15. `stdout_17_stage3_arsnull_heldout.log` — stage 3: permutation null of ARS (A14) and the held-out replication (A15) (44 minutes on four CPU cores; zero tracebacks).
  16. `stdout_18_stage3_arsval.log` — stage 3: ARS_rev and ARS^val re-fits on the development and held-out tasks (A16; 13 minutes).
  17. `stdout_19_quick_mode_stage3_clean_run.log`, `quick_mode_timing_stage3.txt` — a from-scratch `run_all.py --mode quick` of all twelve stages including `arsnull`, `heldout` and `arsval` (3 min 37 s, exit 0, no traceback).
  18. `stdout_20_stage4_dev_natural.log` — stage 4 (A17, A18): development series (12 tasks, MH0–MH6) and natural multi-site testbeds N2 and N3 (11.5 minutes; zero tracebacks).
  19. `stdout_21_stage4_pure_variants_dev_natural.log` — stage 4 (A19): the two pure variants on the development tasks and N2/N3 (4.4 minutes).
  20. `stdout_22_stage4_heldout.log` — stage 4: the confirmatory held-out run (9 tasks, MH0–MH6, 8 methods, 5 seeds), started after the method and analysis code were frozen by a commit.
  21. `stdout_23_stage4_analysis.log`, `stdout_24_report_stage4.log` — statistics of stages 1–4 re-run from the stored raw rows (9 minutes, dominated by the N1 stay-level bootstrap) and tables 31–34 / figures 19–20.
  22. `stdout_25_quick_mode_stage4_clean_run.log` — a from-scratch `run_all.py --mode quick` of all fourteen stages including `msdev` and `msheldout` (3 min 37 s, exit 0, no traceback). A first attempt of this run failed in the stage-4 analysis (a column of single flagged-variable indices was read back as float); the parser was fixed and covered by `tests/test_stage4_stats.py`, and the whole quick run was repeated from an empty directory.
  23. `stdout_26_report_label_fix.log` — `run_all.py --mode full --stages report` re-run after the typesetting of "ARS^val" was fixed in figure 5 (mathtext superscript) and in the DOCX tables (40 seconds; only the figure 5 image changed; no statistic or table value changed).
  24. `stdout_27_stage5_n4.log` — stage 5 (A21): the full N4 run (PhysioNet/CinC 2012, four ICU unit types as sites, leave one out, 5 seeds, 7 methods, 140 fits; about one minute; zero tracebacks), started after the loader, the runner and the analysis function were frozen and committed (commit `4a66c5e`).
  25. `stdout_28_stage5_report.log` — `run_all.py --mode full --stages report` after stage 5 (tables 1, 31, 33, 35 and figure 19 changed; the other figure PDFs differ only in metadata and were not committed).
  26. `stdout_29_quick_mode_stage5_clean_run.log` — a from-scratch `run_all.py --mode quick` of all fourteen stages, now including N4 (3 min 36 s, exit 0, no traceback).
* `environment_full.json` — Python, platform and library versions of the full run.
* Rows computed before the baseline repair (amendment A5) are kept, never analysed, in `../superseded_before_A5/`.
* Log lines in the first segment that show near-chance LR/MLP baselines are the ones that led to amendment A5 and are discussed in `PREREGISTRATION.md`.
