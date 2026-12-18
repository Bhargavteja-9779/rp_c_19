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
| Duplicate rows between train and test (C series) | Quantified per dataset in `leakage_checks.json` (`c_test_rows_with_exact_duplicate_in_train`): kc1 45.5%, pc1 17.1%, spambase 10.3%, pc3 9.3%, pc4 8.9%, qsar-biodeg 0.9%, pol 0.2%, all others 0. Identical for every method, but it favours methods that fit training rows closely, so a post hoc sensitivity analysis splits C by this fraction (§6). |
| Target-label leakage through MRM | Not possible by construction: the masking routines take no label (tested by signature). |
| Information in *missingness itself* | This is the subject of the study (informative presence): SC3/SC4 inject label-informative presence deliberately and report it as such; in N1 presence features are legitimate causal inputs (computed up to time t). |
| Test-set early stopping | Not done; early stopping uses the source validation split. |
| Hyper-parameter tuning on target | Not done. The only tuning (R3) selects on source validation. |
| Permutation control | Models trained on permuted train/validation labels (permuted over rows) are evaluated on the true in-site test labels; the mean AUROC over ten permutations must be within 0.03 of 0.5 (`n1_permuted_label_in_site_auroc_by_permutation`, `n1_permuted_label_summary`). This detects test-label leakage into fitting; it does not prove the absence of every possible leakage path. See §6 for the first, failed single-draw version. |
| Pre-registration drift | All deviations are listed as amendments A1–A10 in `PREREGISTRATION.md`, with the reason and whether any outcome had been seen. A5 (baseline pre-processing bug) was made after seeing a few early log lines; A8 after descriptive means had been looked at; A9 and A10 after the main results were known (exploratory). All are flagged accordingly. |

## 5. Known residual risks (not eliminated)

1. Two hospital systems are only two draws of "natural shift"; N1 supports no claim about the population of hospitals (the units of inference are 2 directions with a stay-level bootstrap, and replication on N2 and C).
2. The PhysioNet cohort definition above is label-informed (see §3).
3. The C-series scenarios are simulated; they probe mechanisms, not real deployment shift.
4. TabPFN-type foundation models were not evaluated (gated weights, not CPU-feasible).

## 6. Results of the executable checks (`code/experiments/leakage_checks.py`, `leakage_checks.json`)

| Check | Result |
|---|---|
| N1 train/validation/test splits disjoint over stays, five seeds, both hospitals | pass |
| Hospitals A and B share no stay id | pass |
| N2 row splits disjoint | pass |
| N3 train < validation < test in time | pass |
| `mrm_drop` has no label argument | pass (`(X, groups, rng, mixture, rho_max, return_kind, kind)`) |
| Permuted-label control, N1, in-site test, ten permutations | GB-native mean 0.486 (SD 0.035, t-test against 0.5: p = 0.235); GB-MRM mean 0.487 (SD 0.041, p = 0.343); criterion "mean within 0.03 of 0.5": **pass** |
| Exact duplicates between C test rows and training rows | see §4; five of twelve datasets exceed 5% |

**Record of a failed first version.** The first version of the permutation control used a single permutation per method and required the AUROC to lie within 0.03 of 0.5. It returned 0.424 (GB-native) and 0.439 (GB-MRM) and therefore failed the criterion. Because the positive test rows are clustered in a small number of septic stays, the AUROC of an uninformative score has a large variance, so the single-draw criterion was invalid rather than the models leaky: over ten permutations the individual AUROCs range from 0.42 to 0.54 and their means are 0.486 and 0.487. The criterion was changed to the ten-draw mean after this observation, i.e. after the first result was seen; the ten-draw results are what is reported above, and the single draw is kept as permutation 1 in the JSON.

**Sensitivity to duplicates (post hoc; `statistics.json`, key `c_duplicate_sensitivity`).** Splitting C into the five datasets with ≥ 5% duplicated test rows and the other seven changes the margin between GB-MRM and GB-MCAR (−0.0083 in the duplicate-heavy datasets, 35 units, p = 0.019; −0.0008 in the others, 49 units, p = 0.29) but not the sign or approximate size of the gain of GB-MRM over GB-native (+0.0524 and +0.0456). Neither subset is used for any pre-registered verdict; all twelve datasets stay in H1.

## 7. Stage 2 (amendments A11–A13): what the new components may use

| Component | Uses | Does not use |
|---|---|---|
| ARS (diagnostic) | source *training* table (per-class observation rates), source *validation* rows and labels, the frozen model | any target row, target label, target observation rate |
| ABM / GB-ABM-pure (training) | source training rows and their labels (to equalise per-class rates in each masked copy), the source validation split (unmasked) for early stopping | any target data |
| MTRS (stage 1; combined exposure E = max(MTRS, ARS)) | unlabelled target observation rates (as in stage 1) | target labels |
| Association-shift audit (descriptive) | target labels (to describe the natural association shift) | not a method; never used for training, model selection or a diagnostic |
| Injected scenarios (SC3, SC4, sweep, SP3, CV3, NC3) | labels inside the simulated world (to define the class-conditional or covariate-driven pattern) | no method sees them |

Checks: `abm_drop` and `class_rates` have no target argument (asserted by `code/scripts/claim_audit.py`); five unit tests cover equalisation of per-class rates, removal-only behaviour, use of source rates for another table, ABM copies and the stacked blocks, and three cover the A13 injectors; the stage-2 re-fit reproduces the stage-1 rows of GB-native, GB-presence, GB-MCAR and GB-MRM with maximum absolute deviation 0.0 (determinism check in `results/statistics_followup.json`).

**Residual risks specific to stage 2.** (i) ARS and ABM depend on class-wise observation rates estimated from the source; for a rare class or a rarely observed variable they are noisy (the realised class gap at chance level is about 0.02 in the negative control). (ii) ARS is computed on the validation set that was also used for early stopping; because it is a difference of two AUROCs on the same rows, a common optimistic bias cancels, but it remains a property of the frozen model, not an estimate of deployment performance. (iii) No permuted-label rerun of ABM was added; the label-free negative control NC3 serves as the analogous check (no gain when presence carries no label information). (iv) Stage 2 was designed after all stage-1 results were known, so it is exploratory relative to stage 1 even though it was pre-registered before it was run.

## 8. Stage 3 (amendments A14–A16): what the new components may use

| Component | Uses | Does not use |
|---|---|---|
| Permutation null of ARS (A14) | source *training* labels (permuted, to recompute the class-wise drop probabilities), source validation rows and labels, the frozen model | any target row, target label or target observation rate; the null does not refit the model |
| ARS_rev (A16, diagnostic only) | the training drop probabilities applied to the *other* class of the source validation table | any target data |
| ARS^val (A16) | the source validation table's *own* class-wise observation rates to equalise that table, the frozen model | any target data; no training-table rate |
| Held-out replication (A15) | nine OpenML tasks (ids 44123, 44125, 44128, 44129, 44130, 45020, 45021, 45026, 45028) that were never fitted before the stage-3 run; the same scenarios, methods and fixed hyper-parameters as the development tasks | no tuning on these tasks; only their shape and class balance were printed before fitting |

Checks: the held-out selector returns tasks disjoint from the twelve development tasks (unit test); the re-fitted GB-native rows reproduce the stored stage-2 AUROC, MTRS and ARS with maximum absolute deviation 0.0 on all four testbeds (the separate random streams `seed + 303` for the null and `seed + 404` for the variants leave every earlier quantity untouched); ARS^val and ARS_rev read no column of the target table. The development-only analysis of A16 loads the four explicit development files; a first version of the loader used a glob that also matched the held-out file and mixed held-out rows into the development frame, which was found when the development means did not equal the A14 values, fixed, and the analysis re-run.

**Residual risks specific to stage 3.** (i) The held-out tasks come from the same benchmark family as the development tasks and were evaluated with scenarios, a stress test and a recipe designed on the latter; they test generalisation across datasets, not across scenario designs. (ii) ARS^val uses the validation table, which was also used for early stopping (a single scalar, the number of trees), so it is not strictly independent of the fitted model. (iii) The explanation of the floor was not tested by refitting the model on permuted labels. (iv) The detection tests use injected gaps of 0.1 and above; weaker patterns were not examined and the covariate-driven pattern CV3 is missed by the fixed rule. (v) A14 expectation (i) and A16 expectation (ii) were missed and are reported as such; the A14 hypothesis H8 failed.

## 9. Stage 4 (amendments A17–A19): what the new components may use

| Component | Uses | Does not use |
|---|---|---|
| Habit screen (CPM) | the labelled source *training* rows, their labels and the source site identifier; per-site, per-class observation counts | any target row, label or observation rate; any validation or test row |
| Consensus core and selective masking | the screen's output (flagged set, core gaps) and the same training rows; random streams separate from the earlier stages | target data; the validation table is not masked |
| MS-ABM, MS-ABM-site, MS-MCAR | source training rows, labels and (for the site variant) the site identifier | target data |
| MS-oracle (injected scenarios only) | the *injected* source and target gaps, to equalise exactly the variables that differ | not a method: a reference that needs the target mechanism; never used for a verdict about CPM except as a reference column |
| Early stopping | the pooled, unmasked source validation rows | masked rows, target rows |
| Natural testbeds | N2: leave-one-site-out, the held-out site is the target; N3: four random source stations per target (seeded), forward-in-time split as in stage 1 | target rows or labels in any training step |

Checks: the habit-screen null was calibrated by simulation (share of p < 0.05 at 0.049 over 300 repetitions with no between-site difference); unit tests cover the screen, the consensus core, the per-site drop probabilities and the equalisation; the held-out tasks are the stage-3 held-out set, so their data were fitted in stage 3 with other methods, but no stage-4 method was designed or tuned on them (the code was frozen by a commit before the run).

**Residual risks specific to stage 4.** (i) The injected scenarios are constructed so that the habit is, by design, what the method looks for; they test whether the mechanism works as intended and where it must not act, not whether real sites have such habits. (ii) Source sites in the controlled series are random splits of one table, so they differ in nothing but the injected gap; real sites differ in case mix as well, which makes the screen harder, not easier (the natural N2 and N3 tests are the only evidence on this). (iii) A habit shared by every source site is not identifiable (scenario MH4). (iv) A19 and the pure variants were added after the development results were seen; their development-data comparisons are post hoc. (v) A one-task implementation check (spambase, seed 11) preceded A18.

