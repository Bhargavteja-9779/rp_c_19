"""Permutation-calibrated ARS ("ARS excess"; PREREGISTRATION A14).

The observed ARS (A11) is not zero when presence carries no information about the label: the per-class rates are estimated from a
finite table (so the drop probabilities q_j are never exactly 0) and the equalising drop damages only the rows of one class.  The
null below recomputes the *whole* statistic after permuting the labels of the source TRAINING table, i.e. under the hypothesis
"no association between whether a variable is measured and the label in the training table":

    for r in 1..R:  permute y_train -> rates* -> q*_j -> equalising drop of the source validation table by the TRUE validation
                    class (same number of draws as the observed ARS) -> ARS*_r = AUROC(val) - mean AUROC(equalised val)

    ars_excess = ARS - mean_r(ARS*_r);      ars_p = (1 + #{r : ARS*_r >= ARS}) / (R + 1)

Only source labels and the fitted model are used (no target data, no target labels).  The random stream is seeded by seed + 303 and
is separate from the stream of the observed ARS (seed + 202), so adding the null changes no other stored quantity.  Row-level
permutation is valid for i.i.d. rows; for dependent rows (N1: hours of one stay; N3: hourly series) the null is too narrow, which is
stated in the manuscript.
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics import roc_auc_score

from ..preprocessing.masking import apply_drop, class_rate_equalise_drop, class_rates


def ars_null_stats(builder, pred, train_raw, val_raw, seed: int, draws: int, R: int, ars_obs: float, a_val: float) -> dict:
    """Permutation null of ARS for one fitted model; returns the four columns written to the result rows."""
    nrng = np.random.default_rng(seed + 303)
    y_tr = np.asarray(train_raw.y); null = []
    for _ in range(R):
        rates = class_rates(train_raw.X, nrng.permutation(y_tr))
        if rates is None:
            continue
        a = [roc_auc_score(val_raw.y, pred.predict(builder.build(
                val_raw, apply_drop(val_raw.X, class_rate_equalise_drop(val_raw.X, val_raw.y, nrng, rates)))))
             for _ in range(draws)]
        null.append(a_val - float(np.nanmean(a)))
    v = np.asarray(null, float)
    if len(v) < 2:
        return {"ars_null_mean": np.nan, "ars_null_sd": np.nan, "ars_excess": np.nan, "ars_p": np.nan, "ars_null_R": len(v)}
    return {"ars_null_mean": float(v.mean()), "ars_null_sd": float(v.std(ddof=1)), "ars_excess": float(ars_obs - v.mean()),
            "ars_p": float((1 + int((v >= ars_obs).sum())) / (len(v) + 1)), "ars_null_R": int(len(v))}


def ars_variant_stats(builder, pred, train_raw, val_raw, seed: int, draws: int, a_val: float) -> dict:
    """PREREGISTRATION A16 (post hoc): two source-only variants of ARS computed for one fitted model.

    ars_rev : the training-table drop probabilities applied to the OTHER class (the less-often-observed class of each variable).  If the
              ARS floor is the model's reliance on a chance presence-label association of its own training sample, ars_rev is negative.
    ars_val : equalise the labelled source VALIDATION table by its own class-wise observation rates (a gap that is a chance feature of
              the validation sample is unrelated to what the model learned; a population-level gap is present in both tables).
    Draw seed seed + 404 (separate from the seed + 202 stream of ARS and the seed + 303 stream of the permutation null)."""
    rng = np.random.default_rng(seed + 404); y = np.asarray(val_raw.y)
    rates_tr, rates_val = class_rates(train_raw.X, train_raw.y), class_rates(val_raw.X, val_raw.y)

    def drop_auc(labels, rates):
        if rates is None:
            return np.nan
        a = [roc_auc_score(y, pred.predict(builder.build(val_raw, apply_drop(val_raw.X, class_rate_equalise_drop(val_raw.X, labels, rng, rates)))))
             for _ in range(draws)]
        return a_val - float(np.nanmean(a))

    return {"ars_rev": drop_auc(1 - y, rates_tr), "ars_val": drop_auc(y, rates_val)}
