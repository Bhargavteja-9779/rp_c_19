# Mechanism-randomised masking (MRM) and a mask-transplant stress test (MTRS) for missingness-pattern shift in clinical and tabular risk models

Code, configuration, tests and result-generation pipeline for the manuscript in `../manuscript/`.
Everything reported in the manuscript (every number, table and figure) is written by this code into `../results`, `../tables` and `../figures`;
nothing is typed in by hand.

## What is in here

| Path | Content |
|---|---|
| `run_all.py` | One-command driver. `--mode quick` verifies the whole pipeline in minutes on a tiny subsample (writes to `results_quick/`); `--mode full` is the complete pre-registered experiment. |
| `config/default.yaml` | Seeds, data rules, model hyper-parameters, method lists, injected scenarios, bootstrap settings, `modes.quick` overrides. |
| `src/data/` | Loaders: PhysioNet/CinC 2019 sepsis (two hospital systems), UCI Heart Disease (4 sites), Beijing air quality (12 stations), OpenML tasks for the controlled series. |
| `src/preprocessing/` | `masking.py` (MCAR / MAR / MNAR-self / block, MRM, scenario injection, rate-matched transplant); `features.py` (sequential and tabular feature builders). |
| `src/models/methods.py` | The ten compared methods and the ablation variants (LightGBM, XGBoost, CatBoost, logistic regression, MLP). |
| `src/training/` | Runners per testbed, robustness / tuned-baseline experiments, append-only result store (resumable). |
| `src/evaluation/metrics.py` | AUROC / AUPRC / Brier / equal-mass ECE, stay-level cluster bootstrap. |
| `src/statistics/analysis.py` | The pre-registered statistics (Wilcoxon + Holm, rank-biserial, bootstrap CIs, Friedman-Nemenyi, Spearman). |
| `src/visualization/` | Figures and tables (`figures.py`, `tables.py`). |
| `experiments/leakage_checks.py` | Executable leakage / sanity checks (writes `../supplementary/leakage_checks.json`): split disjointness, chronology, label-agnostic masking, duplicate rows, ten-draw permuted-label control. |
| `experiments/mrm_mechanism_coverage.py` | Replays the random stream to show which mechanisms each GB-MRM model actually saw on N1 (`../supplementary/mrm_mechanism_coverage_N1.csv`). |
| `scripts/make_manuscript.py`, `scripts/make_cover_letter.py` | Build `../manuscript/Final_Manuscript.docx` (+ `.md`) and `cover_letter.docx` from `../manuscript/text/` and the result files; every number is inserted from `results/` by placeholder. |
| `scripts/audit_citations.py`, `scripts/claim_audit.py` | Citation audit (`../REVIEW/citation_audit.md`) and machine check of the manuscript's factual claims against the result files (`../REVIEW/claim_evidence_audit.md`; non-zero exit code if any fails). |
| `tests/` | 20 unit tests (masking calibration, no look-ahead, label-agnostic augmentation, metrics, pipeline smoke test). |
| `scripts/download_data.py` | Downloads all public data into `../../data_raw/` (git-ignored). |

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # or: conda env create -f environment.yml
pytest -q tests                          # unit tests (seconds)
python run_all.py --mode quick           # pipeline check on a small subsample (about two to three minutes on four CPU cores, measured: 2 min 13 s), writes ../results_quick/
python run_all.py --mode full            # full experiment (hours on 4 CPU cores; resumable)
python experiments/leakage_checks.py     # leakage checks
python scripts/claim_audit.py            # check the manuscript's claims against the result files
python scripts/make_manuscript.py        # rebuild the manuscript from text + results
```

Stages can be run separately: `python run_all.py --mode full --stages data main ablation robustness analysis report`.
Finished (setting, seed, method) rows are skipped on re-runs.
Hardware: the reported results were produced on 4 CPU cores, 15 GB RAM, no GPU (device auto-detection supports CUDA and Apple MPS for the MLP).
Seeds are fixed in `config/default.yaml` (11, 23, 37, 41, 59). LightGBM/XGBoost/CatBoost are run with fixed seeds and a fixed thread count; bit-exact reproducibility
across different CPU architectures or library versions is not guaranteed, results should agree to within the seed-to-seed spread reported in the manuscript.

## Data

All datasets are public; none is redistributed here. `scripts/download_data.py` fetches them (PhysioNet open S3 mirror of the Challenge 2019 training sets,
UCI repository, OpenML). Licences/terms are those of the original providers (see manuscript, Data availability).

## Notes on integrity

* `../PREREGISTRATION.md` froze the design before any result existed and lists every later amendment (A1-A10) with its reason and with whether results had been seen. A5 (baseline pre-processing defect) was made after a few early log lines were seen; A8 (data-volume control) after descriptive means had been looked at; A9 (mechanism-coverage diagnosis, `MRM-strat`) and A10 (early stopping on a masked validation set, `MRM-mval`, `MCAR-mval`) after the main results were known and are exploratory. Post hoc analyses in the analysis code (cluster-level sensitivity, duplicate-row sensitivity, N1 rate decomposition, pooled correlation without SC3/SC4) are marked as such in the code and the manuscript.
* The stored column `latency_ms_per_1k` holds **seconds** per 1,000 rows (a historical name; found during figure inspection); tables and figures convert it to milliseconds.
* Methods that use target-site information are labelled in the manuscript (GB-IW: unlabeled target presence; MTRS: target observation rates). No method uses target labels.
