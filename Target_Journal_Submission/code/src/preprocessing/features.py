"""Feature builders.  A builder maps a RawTable (possibly with extra NaNs from masking) to a feature matrix.

SequentialBuilder (ICU hours)  values  : last observed value (LOCF; NaN if never measured), 6-h rolling mean/std of
                                         the 8 vital signs, static covariates, ICU length-of-stay hour
                               presence: hours since last measurement, cumulative number of measurements
TabularBuilder (i.i.d. rows)   values  : the raw columns (NaN native)
                               presence: per-column missing flags + number of missing columns
"""
from __future__ import annotations

import numpy as np

from ..data.raw_table import RawTable

N_VITALS = 8
WINDOW = 6


class Features:
    """Feature matrix split into 'values' and 'presence' blocks so that methods choose a subset by slicing."""

    def __init__(self, values: np.ndarray, presence: np.ndarray, vnames: list, pnames: list):
        self.values, self.presence, self.vnames, self.pnames = values, presence, vnames, pnames

    def matrix(self, presence: bool) -> np.ndarray:
        return np.hstack([self.values, self.presence]) if presence else self.values

    def names(self, presence: bool) -> list:
        return self.vnames + self.pnames if presence else self.vnames

    def take(self, idx) -> "Features":
        return Features(self.values[idx], self.presence[idx], self.vnames, self.pnames)

    def __len__(self):
        return self.values.shape[0]


def _group_start(groups: np.ndarray) -> np.ndarray:
    n = len(groups)
    new = np.r_[True, groups[1:] != groups[:-1]]
    return np.maximum.accumulate(np.where(new, np.arange(n), 0))


class SequentialBuilder:
    def build(self, raw: RawTable, X: np.ndarray | None = None) -> Features:
        X = raw.X if X is None else X
        n, d = X.shape
        obs = ~np.isnan(X)
        ar = np.arange(n, dtype=np.int64)
        start = _group_start(raw.groups)
        # last observation (LOCF) and time since it ---------------------------------------------------------------
        last_idx = np.maximum.accumulate(np.where(obs, ar[:, None], -1), axis=0)
        valid = last_idx >= start[:, None]
        li = np.clip(last_idx, 0, None)
        last_val = np.where(valid, X[li, np.arange(d)[None, :]], np.nan).astype(np.float32)
        since = np.where(valid, (ar[:, None] - last_idx), np.nan).astype(np.float32)
        # cumulative measurement count inside the stay ------------------------------------------------------------
        cs = np.cumsum(obs, axis=0, dtype=np.int32)
        base = np.where(start[:, None] > 0, cs[np.maximum(start - 1, 0)], 0)
        cnt = (cs - base).astype(np.float32)
        # rolling mean / std of the vitals over the last WINDOW hours (measured values only) ----------------------------
        v = np.where(obs[:, :N_VITALS], X[:, :N_VITALS], 0.0).astype(np.float64)
        o = obs[:, :N_VITALS].astype(np.float64)
        pad = lambda a: np.vstack([np.zeros((1, a.shape[1])), np.cumsum(a, axis=0)])
        S1, S2, C = pad(v), pad(v * v), pad(o)
        hi = ar + 1
        lo = np.maximum(ar + 1 - WINDOW, start)
        c = C[hi] - C[lo]
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = (S1[hi] - S1[lo]) / c
            var = (S2[hi] - S2[lo]) / c - mean ** 2
        mean = np.where(c > 0, mean, np.nan)
        std = np.where(c > 1, np.sqrt(np.maximum(var, 0.0)), np.nan)
        static = raw.static if raw.static is not None else np.zeros((n, 0), np.float32)
        time = raw.time[:, None] if raw.time is not None else (ar - start + 1)[:, None].astype(np.float32)
        values = np.hstack([last_val, mean.astype(np.float32), std.astype(np.float32), static, time]).astype(np.float32)
        presence = np.hstack([since, cnt]).astype(np.float32)
        vn = [f"last_{v}" for v in raw.var_names] + [f"mean{WINDOW}_{v}" for v in raw.var_names[:N_VITALS]] + \
             [f"std{WINDOW}_{v}" for v in raw.var_names[:N_VITALS]] + list(raw.static_names) + ["ICULOS"]
        pn = [f"since_{v}" for v in raw.var_names] + [f"count_{v}" for v in raw.var_names]
        return Features(values, presence, vn, pn)


class TabularBuilder:
    def build(self, raw: RawTable, X: np.ndarray | None = None) -> Features:
        X = raw.X if X is None else X
        st = raw.static if raw.static is not None else np.zeros((len(X), 0), np.float32)
        values = np.hstack([X, st]).astype(np.float32)
        flags = np.isnan(X).astype(np.float32)
        presence = np.hstack([flags, flags.sum(1, keepdims=True)]).astype(np.float32)
        vn = list(raw.var_names) + list(raw.static_names)
        pn = [f"miss_{v}" for v in raw.var_names] + ["miss_count"]
        return Features(values, presence, vn, pn)


def get_builder(raw: RawTable):
    return SequentialBuilder() if raw.sequential else TabularBuilder()
