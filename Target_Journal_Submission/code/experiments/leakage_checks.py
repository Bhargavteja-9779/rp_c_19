#!/usr/bin/env python3
"""Executable leakage / sanity checks (Phase 8 audit).  Writes supplementary/leakage_checks.json.

  1  N1  stay-level splits are disjoint for every seed; hospitals A and B share no stay id
  2  N1  label-permutation control: models trained on permuted stay labels must score ~0.5 AUROC in-site (GB-native, GB-MRM)
  3  N3  forward-in-time split: all training timestamps < validation < test
  4  N2  / C  row-level splits are disjoint;  C-series: fraction of test rows with an exact duplicate in the training split
  5  N1  MRM augmentation is label-agnostic (function signature has no label argument)
"""
import inspect
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import tabular
from src.data.sepsis import load_sepsis_site
from src.evaluation.metrics import all_metrics
from src.models.methods import TrainContext, fit_method
from src.preprocessing.features import get_builder
from src.preprocessing.masking import mrm_drop
from src.training.runner_sepsis import neg_subsample, split_groups
from src.training.runner_tabular import _strat_split
from src.utils import PKG_ROOT, data_root, load_config


def main():
    cfg = load_config(None, mode="full"); root = data_root(cfg); res = {}
    sites = {s: load_sepsis_site(root, s) for s in "AB"}
    # 1 -------------------------------------------------------------------------------------------------- disjointness
    ok = True; counts = []
    for seed in cfg["seeds"]:
        for s in "AB":
            tr, va, te = split_groups(sites[s].groups, cfg["data"]["sepsis_split"], np.random.default_rng(seed))
            a, b, c = set(tr), set(va), set(te); ok &= not (a & b or a & c or b & c) and len(a | b | c) == len(np.unique(sites[s].groups))
            counts.append((seed, s, len(a), len(b), len(c)))
    res["n1_split_disjoint_all_seeds"] = bool(ok); res["n1_hospitals_share_no_stay_id"] = not (set(np.unique(sites["A"].groups)) & set(np.unique(sites["B"].groups)))
    # 2 -------------------------------------------------------------------------------------------------- permuted labels
    # control: permute the TRAIN and VALIDATION labels (row level); test labels stay true.  A pipeline in which no test-label
    # information reaches feature construction or model fitting must then score ~0.5 on the true test labels *on average*.
    # A single permutation is NOT a valid test: positives are clustered in few stays and the AUROC of a noise-fitted score
    # against those clusters has a large sampling variance (the first single-draw run gave 0.42 / 0.44 and was inconclusive).
    # We therefore average over N_PERM independent permutations and compare the mean (and a t-test) with 0.5.
    builder = get_builder(sites["A"]); S = sites["A"]; FS = builder.build(S)
    perm = {"GB-native": [], "GB-MRM": []}; N_PERM = 10
    for pi in range(N_PERM):
        rng = np.random.default_rng(pi)
        tr, va, te = split_groups(S.groups, cfg["data"]["sepsis_split"], rng)
        y_perm = S.y.copy(); trva = np.nonzero(np.isin(S.groups, np.r_[tr, va]))[0]; y_perm[trva] = rng.permutation(S.y[trva])
        r_tr = np.nonzero(np.isin(S.groups, tr))[0]; r_va = np.nonzero(np.isin(S.groups, va))[0]; r_te = np.nonzero(np.isin(S.groups, te))[0]
        S_perm = S.take_rows(np.arange(len(S))); S_perm.y = y_perm.astype(np.int8); y_true_test = S.y[r_te]
        train_raw = S_perm.take_rows(r_tr); sidx, w_row = neg_subsample(train_raw.y, cfg["data"]["neg_keep_prob"], rng)
        vsub, w_val = neg_subsample(S_perm.y[r_va], cfg["data"]["neg_keep_prob"], rng)
        ctx = TrainContext(train_raw=train_raw, val_feats=FS.take(r_va[vsub]), y_val=S_perm.y[r_va][vsub], w_val=w_val, builder=builder, sample_idx=sidx, w_row=w_row,
                           seed=11, cfg=cfg, n_jobs=cfg["compute"]["n_jobs"], F_train=FS.take(r_tr), var_names=S.var_names)
        for m in perm:
            p = fit_method(m, ctx).predict(FS.take(r_te)); perm[m].append(float(all_metrics(y_true_test, p)["auroc"]))
        print(f"  permutation {pi}: " + " | ".join(f"{m} {v[-1]:.3f}" for m, v in perm.items()), flush=True)
    from scipy import stats as _st
    res["n1_permuted_label_in_site_auroc_by_permutation"] = perm
    res["n1_permuted_label_summary"] = {m: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)), "min": float(np.min(v)), "max": float(np.max(v)),
                                           "t_test_vs_0.5_p": float(_st.ttest_1samp(v, 0.5).pvalue)} for m, v in perm.items()}
    res["n1_permuted_label_pass_mean_within_0.03_of_0.5"] = bool(all(abs(np.mean(v) - 0.5) < 0.03 for v in perm.values()))
    # 3 -------------------------------------------------------------------------------------------------- air quality timeline
    air = tabular.load_air(root, cfg); a = cfg["data"]["air_quality"]; tl = True
    for s, e in air.items():
        ts = pd.to_datetime(e["ts"]); tl &= bool(ts[ts <= a["train_end"]].max() < ts[(ts > a["train_end"]) & (ts <= a["val_end"])].min() < ts[ts >= a["test_start"]].min())
    res["n3_chronological_train_val_test"] = tl
    # 4 -------------------------------------------------------------------------------------------------- tabular splits + duplicates
    heart = tabular.load_heart(root); ok = True
    for s, T in heart.items():
        for seed in cfg["seeds"]:
            try: tr_, va_, te_ = _strat_split(T.y, (0.7, 0.1, 0.2), seed)
            except ValueError: continue
            ok &= not (set(tr_) & set(va_) or set(tr_) & set(te_) or set(va_) & set(te_))
    res["n2_row_splits_disjoint"] = bool(ok); dup = {}
    for rec in tabular.select_openml_tasks(root, cfg)[: cfg["data"]["controlled"]["n_datasets"]]:
        raw = tabular.load_openml(root, rec, cfg["data"]["controlled"]["max_rows"]); tr_, va_, te_ = _strat_split(raw.y, cfg["data"]["tabular_split"], cfg["seeds"][0])
        trset = {r.tobytes() for r in raw.X[tr_]}; dup[rec["name"]] = float(np.mean([r.tobytes() in trset for r in raw.X[te_]]))
    res["c_test_rows_with_exact_duplicate_in_train"] = dup
    # 5 -------------------------------------------------------------------------------------------------- label-agnostic augmentation
    res["mrm_drop_signature"] = str(inspect.signature(mrm_drop)); res["mrm_drop_has_label_argument"] = any(k in inspect.signature(mrm_drop).parameters for k in ("y", "labels", "label"))
    out = PKG_ROOT / "supplementary" / "leakage_checks.json"; out.parent.mkdir(exist_ok=True); json.dump(res, open(out, "w"), indent=2, default=str)
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    t = time.time(); main(); print(f"done in {time.time()-t:.0f}s")
