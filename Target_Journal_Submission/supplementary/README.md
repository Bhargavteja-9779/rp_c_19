# Supplementary material

| File | Content |
|---|---|
| `leakage_audit.md` | Design-level leakage and validity audit (what information each stage may use; splits; known residual risks) |
| `leakage_checks.json` | Output of `code/experiments/leakage_checks.py` (split disjointness, label-permutation control, chronology, duplicates, label-agnostic augmentation) |
| `Table_S1_openml_tasks.csv` | The 12 OpenML datasets of the controlled series (first 12 eligible by OpenML id) |
| `openml_selection_audit.json` | Eligibility audit of all 88 candidate datasets (amendment A3) |
| `mrm_mechanism_coverage_N1.csv` | Mechanisms actually drawn for each GB-MRM / ablation model on N1 (replay of the random stream; amendment A9) |
| `association_shift_audit.csv`, `association_shift_audit.json` | Descriptive audit of class-conditional observation gaps of the natural source/target pairs (stage 2; uses target labels) |
| `screen_power.csv` | Post hoc simulation of the habit screen alone (A9 of the manuscript, review round 18): sensitivity and false-flag shares by habit gap, rows per site and positive share; no model is fitted (`code/experiments/screen_power.py`) |
| `icu_presence_gaps.csv` | Descriptive observation gaps (deaths minus survivors) per ICU unit type for the 38 variables of N4 and a heterogeneity test across the four units (stage 5; all rows; no model; `code/experiments/icu_presence_gaps.py`) |
| `icu_sensitivity.csv` | Post hoc sensitivity (A22) of the N4 result to two alternative LightGBM settings (`code/experiments/icu_sensitivity.py`) |
| `shape_realised_gap.csv` | Realised class-wise observation gap of the injected scenarios SC0, SC3, SW1–SW4 (A12) and SP3, CV3, NC3 (A13), seed 11 |
| `../PREREGISTRATION.md` | Frozen design and dated amendments A1-A16 (A5, A8, A9, A10 were made after some results were visible; A11–A13 define stage 2, designed after all stage-1 verdicts were known; A14–A16 define stage 3, designed after the stage-2 results were known, A16 post hoc with respect to the A14 development results; all are flagged) |
| `../REVIEW/` | Adversarial review rounds 1–17 (rounds 11–14 on the stage-2 material, rounds 15–17 on stage 3), citation audit, machine-checked claim–evidence audit and the final audit |
| `../results/superseded_before_A5/` | LR-imp / MLP-imp rows computed before the baseline repair (kept for transparency, never analysed) |

The narrative supplementary document that accompanies the manuscript (full stage 1 to 3 results, recorded expectations, testbed definitions, deviations, extended discussion and limitations; tables S1 to S28, figures S1 to S15) is `../manuscript/Supplementary_Material.docx` (and `.pdf`, `.md`), built by `code/scripts/make_manuscript.py` from `../manuscript/text_supplement/`.
