# Presence–outcome association under missingness shift: a source-only stress test (ARS) and association-breaking masking (ABM) for tree-ensemble risk models, with the stage-1 mechanism-randomised masking (MRM) and mask-transplant stress test (MTRS)

Code, configuration, tests and result-generation pipeline for the manuscript in `../manuscript/`.
Everything reported in the manuscript (every number, table and figure) is written by this code into `../results`, `../tables` and `../figures`;
nothing is typed in by hand.

## What is in here

| Path | Content |
|---|---|
| `run_all.py` | One-command driver. `--mode quick` verifies the whole pipeline in minutes on a tiny subsample (writes to `results_quick/`); `--mode full` is the complete pre-registered experiment. Stages: `data main ablation robustness followup sweep shape arsnull heldout arsval msdev msheldout analysis report` (`followup`, `sweep`, `shape` are stage 2: amendments A11, A12, A13; `arsnull`, `heldout`, `arsval` are stage 3: A14 permutation null, A15 held-out replication on nine never-fitted OpenML tasks, A16 source-only ARS variants). |
| `config/default.yaml` | Seeds, data rules, model hyper-parameters, method lists, injected scenarios, bootstrap settings, `modes.quick` overrides. |
| `src/data/` | Loaders: PhysioNet/CinC 2019 sepsis (two hospital systems), UCI Heart Disease (4 sites), Beijing air quality (12 stations), OpenML tasks for the controlled series. |
| `src/preprocessing/` | `masking.py` (MCAR / MAR / MNAR-self / block, MRM, scenario injection incl. the A13 patterns, rate-matched transplant, the stage-2 `class_rates`, `class_rate_equalise_drop` (ARS) and `abm_drop` (ABM), and the stage-4 `inject_gaps`, `habit_screen`, `site_drop_probs`, `site_augment_drop` (CPM)); `features.py` (sequential and tabular feature builders). |
| `src/models/methods.py` | The ten compared methods, the ablation variants and the stage-2 variants `GB-ABM`, `GB-ABM-pure` (LightGBM, XGBoost, CatBoost, logistic regression, MLP). |
| `src/training/` | Runners per testbed, robustness / tuned-baseline experiments, append-only result store (resumable). |
| `src/evaluation/metrics.py` | AUROC / AUPRC / Brier / equal-mass ECE, stay-level cluster bootstrap. |
| `src/statistics/analysis.py` | The stage-1 pre-registered statistics (Wilcoxon + Holm, rank-biserial, bootstrap CIs, Friedman-Nemenyi, Spearman). |
| `src/training/arsnull.py` | Stage 3: permutation null of ARS (`ars_null_stats`, A14) and the reversed-direction and validation-table variants ARS_rev / ARS^val (`ars_variant_stats`, A16); source labels only, separate random streams. |
| `src/statistics/followup.py` | The stage-2 statistics (A11–A13): determinism check against the stage-1 rows, H4 (ARS exposure), H5 (ABM versus MCAR on SC3/SC4), H6 (cost), cluster sensitivity, dose–response sweep, shape scenarios, post hoc cluster-level H4. |
| `src/statistics/stage3.py` | The stage-3 statistics (A14–A16): determinism check of the re-fits, detection AUROC with a dataset-cluster bootstrap, H7 (held-out replication of the ABM gain), H8 (permutation-calibrated ARS), H9 (non-inferiority off association shift), H10 (ARS^val), the floor diagnosis, threshold sensitivity, natural-shift decomposition, the exploratory diagnose-then-treat policy and the post hoc H4 recomputation; writes `results/statistics_stage3.json`, `results/hypotheses_stage3.json`. |
| `src/training/multisite.py` | Stage 4 (A17–A19): the multi-site methods `MS-native`, `MS-MCAR`, `MS-ABM`, `MS-ABM-site`, `MS-CPM`, `MS-oracle`, `MS-CPM-pure`, `MS-ABM-site-pure`; the injected scenarios MH0–MH6 (`scenario_gaps`); runners for the controlled series (`run_injected`, development and held-out tasks) and for the natural multi-site testbeds N2 (leave-one-site-out) and N3 (four random source stations per target) (`run_natural`). Uses source rows, labels and site identifiers only. |
| `src/statistics/stage4.py` | The stage-4 statistics (A17–A19): H11, H11b, H12, H13, H14, H15 and the twelve recorded expectations (`results/statistics_stage4.json`, `results/hypotheses_stage4.json`). |
| `src/visualization/` | Figures and tables (`figures.py`, `tables.py`). |
| `experiments/leakage_checks.py` | Executable leakage / sanity checks (writes `../supplementary/leakage_checks.json`): split disjointness, chronology, label-agnostic masking, duplicate rows, ten-draw permuted-label control. |
| `experiments/association_shift_audit.py` | Descriptive audit of class-conditional observation gaps and their change between natural source and target (uses target labels; `../supplementary/association_shift_audit.{csv,json}`). |
| `experiments/shape_realised_gap.py` | Realised class-wise observation gap of the injected SC3, sweep and A13 scenarios (`../supplementary/shape_realised_gap.csv`). |
| `experiments/mrm_mechanism_coverage.py` | Replays the random stream to show which mechanisms each GB-MRM model actually saw on N1 (`../supplementary/mrm_mechanism_coverage_N1.csv`). |
| `scripts/make_manuscript.py`, `scripts/make_cover_letter.py` | Build `../manuscript/Final_Manuscript.docx` (+ `.md`), `../manuscript/Supplementary_Material.docx` (+ `.md`; floats numbered S1, S2, ...) and `cover_letter.docx` from `../manuscript/text/`, `../manuscript/text_supplement/` and the result files; every number is inserted from `results/` by placeholder. |
| `scripts/audit_citations.py`, `scripts/claim_audit.py` | Citation audit (`../REVIEW/citation_audit.md`) and machine check of the manuscript's factual claims against the result files (`../REVIEW/claim_evidence_audit.md`; non-zero exit code if any fails). |
| `tests/` | 38 unit tests (masking calibration, CPM habit screen and consensus core, site-wise equalisation, no look-ahead, label-agnostic MRM/MCAR augmentation, class-rate equalisation and ABM, the permutation null, determinism and non-mutation of the stress-test code, disjointness of the held-out selector, metrics, pipeline smoke test). |
| `scripts/download_data.py` | Downloads all public data into `../../data_raw/` (git-ignored). |

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # or: conda env create -f environment.yml
pytest -q tests                          # unit tests (seconds)
python run_all.py --mode quick           # pipeline check on a small subsample (about three to four minutes on four CPU cores, measured: 3 min 37 s after stage 3 was added; 2 min 13 s before stages 2–3), writes ../results_quick/
python run_all.py --mode full            # full experiment (hours on 4 CPU cores; resumable)
python experiments/leakage_checks.py     # leakage checks
python scripts/claim_audit.py            # check the manuscript's claims against the result files
python scripts/make_manuscript.py        # rebuild the manuscript from text + results
```

Stages can be run separately: `python run_all.py --mode full --stages data main ablation robustness followup sweep shape arsnull heldout arsval msdev msheldout analysis report`.
Finished (setting, seed, method) rows are skipped on re-runs.
Hardware: the reported results were produced on 4 CPU cores, 15 GB RAM, no GPU (device auto-detection supports CUDA and Apple MPS for the MLP).
Seeds are fixed in `config/default.yaml` (11, 23, 37, 41, 59). LightGBM/XGBoost/CatBoost are run with fixed seeds and a fixed thread count; bit-exact reproducibility
across different CPU architectures or library versions is not guaranteed, results should agree to within the seed-to-seed spread reported in the manuscript.

## Data

All datasets are public; none is redistributed here. `scripts/download_data.py` fetches them (PhysioNet open S3 mirror of the Challenge 2019 training sets, the PhysioNet Challenge 2012 sets A–C and outcome files (Open Data Commons Attribution License v1.0),
UCI repository, OpenML). Licences/terms are those of the original providers (see manuscript, Data availability).

## Notes on integrity

* `../PREREGISTRATION.md` froze the design before any result existed and lists every later amendment (A1–A22) with its reason and with whether results had been seen. A11 (ARS, ABM, H4–H6), A12 (dose–response sweep) and A13 (non-uniform patterns and a negative control) define stage 2, which was designed *after* all stage-1 verdicts were known and is therefore exploratory relative to stage 1; each was committed before the run it describes (A12 after the first N1 log lines of the A11 run had been seen). A14 (permutation null) and A15 (held-out replication) define stage 3 and were committed before any stage-3 run; A16 (floor diagnosis, ARS_rev, ARS^val, H10) is post hoc with respect to the development results of A14 and was committed before the held-out rows were opened and before any A16 quantity was computed. The A14 hypothesis H8 failed (false-positive rate of the permutation test) and this is reported. A5 (baseline pre-processing defect) was made after a few early log lines were seen; A8 (data-volume control) after descriptive means had been looked at; A9 (mechanism-coverage diagnosis, `MRM-strat`) and A10 (early stopping on a masked validation set, `MRM-mval`, `MCAR-mval`) after the main results were known and are exploratory. Post hoc analyses in the analysis code (cluster-level sensitivity, duplicate-row sensitivity, N1 rate decomposition, pooled correlation without SC3/SC4) are marked as such in the code and the manuscript.
* The stored column `latency_ms_per_1k` holds **seconds** per 1,000 rows (a historical name; found during figure inspection); tables and figures convert it to milliseconds.
* Methods that use target-site information are labelled in the manuscript (GB-IW: unlabeled target presence; MTRS: target observation rates). No method uses target labels. ARS and ABM use *source* labels only and no target information at all; the association-shift audit uses target labels but is descriptive and is not a method.
* Stage 2 re-fits GB-native, GB-presence, GB-MCAR and GB-MRM and reproduces the stage-1 rows exactly (determinism check in `results/statistics_followup.json`).
* Stage 3 re-fits GB-native with the permutation null and the A16 variants and reproduces the stored stage-2 AUROC, MTRS and ARS with maximum absolute deviation 0.0 (determinism check in `results/statistics_stage3.json`). The nine held-out tasks are the OpenML tasks 44123, 44125, 44128, 44129, 44130, 45020, 45021, 45026 and 45028 (the eligible tasks after the first twelve) and are selected by `select_openml_tasks(..., held_out=True)`.
* Per-row predictions of the stage-2 N1 run (`results/preds_followup/`, about 140 MB) are git-ignored like the stage-1 predictions and are regenerated by `--stages followup`.
* Stage 4 (A17–A19) adds consensus-presence masking (CPM) and the multi-site testbeds. The method and the analysis code were frozen by a commit before the held-out run (`--stages msheldout`) started; the development run (`--stages msdev`) is descriptive. CPM, MS-ABM and MS-ABM-site read source rows, source labels and the source site identifier only; MS-oracle reads the injected target mechanism and exists only as a reference in the injected scenarios. The multi-site rows are in `results/raw_results_MS_*.csv` (append-only, resumable).
* Stage 5 (A21, A22) adds the natural ICU testbed N4 (PhysioNet/CinC 2012, `src/data/icu2012.py`; the four care-unit types are the sites). `--stages msdev` now also runs N4 (about one minute); its hypotheses H16a–c were frozen by a commit before the run, with the stage-4 method code unchanged. `experiments/icu_presence_gaps.py` is a descriptive table of the data and `experiments/icu_sensitivity.py` a post hoc check of the LightGBM setting (A22).
