"""RawTable: the common container every testbed uses.

X       (n, d)  float32  raw measurements, NaN = not measured / missing
static  (n, s)  float32  always-known covariates (age, unit, ...), may have s = 0
groups  (n,)    int64    cluster id: ICU stay / patient / row id.  Rows of one group are contiguous,
                         and sorted by `time` when `time` is not None.
time    (n,)    float32  hour index inside the group (sequential testbeds) or None
y       (n,)    int8     label
"""
from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np


@dataclass
class RawTable:
    X: np.ndarray
    y: np.ndarray
    groups: np.ndarray
    static: np.ndarray | None = None
    time: np.ndarray | None = None
    var_names: list = field(default_factory=list)
    static_names: list = field(default_factory=list)
    sequential: bool = False

    def __len__(self):
        return self.X.shape[0]

    @property
    def d(self):
        return self.X.shape[1]

    def take_rows(self, idx: np.ndarray) -> "RawTable":
        """Row subset (keeps order).  For sequential tables use take_groups instead to keep sequences intact."""
        idx = np.asarray(idx)
        return RawTable(self.X[idx], self.y[idx], self.groups[idx],
                        None if self.static is None else self.static[idx],
                        None if self.time is None else self.time[idx],
                        self.var_names, self.static_names, self.sequential)

    def take_groups(self, gids) -> "RawTable":
        m = np.isin(self.groups, np.asarray(list(gids)))
        return self.take_rows(np.nonzero(m)[0])

    def with_X(self, X_new: np.ndarray) -> "RawTable":
        return RawTable(X_new, self.y, self.groups, self.static, self.time, self.var_names,
                        self.static_names, self.sequential)

    def observed_rate(self) -> np.ndarray:
        return (~np.isnan(self.X)).mean(0)

    def unique_groups(self) -> np.ndarray:
        return np.unique(self.groups)
