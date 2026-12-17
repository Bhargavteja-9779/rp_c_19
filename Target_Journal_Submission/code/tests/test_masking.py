import numpy as np
import pytest
from src.preprocessing import masking as M


def table(n=4000, d=12, seed=0, miss=0.1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d)).astype(np.float32)
    X[rng.random((n, d)) < miss] = np.nan
    return X, rng


@pytest.mark.parametrize("kind", ["mcar", "mar", "mnar"])
def test_drop_only_observed_and_rate_calibrated(kind):
    X, rng = table()
    obs = ~np.isnan(X)
    fn = {"mcar": M.drop_mcar, "mar": M.drop_mar, "mnar": M.drop_mnar}[kind]
    for rho in (0.1, 0.3, 0.6):
        drop = fn(X, obs, np.random.default_rng(1), rho, spread=0.0)
        assert not (drop & ~obs).any(), "dropped a cell that was already missing"
        realised = drop.sum() / obs.sum()
        assert abs(realised - rho) < 0.03, (kind, rho, realised)


def test_block_drops_whole_columns_for_a_group_fraction():
    X, rng = table(n=3000, miss=0.0)
    groups = np.repeat(np.arange(300), 10)
    drop = M.drop_block(X, ~np.isnan(X), np.random.default_rng(3), groups)
    cols = np.nonzero(drop.any(0))[0]
    assert 1 <= len(cols) <= int(np.ceil(0.35 * X.shape[1]))
    for g in np.unique(groups):                       # all-or-nothing inside a group
        sl = drop[groups == g][:, cols]
        assert sl.all() or (~sl).all()


def test_mrm_is_label_agnostic_and_deterministic():
    X, _ = table(); groups = np.arange(len(X))
    mix = {"mcar": .4, "mar": .2, "mnar": .2, "block": .2}
    a = M.mrm_drop(X, groups, np.random.default_rng(5), mix, 0.5)
    b = M.mrm_drop(X, groups, np.random.default_rng(5), mix, 0.5)
    assert (a == b).all()
    # the function signature has no label argument at all: guard against someone adding one
    import inspect
    assert "y" not in inspect.signature(M.mrm_drop).parameters


def test_injection_rates_and_informative_presence():
    X = np.random.default_rng(0).normal(size=(20000, 10)).astype(np.float32)
    y = (np.arange(len(X)) % 4 == 0).astype(np.int8)
    rng = np.random.default_rng(2)
    Xi = M.inject(X, y, np.arange(len(X)), rng, {"kind": "informative", "p_pos": 0.10, "p_neg": 0.40})
    m = np.isnan(Xi)
    assert abs(m[y == 1].mean() - 0.10) < 0.01 and abs(m[y == 0].mean() - 0.40) < 0.01
    Xb = M.inject(X, y, np.arange(len(X)), rng, {"kind": "block", "frac_cols": 0.2})
    assert np.isnan(Xb).all(0).sum() == 2


def test_rate_matched_transplant_matches_target_rates():
    X, rng = table(n=30000, d=8, miss=0.05)
    r_src = (~np.isnan(X)).mean(0)
    r_tgt = r_src * np.array([1, .9, .8, .7, .5, .3, 1.0, 1.0])
    Xt = M.rate_matched_transplant(X, np.random.default_rng(0), r_src, r_tgt)
    assert np.allclose((~np.isnan(Xt)).mean(0), r_tgt, atol=0.01)
    # never *adds* observations
    assert (np.isnan(Xt) | ~np.isnan(X)).all() and not (~np.isnan(Xt) & np.isnan(X)).any()
