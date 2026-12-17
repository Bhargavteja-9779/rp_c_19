# Leakage and validity audit (Phase 8)

Scope: every data path in the study, written from the code (`code/src/data`, `code/src/preprocessing`, `code/src/training`) and checked by the
executable script `code/experiments/leakage_checks.py` (results in `supplementary/leakage_checks.json`) and by the unit tests in `code/tests/`.

## 1. What information each stage may use

| Stage | Source labels | Source features | Target features (no labels) | Target labels |
|---|---|---|---|---|
| Model fitting (all methods) | train split only | train split only | **only GB-IW** (presence indicators, to build importance weights) | never |
| Early stopping / epoch selection | validation split of the *source* site | validation split | never | never |
| MRM augmentation | not used (the masking functions have no label argument; unit test + signature check) | train split only | never | never |
| MTRS diagnostic | validation split of source | validation split | **observation rates only** (one number per variable) | never |
| Tuned-baseline check (R3) | source-validation AUROC selects 1 of 12 configurations | – | never | never |
| Evaluation | – | – | target test features | target labels, used only to compute metrics |

The target site is therefore touched by exactly two methods (GB-IW, which is defined to use unlabeled target data, and the MTRS diagnostic, which is
defined to use target observation rates). Both are declared in the manuscript. No hyper-parameter was selected on any target-site outcome.

## 2. Splits

* **N1 sepsis.** Splits are by ICU stay (70/10/20 train/validation/in-site test), drawn per seed; stays never straddle a split (checked for all five seeds and both hospitals: `n1_split_disjoint_all_seeds`). Hospital A and B stay ids do not overlap (group-id offset 10,000,000 for B; checked). The cross-site test set is *all* of the other hospital, so no part of the target site is used for training, validation or tuning.
* **N2 heart disease.** Row-level stratified 70/10/20 split of the source site; the cross-site test set is the whole other site.
* **N3 air quality.** Forward-in-time split (train through 2015-12-31, validation 2016-01-01 … 2016-02-29, test 2016-03-01 … 2017-02-28; `config/default.yaml`); the in-site test and the target-station test sets use the same calendar window. Chronological ordering is asserted by the leakage script.
* **C series.** Stratified 60/20/20 split of the *clean* table first; the injection of missingness (training mechanism on train/validation/in-site test, deployment mechanism on the shifted test) is applied *after* the split with a per-(dataset, seed, scenario) seed, so no masked cell can leak across splits.

## 3. Feature construction

* Sequential features (LOCF, hours-since-measured, cumulative counts, trailing 6-h rolling mean/std) use only rows with ICULOS ≤ t. This is unit-tested against a pandas reference and against a perturbation test (altering future rows leaves features at t unchanged).
* The label-defining cohort rule of N1 (rows after clinical onset removed; septic stays are retained up to first positive hour + 6 h) uses labels. It is a *retrospective cohort definition applied identically to both hospitals and to every method*; it follows the usual convention of the challenge but makes the test cohort different from a live deployment stream. This is a stated limitation: absolute AUROCs are not deployment estimates; the paired differences between methods are unaffected.
* Negative-row sub-sampling in N1 is applied to training and validation rows only (with inverse-probability weights); every test set is complete.
* Standardisation and imputation statistics of LR-imp / MLP-imp / GB-impute are fitted on the training split only.

## 4. Specific leakage risks examined

| Risk | Finding |
|---|---|
| Same patient in train and test (N1) | Excluded by stay-grouped splits (script check). |
| Same patient in two UCI heart sites | Not verifiable from the public files (no identifiers); the four sites are distinct institutions and countries. |
| Duplicate rows between train and test (C series) | Quantified per dataset in `leakage_checks.json` (`c_test_rows_with_exact_duplicate_in_train`); identical for every method, hence no differential effect on paired comparisons. |
| Target-label leakage through MRM | Not possible by construction: the masking routines take no label (tested by signature). |
| Information in *missingness itself* | This is the subject of the study (informative presence): SC3/SC4 inject label-informative presence deliberately and report it as such; in N1 presence features are legitimate causal inputs (computed up to time t). |
| Test-set early stopping | Not done; early stopping uses the source validation split. |
| Hyper-parameter tuning on target | Not done. The only tuning (R3) selects on source validation. |
| Permutation control | Models trained on permuted train/validation labels are evaluated on true test labels; AUROC must be ≈ 0.5 (`n1_permuted_label_in_site_auroc`). This detects test-label leakage into fitting; it does not prove the absence of every possible leakage path. |
| Pre-registration drift | All deviations are listed as amendments A1–A6 in `PREREGISTRATION.md`, with the reason and whether any outcome had been seen. A5 (baseline pre-processing bug) was made after seeing a few early log lines and is flagged accordingly. |

## 5. Known residual risks (not eliminated)

1. Two hospital systems are only two draws of "natural shift"; N1 supports no claim about the population of hospitals (the units of inference are 2 directions with a stay-level bootstrap, and replication on N2 and C).
2. The PhysioNet cohort definition above is label-informed (see §3).
3. The C-series scenarios are simulated; they probe mechanisms, not real deployment shift.
4. TabPFN-type foundation models were not evaluated (gated weights, not CPU-feasible).
