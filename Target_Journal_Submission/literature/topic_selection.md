# Topic selection record (Phases 1–2, 4)

**Scan.** 16 candidate directions were screened with 1–2 OpenAlex queries each (`literature/scan.py`, raw output `scan_raw.json`) and the closest papers' abstracts were read (`literature/probe.py`). Count = OpenAlex hits since 2021 for the query (a crude density proxy, not a recall-complete search).

| # | Direction | Evidence of saturation / decision |
|---|---|---|
| C2/C14/C15/C16 | Temporal-shift tabular models, validation protocols, calibration under drift, retraining triggers | Top-venue work already exists (ICML 2025 "Understanding the limits of deep tabular methods with temporal shift", NeurIPS 2025 "Feature-aware modulation…", ICLR 2025 TabReD, *Management Science* 2026 testbed, several 2026 arXiv items) → **rejected** |
| C10/C11 | Phishing temporal drift; IDS leakage / duplicate audits | Multiple 2026 papers (e.g. *R. Soc. Open Sci.* "Beyond 99.9 % accuracy…", leakage-controlled TON_IoT protocols) → **rejected** |
| C12 | TabPFN under shift/missing/noise | 2025–26 papers on exactly this; weights gated / CPU-heavy → **rejected** |
| C3/C5 | Cross-dataset NIDS, conformal abstention | 2026 PLoS ONE evaluation framework; hybrid conformal abstention papers; data access problems → **rejected** |
| C8/C13 | Cost-aware cascades, tree-ensemble compression | Old, well-studied (budgeted prediction; QuickScorer/early-exit) → **rejected** |
| C4 | Explanation stability | 2026 arXiv cluster (SHAP multiplicity, attribution impossibility) → **rejected** |
| C6/C7/C9 | HAR cross-dataset, forecasting foundation models, label noise | very dense → **rejected** |
| **C1** | **Train-vs-deployment missingness-mechanism shift in tabular prediction** | Theory exists (Zhou, Balakrishnan, Lipton, AISTATS 2023 "Domain adaptation under missingness shift"; Stokes, Do, Blecker & Chunara 2025 "Domain Adaptation Under MNAR Missingness", arXiv 2504.00322 (an earlier draft of this note mis-attributed it to Zhou et al.; corrected after reading the arXiv record)) but both need target-domain data/indicators; practical, target-data-free mitigation for GBDT and a *label-free pre-deployment diagnostic* were not found in the searches. A 2026 low-tier paper studies calibration under missingness-mechanism shift (controlled simulation). → **selected** (novelty risk: moderate; see `novelty_map.md`) |

**Stress test (Phase 2) — why this survives, honestly.**
* *Incremental?* Risk is real: masking augmentation is a known regulariser. The claimed addition is not "masking" but (i) randomising the *mechanism family* (MCAR/MAR/MNAR/block) at the measurement-event level before feature construction, (ii) a label-free transplant diagnostic, and (iii) a multi-testbed natural/controlled evaluation with falsifiable hypotheses. If (i) does not beat plain MCAR masking, the paper reports that.
* *Simpler method?* Plain native-NaN GBDT, imputation, MCAR-masking and importance-weighting baselines are all included.
* *Data sufficient?* ~1.55 M hourly rows / 40 k ICU stays (two hospital systems), 920 patients from 4 hospitals, 12 monitoring stations × 4 years, plus ≥ 10 OpenML tasks with controlled injection.
* *Leakage?* Patient-grouped splits, no tuning on target, forward-in-time splits for stations; audit in `supplementary/leakage_audit.md`.
* *Could the improvement vanish under proper statistics?* Possible; the pre-registration (PREREGISTRATION.md) fixes the tests, seeds and the success criteria before any result is seen.
