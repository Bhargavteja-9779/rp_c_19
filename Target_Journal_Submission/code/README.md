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
| `experiments/leakage_checks.py` | Executable leakage / sanity checks (writes `../supplementary/leakage_checks.json`). |
| `tests/` | Unit tests (masking calibration, no look-ahead, label-agnostic augmentation, metrics). |
| `scripts/download_data.py` | Downloads all public data into `../../data_raw/` (git-ignored). |

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # or: conda env create -f environment.yml
pytest -q tests                          # unit tests (seconds)
python run_all.py --mode quick           # pipeline check, minutes, results_quick/
python run_all.py --mode full            # full experiment (hours on 4 CPU cores; resumable)
python experiments/leakage_checks.py     # leakage checks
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

* `../PREREGISTRATION.md` froze the design before any result existed and lists every later amendment (A1-A6) with its reason.
* Methods that use target-site information are labelled in the manuscript (GB-IW: unlabeled target presence; MTRS: target observation rates). No method uses target labels.
