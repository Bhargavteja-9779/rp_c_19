"""Pipeline-level invariants: splits, sub-sampling weights, result store, statistics helpers, citation audit."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.manuscript.citations import Citations
from src.manuscript.facts import resolve
from src.statistics.analysis import friedman_nemenyi, paired_vs_ref, rank_biserial, spearman_ci
from src.training.runner_sepsis import neg_subsample, split_groups
from src.training.store import ResultStore


def test_group_split_disjoint_and_complete():
    g = np.repeat(np.arange(500), 7); tr, va, te = split_groups(g, [0.7, 0.1, 0.2], np.random.default_rng(0))
    assert not (set(tr) & set(va) or set(tr) & set(te) or set(va) & set(te)); assert len(set(tr) | set(va) | set(te)) == 500
    assert abs(len(tr) / 500 - 0.7) < 0.01


def test_negative_subsampling_keeps_all_positives_and_unbiased_weight():
    y = np.r_[np.ones(100), np.zeros(100000)].astype(int); idx, w = neg_subsample(y, 0.35, np.random.default_rng(1))
    assert y[idx].sum() == 100 and np.all(w[y[idx] == 1] == 1)
    assert abs(w.sum() / len(y) - 1.0) < 0.02          # weighted size approximates the full data


def test_result_store_resume(tmp_path):
    s = ResultStore(tmp_path / "r.csv"); s.add({"testbed": "X", "setting": "a", "seed": 1, "method": "m", "auroc_cross": 0.7})
    s2 = ResultStore(tmp_path / "r.csv"); assert s2.has("a", 1, "m") and not s2.has("a", 2, "m")
    s2.add({"testbed": "X", "setting": "a", "seed": 2, "method": "m", "auroc_cross": 0.6, "new_col": 5})   # schema growth
    d = pd.read_csv(tmp_path / "r.csv"); assert len(d) == 2 and "new_col" in d


def test_statistics_helpers_known_values():
    assert rank_biserial(np.array([1.0, 2.0, 3.0])) == 1.0 and rank_biserial(np.array([-1.0, -2.0])) == -1.0 and rank_biserial(np.zeros(3)) == 0.0
    rng = np.random.default_rng(0); W = pd.DataFrame({"GB-MRM": rng.normal(0.8, 0.01, 30)}); W["A"] = W["GB-MRM"] - 0.02 + rng.normal(0, 0.002, 30); W["B"] = W["GB-MRM"]
    r = paired_vs_ref(W, baselines=["A", "B"], n_boot=200).set_index("baseline")
    assert r.loc["A", "mean_delta"] > 0.015 and r.loc["A", "p_holm"] < 0.001 and r.loc["B", "wilcoxon_p"] == 1.0   # all-zero differences: no evidence, p = 1
    x = np.arange(40.0); out = spearman_ci(x, x + np.random.default_rng(1).normal(0, 3, 40), n_boot=200); assert out["rho"] > 0.8 and out["lo"] > 0.6
    fn = friedman_nemenyi(pd.DataFrame(rng.random((20, 4)))); assert fn["nemenyi_cd_0.05"] > 0 and abs(sum(fn["avg_ranks"].values()) - 10) < 1e-9


def test_citation_manager_rejects_unverified_keys_and_numbers_by_first_use():
    c = Citations(); t = c.render("x [@zhou2023dams; @josse2019consistency] y [@zhou2023dams]")
    assert t == "x [1, 2] y [1]" and len(c.bibliography()) == 2
    try:
        c.render("[@not_a_real_key]"); raise AssertionError("must fail")
    except KeyError:
        pass


def test_placeholder_resolution_is_strict():
    assert resolve("a <<X>> b", {"X": 3}) == "a 3 b"
    try:
        resolve("<<MISSING>>", {}); raise AssertionError("must fail")
    except KeyError:
        pass


def test_unit_wide_tolerates_reduced_method_list():
    # regression test: quick mode runs a reduced method list; requesting absent methods must not raise (found by the clean quick-mode run)
    from src.statistics.analysis import unit_wide
    df = pd.DataFrame({"testbed": "C", "kind": "main", "unit": ["u1", "u1", "u2", "u2"], "method": ["GB-MRM", "GB-native", "GB-MRM", "GB-native"], "auroc_cross": [0.7, 0.6, 0.8, 0.75]})
    W = unit_wide(df, "C", kinds=["main"], methods=["GB-MRM", "CatBoost-native", "GB-native"])
    assert list(W.columns) == ["GB-MRM", "GB-native"] and len(W) == 2


def test_masked_validation_stacks_unmasked_and_masked_copies_without_labels():
    # A10: the early-stopping set is the unmasked rows plus K masked copies; labels and weights are only repeated, never used to mask
    from types import SimpleNamespace
    from src.models.methods import METHOD_SPECS, _masked_validation
    from src.preprocessing.features import Features
    rng = np.random.default_rng(0); n, d = 400, 6
    V = rng.normal(size=(n, d)); P = rng.integers(0, 2, size=(n, 2)).astype(float)
    ctx = SimpleNamespace(val_feats=Features(V, P, [f"v{i}" for i in range(d)], ["p0", "p1"]), y_val=rng.integers(0, 2, n), w_val=np.ones(n), seed=3,
                          train_raw=SimpleNamespace(d=d, groups=np.arange(n)))
    X, y, w = _masked_validation(METHOD_SPECS["MRM-mval"], ctx, presence=False)
    assert X.shape == (4 * n, d) and len(y) == len(w) == 4 * n
    assert not np.isnan(X[:n]).any() and np.isnan(X[n:]).any()                      # first block untouched, copies masked
    assert np.array_equal(y[:n], y[n:2 * n]) and np.array_equal(y[:n], ctx.y_val)
    X2, _, _ = _masked_validation(METHOD_SPECS["MRM-mval"], ctx, presence=False); assert np.array_equal(np.isnan(X), np.isnan(X2))    # deterministic given the seed
