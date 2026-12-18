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


# ------------------------------------------------------------------------------- stage 2 (PREREGISTRATION A11)
def informative_table(n=20000, d=10, p_pos=0.10, p_neg=0.40, seed=0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.3).astype(np.int8)
    X = rng.normal(size=(n, d)).astype(np.float32) + y[:, None]
    p = np.where(y[:, None] == 1, p_pos, p_neg)
    X[rng.random((n, d)) < p] = np.nan
    return X, y


def test_class_rate_equalisation_equalises_per_class_rates_and_only_removes_cells():
    X, y = informative_table()
    r1, r0 = M.class_rates(X, y); assert (r1 - r0).min() > 0.25                            # strongly informative presence
    drop = M.class_rate_equalise_drop(X, y, np.random.default_rng(1))
    assert not (drop & np.isnan(X)).any(), "may only drop observed cells"
    X2 = M.apply_drop(X, drop)
    assert np.array_equal(X2[~drop & ~np.isnan(X)], X[~drop & ~np.isnan(X)])                # values untouched
    e1, e0 = M.class_rates(X2, y)
    assert np.abs(e1 - e0).max() < 0.02, (e1, e0)                                          # rates equal after the drop
    assert np.allclose(e1, np.minimum(r1, r0), atol=0.02)                                  # they equal the lower of the two rates
    assert drop[y == 0].sum() == 0                                                         # only the more-often-observed class (positives here) is thinned


def test_class_rate_equalisation_is_a_noop_without_association_or_with_one_class():
    X, y = informative_table(p_pos=0.25, p_neg=0.25)
    drop = M.class_rate_equalise_drop(X, y, np.random.default_rng(2))
    assert drop.sum() / (~np.isnan(X)).sum() < 0.01                                        # only sampling noise remains
    assert M.class_rate_equalise_drop(X, np.zeros_like(y), np.random.default_rng(2)).sum() == 0
    assert M.class_rates(X, np.ones_like(y)) is None


def test_class_rate_equalisation_uses_source_rates_for_another_table_without_its_labels_of_rates():
    Xs, ys = informative_table(seed=3); Xv, yv = informative_table(n=6000, seed=4)
    rates = M.class_rates(Xs, ys)                                                          # estimated on the source training table only
    drop = M.class_rate_equalise_drop(Xv, yv, np.random.default_rng(5), rates)
    e1, e0 = M.class_rates(M.apply_drop(Xv, drop), yv)
    assert np.abs(e1 - e0).max() < 0.04


def test_abm_copy_keeps_class_rates_equal_and_adds_mcar_missingness():
    X, y = informative_table()
    drop = M.abm_drop(X, y, np.arange(len(y)), np.random.default_rng(6), rho_max=0.5)
    assert not (drop & np.isnan(X)).any()
    X2 = M.apply_drop(X, drop); e1, e0 = M.class_rates(X2, y)
    assert np.abs(e1 - e0).max() < 0.03 and e1.mean() < M.class_rates(X, y)[1].mean() + 1e-6   # equal rates, and lower than the lower original rate (extra MCAR)


def test_abm_specs_stack_the_expected_blocks():
    from types import SimpleNamespace
    from src.models.methods import METHOD_SPECS, _stack_training
    from src.preprocessing.features import TabularBuilder
    from src.data.raw_table import RawTable
    X, y = informative_table(n=8000, d=6)
    raw = RawTable(X, y, np.arange(len(y)), var_names=[f"v{i}" for i in range(6)]); b = TabularBuilder(); F = b.build(raw)
    ctx = SimpleNamespace(train_raw=raw, builder=b, sample_idx=np.arange(len(y)), w_row=np.ones(len(y), np.float32), seed=1, F_train=F, cfg={"data": {"neg_keep_prob": 1.0}})
    Xa, ya, wa = _stack_training(METHOD_SPECS["GB-ABM"], ctx); Xp, yp, wp = _stack_training(METHOD_SPECS["GB-ABM-pure"], ctx); Xm, _, _ = _stack_training(METHOD_SPECS["GB-MCAR"], ctx)
    n = len(y)
    assert Xa.shape[0] == Xm.shape[0] == 4 * n and Xp.shape[0] == 3 * n                    # original + 3 copies; pure = 3 copies only
    assert np.array_equal(Xa[:n], X, equal_nan=True)                                       # the original rows come first and are untouched
    r1, r0 = M.class_rates(Xp, np.tile(y, 3)); assert np.abs(r1 - r0).max() < 0.04          # the pure variant has no class-conditional presence pattern left
    q1, q0 = M.class_rates(Xm[n:], np.tile(y, 3)); assert (q1 - q0).min() > 0.15            # GB-MCAR copies keep it


# ---- A13 injected patterns
def _toy(n=6000, d=12, seed=0):
    rng = np.random.default_rng(seed); y = (rng.random(n) < 0.4).astype(int); X = rng.normal(size=(n, d)); X[:, :3] += y[:, None]; return X, y, rng


def test_informative_subset_puts_the_class_gap_on_a_fixed_subset_only():
    X, y, rng = _toy(); spec = {"kind": "informative_subset", "name": "SP3", "frac_cols": 0.25, "p_pos": 0.10, "p_neg": 0.40, "rate_other": 0.25}
    Xi = M.inject(X, y, np.arange(12), rng, spec); r1, r0 = M.class_rates(Xi, y); gap = np.abs(r1 - r0)
    assert (gap > 0.2).sum() == 3 and (gap < 0.06).sum() == 9                                  # ceil(0.25 * 12) = 3 variables carry the gap of 0.3, the others none
    Xj = M.inject(X, y, np.arange(12), np.random.default_rng(5), spec); s1 = set(np.where(np.abs(np.subtract(*M.class_rates(Xj, y))) > 0.2)[0])
    assert s1 == set(np.where(gap > 0.2)[0])                                                  # the subset does not depend on the generator stream (same for train / validation / test rows)


def test_covariate_pattern_needs_no_direct_label_dependence_beyond_the_score():
    X, y, rng = _toy(); spec = {"kind": "covariate", "p_u0": 0.40, "p_u1": 0.10}
    Xi = M.inject(X, y, np.arange(12), rng, spec); assert abs(np.isnan(Xi).mean() - 0.25) < 0.01
    r1, r0 = M.class_rates(Xi, y); assert 0.03 < np.abs(r1 - r0).mean() < 0.15 and (r1 > r0).all()          # positives (high score) are measured more often
    Xs = X.copy(); Xs[:, :3] -= y[:, None]                                                      # remove the label signal from the covariates: the gap must vanish
    r1s, r0s = M.class_rates(M.inject(Xs, y, np.arange(12), np.random.default_rng(1), spec), y); assert np.abs(r1s - r0s).mean() < 0.03


def test_rowgroup_negative_control_is_label_free():
    X, y, rng = _toy(); spec = {"kind": "rowgroup", "p_hi": 0.40, "p_lo": 0.10}
    Xi = M.inject(X, y, np.arange(12), rng, spec); assert abs(np.isnan(Xi).mean() - 0.25) < 0.01
    r1, r0 = M.class_rates(Xi, y); assert np.abs(r1 - r0).mean() < 0.03
    rowmiss = np.isnan(Xi).mean(1); assert rowmiss.std() > 0.1                                  # heterogeneous rows, but unrelated to the label


# ---- stage 3 (A14): permutation-calibrated ARS ----------------------------------------------------------------------------
class _StubBuilder:
    def build(self, raw, X=None):
        return raw.X if X is None else X


class _PresenceModel:
    """Scores a row by its observed values and penalises missing cells, i.e. it relies on presence."""
    def predict(self, F):
        return np.nansum(F, 1) - 1.5 * np.isnan(F).sum(1)


def _table(rng, n, d, p_obs_pos, p_obs_neg):
    from types import SimpleNamespace
    y = (rng.random(n) < 0.5).astype(np.int8)
    X = (rng.normal(size=(n, d)) + 0.8 * y[:, None]).astype(np.float32)
    p = np.where(y == 1, p_obs_pos, p_obs_neg)[:, None]
    X[rng.random((n, d)) > p] = np.nan
    return SimpleNamespace(X=X, y=y)


def test_ars_null_is_large_with_association_and_small_without():
    from sklearn.metrics import roc_auc_score
    from src.training.arsnull import ars_null_stats
    from src.preprocessing.masking import apply_drop, class_rate_equalise_drop, class_rates
    out = {}
    for name, (pp, pn) in {"assoc": (0.9, 0.5), "none": (0.7, 0.7)}.items():
        rng = np.random.default_rng(3); tr, va = _table(rng, 6000, 6, pp, pn), _table(rng, 3000, 6, pp, pn)
        model, b = _PresenceModel(), _StubBuilder()
        a_val = roc_auc_score(va.y, model.predict(va.X))
        arng = np.random.default_rng(5); rates = class_rates(tr.X, tr.y)
        a_eq = np.mean([roc_auc_score(va.y, model.predict(apply_drop(va.X, class_rate_equalise_drop(va.X, va.y, arng, rates)))) for _ in range(3)])
        out[name] = ars_null_stats(b, model, tr, va, 11, 3, 20, a_val - a_eq, a_val)
    assert out["assoc"]["ars_excess"] > 0.02 and out["assoc"]["ars_p"] == pytest.approx(1 / 21)
    assert abs(out["none"]["ars_excess"]) < 0.01 and out["none"]["ars_p"] > 0.05
    assert out["assoc"]["ars_null_R"] == 20


def test_ars_null_is_deterministic_and_does_not_touch_the_observed_stream():
    from sklearn.metrics import roc_auc_score
    from src.training.arsnull import ars_null_stats
    rng = np.random.default_rng(1); tr, va = _table(rng, 2000, 5, 0.8, 0.6), _table(rng, 1000, 5, 0.8, 0.6)
    model, b = _PresenceModel(), _StubBuilder(); a_val = roc_auc_score(va.y, model.predict(va.X))
    r1 = ars_null_stats(b, model, tr, va, 7, 3, 6, 0.05, a_val); r2 = ars_null_stats(b, model, tr, va, 7, 3, 6, 0.05, a_val)
    r3 = ars_null_stats(b, model, tr, va, 8, 3, 6, 0.05, a_val)
    assert r1 == r2 and r1["ars_null_mean"] != r3["ars_null_mean"]
    assert not np.isnan(tr.X).all() and tr.y.dtype == np.int8            # inputs are not modified


def test_heldout_selector_is_disjoint_from_the_development_tasks(tmp_path):
    import json
    from src.data import tabular
    sel = [{"id": i, "name": f"d{i}"} for i in range(21)]
    (tmp_path / "openml").mkdir(); (tmp_path / "openml" / "selection.json").write_text(json.dumps(sel))
    cfg = {"data": {"controlled": {"n_datasets": 12, "n_heldout": 9}}}
    dev = tabular.select_openml_tasks(tmp_path, cfg); held = tabular.select_openml_tasks(tmp_path, cfg, held_out=True)
    assert len(dev) == 12 and len(held) == 9 and not ({r["id"] for r in dev} & {r["id"] for r in held})


# ---------------------------------------------------------------------------------------------- stage 4 (A17): consensus-presence masking
def _sites(n=9000, d=10, S=3, gaps=None, seed=0):
    rng = np.random.default_rng(seed); y = (rng.random(n) < 0.4).astype(int); site = np.arange(n) % S
    X0 = np.ones((n, d), np.float32); X = X0.copy()
    for s in range(S):
        m = site == s; X[m] = M.inject_gaps(X0[m], y[m], rng, np.asarray(gaps[s], float))
    return X, y, site, rng


def test_inject_gaps_realises_the_requested_class_gap():
    X, y, site, _ = _sites(gaps=[[0.3, -0.2, 0.0]] * 3 + [[0.0] * 3] * 0, d=3)
    r1, r0 = M.class_rates(X, y)
    assert r1[0] - r0[0] == pytest.approx(0.3, abs=0.03) and r1[1] - r0[1] == pytest.approx(-0.2, abs=0.03) and abs(r1[2] - r0[2]) < 0.03


def test_habit_screen_flags_site_specific_gaps_and_keeps_the_stable_core():
    d = 10; gaps = [[0.3] * 5 + [0.3] * 5, [0.3] * 5 + [-0.3] * 5, [0.3] * 5 + [0.3] * 5]
    X, y, site, rng = _sites(gaps=gaps, d=d)
    sc = M.habit_screen(X, y, site, 3)
    assert sc["flagged"][5:].all(), "true habits must be flagged"
    assert sc["flagged"][:5].sum() <= 1, "stable variables are (almost) never flagged"
    assert (sc["gamma"][5:] == 0).all()                                   # sites disagree in sign: no consensus
    assert not (sc["gamma"][:5] != 0).any()                               # unflagged variables carry no core
    Q = M.site_drop_probs(sc["rates"], sc["flagged"], sc["gamma"])
    assert (Q[:, :, :5] == 0).all() and (Q[:, :, 5:] >= 0).all()
    Xk = M.apply_drop(X, M.site_class_drop(X, y, site, rng, Q))
    sc2 = M.habit_screen(Xk, y, site, 3)
    assert np.abs(sc2["g"][:, 5:]).max() < 0.05 and sc2["g"][:, :5].min() > 0.2


def test_habit_screen_null_is_calibrated_and_consensus_core_is_conservative():
    ps = []
    for seed in range(60):
        X, y, site, _ = _sites(n=6000, d=8, gaps=[[0.3] * 8] * 3, seed=seed)
        sc = M.habit_screen(X, y, site, 3); ps.append(sc["p"])
    ps = np.concatenate(ps); assert 0.02 < (ps < 0.05).mean() < 0.09
    X, y, site, _ = _sites(n=9000, d=4, gaps=[[0.3, 0.3, 0.3, 0.0], [0.15, 0.3, 0.3, 0.0], [0.3, 0.3, 0.3, 0.0]], seed=4)
    sc = M.habit_screen(X, y, site, 3)
    assert sc["flagged"][0] and 0.05 < sc["gamma"][0] < 0.15              # core = the smallest site gap, shrunk by its confidence bound


def test_site_drop_probs_reach_the_target_gap_without_adding_cells():
    rates = np.zeros((2, 2, 3)); rates[:, 1] = [[0.9, 0.5, 0.6], [0.8, 0.5, 0.6]]; rates[:, 0] = [[0.5, 0.5, 0.9], [0.6, 0.5, 0.9]]
    flagged = np.array([True, True, True]); gamma = np.array([0.1, 0.0, -0.1])
    Q = M.site_drop_probs(rates, flagged, gamma)
    r1 = rates[:, 1] * (1 - Q[:, 1]); r0 = rates[:, 0] * (1 - Q[:, 0])
    assert np.allclose((r1 - r0)[:, 0], 0.1, atol=1e-6) and np.allclose((r1 - r0)[:, 1], 0.0, atol=1e-6) and np.allclose((r1 - r0)[:, 2], -0.1, atol=1e-6)
    assert (Q >= 0).all() and (Q <= 1).all()
    assert not (Q[:, 0, 0] > 0).any() and not (Q[:, 1, 2] > 0).any()       # only the over-observed class is thinned


def test_site_augment_with_zero_core_equals_per_site_equalisation():
    d = 6; X, y, site, rng = _sites(gaps=[[0.3] * d, [-0.3] * d, [0.3] * d], d=d)
    sc = M.habit_screen(X, y, site, 3); Q = M.site_drop_probs(sc["rates"], np.ones(d, bool), np.zeros(d))
    Xk = M.apply_drop(X, M.site_class_drop(X, y, site, rng, Q))
    for s in range(3):
        r1, r0 = M.class_rates(Xk[site == s], y[site == s]); assert np.abs(r1 - r0).max() < 0.04


def test_scenario_gaps_structure():
    from src.training.multisite import scenario_gaps, assign_sites
    rng = np.random.default_rng(0); sr = np.random.default_rng(1); d = 16
    G, Gt, sh = scenario_gaps("MH3", d, 3, rng, sr)
    stable = ~sh
    assert (G[:, stable] == 0.3).all() and (Gt[stable] == 0.3).all()
    assert all(len(set(np.sign(G[:, j]))) == 2 for j in np.nonzero(sh)[0]) and (np.sign(Gt[sh]) == -np.sign(G[:, sh].sum(0))).all()
    G6, Gt6, sh6 = scenario_gaps("MH6", d, 3, np.random.default_rng(0), np.random.default_rng(1))
    assert sh6.sum() == 2 and (G6 != 0).any(0).sum() == 4                 # two stable + two habit variables carry a gap
    y = (np.random.default_rng(2).random(300) < 0.3).astype(int); site = assign_sites(y, 3, np.random.default_rng(3))
    assert all(abs((site[y == c] == s).mean() - 1 / 3) < 0.05 for c in (0, 1) for s in range(3))
