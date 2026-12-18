# Novelty map and prior-art defence (Phase 4)

## Claims, and what is *not* claimed

| # | Claim | Closest prior art (verified) | Verdict after the scan |
|---|---|---|---|
| N-a | Train-time random masking improves robustness to feature missingness at test time | Globerson & Roweis 2006; dropout (Srivastava 2014); Jang et al. 2026 (neural MAIT recipe, MCAR/MAR/MNAR test overlays) | **Not novel. Not claimed.** |
| N-b | Missingness shift between sites degrades models; theory and target-data-based adaptation exist | Zhou et al. 2023; Stokes et al. 2025; Rockenschaub et al. 2024 | **Not novel. Not claimed.** |
| N-c | Randomising the *mechanism family* (MCAR / MAR / MNAR-self / block) of the masking, at the level of raw measurement events before feature construction, for a tree ensemble, beats MCAR-only masking and imputation/indicator baselines under natural and injected shift | No hit in 8 targeted queries + 16-direction scan; Jang 2026 uses MCAR/MAR/MNAR only as *test* overlays for a neural model | **Candidate novelty (moderate risk).** It is *testable*: ablations MRM-noMAR/noMNAR/noBlock and GB-MCAR isolate the mechanism-randomisation component |
| N-d | A label-free, target-data-free diagnostic (MTRS): rate-matched mask transplant of the target's observation rates into labelled source validation data predicts realised cross-site degradation | No hit; Zhou 2023 needs unlabeled target *data*; MTRS needs only target observation *rates* | **Candidate novelty (moderate-high risk of "obvious").** Pre-registered H2 may fail; it will be reported either way |
| N-e | Evidence on natural two-hospital measurement shift (PhysioNet/CinC 2019 A↔B), 4-site UCI heart disease, plus 12-task controlled injection with pre-registration | Pike 2026 (ICU transportability under changing measurement; analysis only), Tranchellini 2026 (general shift strategies, uses target data) | **Incremental empirical contribution.** Not a methodological novelty |

## Why the study can still be worth publishing
* If H1 holds, the contribution is a *cheap, target-data-free* recipe with a quantified cost-benefit and an honest map of where it does not help (informative presence, N3 control).
* If H1 fails or only holds in part, the result is a pre-registered negative/mixed finding on a question for which the closest theory (Rockenschaub 2024) says robustness is not guaranteed in practice: that is also publishable *provided it is reported as such*.

## Searches performed (all dated 2026-12-17)
`literature/scan.py` (16 directions), `literature/probe.py` (abstract probes), 8 targeted OpenAlex queries listed in `novelty_search_results.json`. **Not performed:** patent databases (no validated access from this environment), Google Scholar, Scopus/Web of Science. This limits the strength of any novelty statement; the manuscript uses "to the best of our knowledge, in the literature we could access" wording.

## Residual novelty risks (carried to the rejection-risk report)
1. A reviewer may regard MRM as "dropout for GBDT": the ablation vs MCAR-only masking is the only defence, and the effect may be small.
2. MTRS may be seen as an ad-hoc stress test; its validity rests on H2 and on the scenario-wise breakdown.
3. Two hospital systems (N1) and four sites (N2) are small samples of "natural shift".

## Stage 4 addendum (2026-12-18): prior art for site-consensus selective presence masking

Targeted searches (OpenAlex, 10 queries; arXiv API and web search, 2 queries) for work that decides, per variable, which missingness signals to trust from their *stability across training sites*. Closest items found, with what they do and do not do:

* **Selective MIM** (Van Ness et al., KDD 2023): adds missing-indicator features only for variables whose missingness is informative *within the training data*; selection by in-sample informativeness, not by cross-site stability; no shift setting.
* **MIRRAMS** (Lee et al., 2025): deep tabular models trained with extra masking and mutual-information conditions to be robust to unseen missingness shifts; masking is not conditioned on site or on the label; no per-variable stability screen; neural.
* **Rockenschaub et al. (2024)**: characterises which missingness shifts leave the Bayes predictor unchanged; an analysis, no screening method.
* **Lasko, Strobl and Stead (2023)**: perspective on site-specific clinical practices as a source of failure to transport, proposing in outline to isolate the imprint of practices; no tree-ensemble method and no evaluation of a presence screen.
* **Jeanselme et al. (2025)**: models the observation process jointly with a recurrent network under "clinical presence shift"; neural, uses presence, no cross-site stability test.
* **Time Robust Forest / invariance learning** (domain generalisation): select splits or features that are stable across environments; not applied to presence patterns or to class-conditional observation rates.

We did **not** find a method that (i) tests each variable's class-conditional observation gap for heterogeneity across training sites, (ii) keeps the gap every site agrees on, and (iii) removes only the site-specific excess by masking in training. This is a statement about the searches performed (title/abstract level, one bibliographic database plus web search, no patent search), not a proof of absence.
