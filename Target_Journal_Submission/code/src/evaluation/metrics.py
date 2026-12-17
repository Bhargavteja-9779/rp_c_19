"""Metrics and fast cluster-bootstrap utilities."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score


def ece_equal_mass(y, p, bins: int = 10) -> float:
    """Expected calibration error with equal-mass bins."""
    order = np.argsort(p)
    y, p = np.asarray(y)[order], np.asarray(p)[order]
    chunks = np.array_split(np.arange(len(p)), bins)
    n = len(p)
    return float(sum(len(c) / n * abs(y[c].mean() - p[c].mean()) for c in chunks if len(c)))


def all_metrics(y, p, w=None) -> dict:
    y = np.asarray(y)
    if y.min() == y.max():
        return {"auroc": np.nan, "auprc": np.nan, "brier": np.nan, "ece": np.nan}
    return {"auroc": float(roc_auc_score(y, p, sample_weight=w)),
            "auprc": float(average_precision_score(y, p, sample_weight=w)),
            "brier": float(brier_score_loss(y, np.clip(p, 0, 1), sample_weight=w)),
            "ece": ece_equal_mass(y, p)}


def weighted_auc_sorted(y_sorted: np.ndarray, w_sorted: np.ndarray) -> float:
    """AUROC for rows already sorted ascending by score; weights w (non-negative).  Ties are ignored (continuous
    scores).  O(n)."""
    wpos = w_sorted * (y_sorted == 1)
    wneg = w_sorted * (y_sorted == 0)
    cneg = np.cumsum(wneg) - wneg                     # negative weight strictly below each row
    num = float((wpos * cneg).sum())
    den = float(wpos.sum() * wneg.sum())
    return num / den if den > 0 else np.nan


def cluster_bootstrap_auc(y, groups, score_list, B: int = 500, seed: int = 0):
    """Paired cluster bootstrap of AUROC for several score vectors (same rows).

    Returns an array (B, len(score_list)) of AUROC per resample; resampling unit = group (ICU stay / patient).
    """
    rng = np.random.default_rng(seed)
    y = np.asarray(y); ug, inv = np.unique(groups, return_inverse=True)
    G = len(ug)
    orders = [np.argsort(s, kind="mergesort") for s in score_list]
    ys = [y[o] for o in orders]; invs = [inv[o] for o in orders]
    out = np.empty((B, len(score_list)))
    for b in range(B):
        cnt = np.bincount(rng.integers(0, G, G), minlength=G).astype(np.float64)
        for k in range(len(score_list)):
            out[b, k] = weighted_auc_sorted(ys[k], cnt[invs[k]])
    return out


def percentile_ci(x, alpha=0.05):
    x = np.asarray(x); x = x[~np.isnan(x)]
    return float(np.percentile(x, 100 * alpha / 2)), float(np.percentile(x, 100 * (1 - alpha / 2)))
