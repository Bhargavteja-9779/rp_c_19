import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from src.data.raw_table import RawTable
from src.evaluation.metrics import cluster_bootstrap_auc, weighted_auc_sorted, ece_equal_mass
from src.preprocessing.features import SequentialBuilder, TabularBuilder


def seq_table(n_groups=40, d=10, seed=0):
    rng = np.random.default_rng(seed)
    lens = rng.integers(5, 40, n_groups); g = np.repeat(np.arange(n_groups), lens)
    X = rng.normal(size=(len(g), d)).astype(np.float32); X[rng.random(X.shape) < 0.7] = np.nan
    return RawTable(X=X, y=np.zeros(len(g), np.int8), groups=g, static=np.zeros((len(g), 1), np.float32),
                    time=np.concatenate([np.arange(1, l + 1) for l in lens]).astype(np.float32),
                    var_names=[f"v{i}" for i in range(d)], static_names=["s"], sequential=True)


def test_sequential_features_match_pandas_reference():
    rt = seq_table(); F = SequentialBuilder().build(rt); d = rt.d
    df = pd.DataFrame(rt.X); df["g"] = rt.groups
    locf = df.groupby("g").ffill().to_numpy(np.float32)
    assert np.allclose(np.nan_to_num(locf, nan=-9), np.nan_to_num(F.values[:, :d], nan=-9))
    cnt = df.groupby("g")[list(range(d))].transform(lambda s: s.notna().cumsum()).to_numpy(np.float32)
    assert np.allclose(cnt, F.presence[:, d:])
    # hours since last measurement
    ar = df.groupby("g").cumcount().to_numpy()
    for j in range(d):
        last = np.where(df[j].notna(), ar, np.nan); last = pd.Series(last).groupby(df["g"]).ffill().to_numpy()
        ref = ar - last
        assert np.allclose(np.nan_to_num(ref, nan=-9), np.nan_to_num(F.presence[:, j], nan=-9)), j


def test_features_never_look_ahead():
    rt = seq_table(); b = SequentialBuilder()
    F0 = b.build(rt)
    # change the future of one stay: its past features must not change
    g = 3; idx = np.nonzero(rt.groups == g)[0]; cut = idx[len(idx) // 2]
    X2 = rt.X.copy(); X2[cut + 1: idx[-1] + 1] = np.random.default_rng(1).normal(size=X2[cut + 1: idx[-1] + 1].shape)
    F1 = b.build(rt, X2)
    assert np.allclose(np.nan_to_num(F0.values[: cut + 1]), np.nan_to_num(F1.values[: cut + 1]))
    assert np.allclose(np.nan_to_num(F0.presence[: cut + 1]), np.nan_to_num(F1.presence[: cut + 1]))


def test_tabular_presence_block():
    X = np.array([[1, np.nan], [np.nan, np.nan]], np.float32)
    rt = RawTable(X=X, y=np.array([0, 1], np.int8), groups=np.arange(2), var_names=["a", "b"])
    F = TabularBuilder().build(rt)
    assert F.presence.tolist() == [[0, 1, 1], [1, 1, 2]]


def test_cluster_bootstrap_auc_point_estimate_matches_sklearn():
    rng = np.random.default_rng(0); n = 3000
    g = np.repeat(np.arange(300), 10); y = (rng.random(n) < 0.2).astype(int)
    s = rng.normal(size=n) + 1.2 * y
    o = np.argsort(s)
    assert abs(weighted_auc_sorted(y[o], np.ones(n)) - roc_auc_score(y, s)) < 1e-9
    B = cluster_bootstrap_auc(y, g, [s], B=200, seed=1)[:, 0]
    assert abs(B.mean() - roc_auc_score(y, s)) < 0.01 and B.std() > 0


def test_ece_perfect_and_bad():
    y = np.array([0, 1] * 500); assert ece_equal_mass(y, np.full(1000, 0.5)) < 1e-9
    assert ece_equal_mass(y, np.where(y == 1, 0.01, 0.99)) > 0.9
