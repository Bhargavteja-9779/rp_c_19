"""Missingness mechanisms: (a) the training-time augmentation family used by MRM and (b) the controlled shift
scenarios used to *inject* deployment-time missingness shift into fully observed benchmark tables.

All functions return a boolean array `drop` with the shape of X: True = this (observed) cell becomes missing.
Only observed cells can be dropped.  Nothing in the MRM family ever looks at the label y.
"""
from __future__ import annotations

import zlib

import numpy as np

MECHANISMS = ("mcar", "mar", "mnar", "block")


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def _calibrate_intercepts(score: np.ndarray, obs: np.ndarray, target: np.ndarray, iters: int = 22) -> np.ndarray:
    """Per-column intercept a_j so that mean_{observed i} sigmoid(a_j + score_ij) = target_j (bisection)."""
    d = score.shape[1]
    lo = np.full(d, -14.0, np.float32); hi = np.full(d, 14.0, np.float32)
    w = obs.astype(np.float32); cnt = np.maximum(w.sum(0), 1.0)
    for _ in range(iters):
        mid = (lo + hi) / 2
        rate = (_sigmoid(score + mid) * w).sum(0) / cnt
        too_high = rate > target
        hi = np.where(too_high, mid, hi); lo = np.where(too_high, lo, mid)
    return ((lo + hi) / 2).astype(np.float32)


def _zscore_cols(X: np.ndarray, obs: np.ndarray) -> np.ndarray:
    cnt = np.maximum(obs.sum(0), 1)
    mu = np.where(obs, X, 0.0).sum(0) / cnt
    var = (np.where(obs, X - mu, 0.0) ** 2).sum(0) / cnt
    z = (X - mu) / np.sqrt(var + 1e-8)
    return np.where(obs, z, 0.0).astype(np.float32)


def drop_mcar(X, obs, rng, rho: float, spread: float = 0.5):
    """Independent drops; per-column rate rho_j = rho * U(1-spread, 1+spread), clipped to [0, 0.95]."""
    d = X.shape[1]
    rj = np.clip(rho * rng.uniform(1 - spread, 1 + spread, d), 0, 0.95).astype(np.float32)
    return obs & (rng.random(X.shape, dtype=np.float32) < rj[None, :])


def drop_mar(X, obs, rng, rho: float, spread: float = 0.5, slope: float = 1.5):
    """Missing-at-random: drop probability depends on an *always-fairly-observed* driver column."""
    n, d = X.shape
    rates = obs.mean(0)
    cands = np.argsort(-rates)[: max(3, d // 8)]
    drv = int(rng.choice(cands))
    z = _zscore_cols(X, obs)[:, drv:drv + 1]                      # (n,1) driver value (0 when unobserved)
    beta = (rng.choice([-1.0, 1.0], d) * rng.uniform(0.5, 1.0, d) * slope).astype(np.float32)
    score = z * beta[None, :]
    rj = np.clip(rho * rng.uniform(1 - spread, 1 + spread, d), 0, 0.95).astype(np.float32)
    a = _calibrate_intercepts(score, obs, rj)
    return obs & (rng.random(X.shape, dtype=np.float32) < _sigmoid(score + a[None, :]))


def drop_mnar(X, obs, rng, rho: float, spread: float = 0.5, slope: float = 1.5):
    """Self-masking MNAR: the probability that a cell is dropped depends on its own (standardised) value."""
    n, d = X.shape
    z = _zscore_cols(X, obs)
    beta = (rng.choice([-1.0, 1.0], d) * rng.uniform(0.5, 1.0, d) * slope).astype(np.float32)
    score = z * beta[None, :]
    rj = np.clip(rho * rng.uniform(1 - spread, 1 + spread, d), 0, 0.95).astype(np.float32)
    a = _calibrate_intercepts(score, obs, rj)
    return obs & (rng.random(X.shape, dtype=np.float32) < _sigmoid(score + a[None, :]))


def drop_block(X, obs, rng, groups, frac_cols=(0.1, 0.35), frac_groups=(0.3, 1.0)):
    """Outage of a random column subset for a random fraction of groups (patients / rows): a measurement type that is
    simply not available for part of the population (e.g. a laboratory test not ordered on a unit)."""
    n, d = X.shape
    k = max(1, int(np.ceil(rng.uniform(*frac_cols) * d)))
    cols = rng.choice(d, size=k, replace=False)
    ug, inv = np.unique(groups, return_inverse=True)
    sel = rng.random(len(ug)) < rng.uniform(*frac_groups)
    rows = sel[inv]
    drop = np.zeros(X.shape, bool)
    drop[np.ix_(np.nonzero(rows)[0], cols)] = True
    return drop & obs


def sample_mechanism(rng, mixture: dict) -> str:
    kinds = list(mixture.keys()); p = np.array([mixture[k] for k in kinds], float)
    return str(rng.choice(kinds, p=p / p.sum()))


def stratified_kinds(rng, mixture: dict, K: int) -> list[str]:
    """Post-hoc variant (PREREGISTRATION A9): draw the K per-copy mechanisms WITHOUT replacement (up to the number of
    families in the mixture) so that a single model sees as many distinct mechanisms as K allows."""
    kinds = list(mixture.keys()); p = np.array([mixture[k] for k in kinds], float); p = p / p.sum()
    first = [str(k) for k in rng.choice(kinds, size=min(K, len(kinds)), replace=False, p=p)]
    return first + [sample_mechanism(rng, mixture) for _ in range(K - len(first))]


def mrm_drop(X, groups, rng, mixture: dict, rho_max: float = 0.5, return_kind: bool = False, kind: str | None = None):
    """One *mechanism-randomized* augmentation draw: pick a mechanism family from `mixture`, draw its overall
    rate rho ~ U(0, rho_max) and its parameters, and return the drop mask (label-agnostic)."""
    obs = ~np.isnan(X)
    if kind is None:
        kind = sample_mechanism(rng, mixture)
    rho = float(rng.uniform(0.0, rho_max))
    if kind == "mcar":
        drop = drop_mcar(X, obs, rng, rho)
    elif kind == "mar":
        drop = drop_mar(X, obs, rng, rho)
    elif kind == "mnar":
        drop = drop_mnar(X, obs, rng, rho)
    elif kind == "block":
        drop = drop_block(X, obs, rng, groups)
    else:
        raise ValueError(kind)
    return (drop, kind) if return_kind else drop


def apply_drop(X: np.ndarray, drop: np.ndarray) -> np.ndarray:
    Xn = X.copy()
    Xn[drop] = np.nan
    return Xn


# ---------------------------------------------------------------- injected deployment-shift scenarios (C-series)
def inject(X: np.ndarray, y: np.ndarray, groups: np.ndarray, rng, spec: dict) -> np.ndarray:
    """Inject missingness into a (fully observed) table according to *spec*; returns the new X with NaNs.

    spec["kind"]: 'none' | 'mcar' (rate) | 'mar' (rate) | 'informative' (p_miss_pos, p_miss_neg) | 'block' (frac_cols)
    """
    kind = spec["kind"]; obs = ~np.isnan(X)
    if kind == "none":
        drop = np.zeros(X.shape, bool)
    elif kind == "mcar":
        drop = obs & (rng.random(X.shape, dtype=np.float32) < spec["rate"])
    elif kind == "mar":
        drop = drop_mar(X, obs, rng, spec["rate"], spread=0.0)
    elif kind == "informative":
        p = np.where(y[:, None] == 1, spec["p_pos"], spec["p_neg"]).astype(np.float32)
        drop = obs & (rng.random(X.shape, dtype=np.float32) < p)
    elif kind == "block":
        d = X.shape[1]; k = max(1, int(np.ceil(spec["frac_cols"] * d)))
        cols = rng.choice(d, size=k, replace=False)
        drop = np.zeros(X.shape, bool); drop[:, cols] = True; drop &= obs
    elif kind == "informative_subset":                           # A13 SP3: class-conditional gap on a fixed subset of the variables, MCAR elsewhere
        d = X.shape[1]; k = max(1, int(np.ceil(spec["frac_cols"] * d)))
        cols = np.random.default_rng([zlib.crc32(spec["name"].encode()) % 100_000, d]).choice(d, size=k, replace=False)   # same subset for every split
        p = np.full(X.shape, spec["rate_other"], np.float32)
        p[:, cols] = np.where(y[:, None] == 1, spec["p_pos"], spec["p_neg"]).astype(np.float32)
        drop = obs & (rng.random(X.shape, dtype=np.float32) < p)
    elif kind == "covariate":                                    # A13 CV3: presence depends on a covariate score, not directly on the label
        Z = (X - np.nanmean(X, 0)) / (np.nanstd(X, 0) + 1e-9); Z = np.nan_to_num(Z)
        yc = y - y.mean(); sg = np.sign((Z * yc[:, None]).sum(0))
        sc = Z @ sg; u = np.argsort(np.argsort(sc)) / max(len(sc) - 1, 1)
        p = (spec["p_u0"] - (spec["p_u0"] - spec["p_u1"]) * u).astype(np.float32)[:, None]
        drop = obs & (rng.random(X.shape, dtype=np.float32) < p)
    elif kind == "rowgroup":                                     # A13 NC3: label-free row-level pattern (negative control)
        g = rng.random(len(X)) < 0.5
        p = np.where(g, spec["p_hi"], spec["p_lo"]).astype(np.float32)[:, None]
        drop = obs & (rng.random(X.shape, dtype=np.float32) < p)
    else:
        raise ValueError(kind)
    return apply_drop(X, drop)


def rate_matched_transplant(X: np.ndarray, rng, r_src: np.ndarray, r_tgt: np.ndarray) -> np.ndarray:
    """Label-free mask transplant used by the MTRS diagnostic: drop observed source cells independently with
    probability q_j = max(0, 1 - r_tgt_j / r_src_j) so that column observation rates match the (unlabelled) target."""
    q = np.where(r_src > 0, np.clip(1.0 - r_tgt / np.maximum(r_src, 1e-9), 0.0, 1.0), 0.0).astype(np.float32)
    drop = (~np.isnan(X)) & (rng.random(X.shape, dtype=np.float32) < q[None, :])
    return apply_drop(X, drop)


# ---------------------------------------------------------------- stage 2 (PREREGISTRATION A11): association removal
def class_rates(X: np.ndarray, y: np.ndarray):
    """Per-variable observed fraction in class 1 and class 0 (source labels).  Returns (r1, r0) or None when a class is absent."""
    pos = np.asarray(y) == 1
    if pos.all() or (~pos).all():
        return None
    obs = ~np.isnan(X)
    return obs[pos].mean(0).astype(np.float32), obs[~pos].mean(0).astype(np.float32)


def class_rate_equalise_drop(X: np.ndarray, y: np.ndarray, rng, rates=None) -> np.ndarray:
    """Drop mask that equalises the per-class observation rate of every variable (ARS / ABM, PREREGISTRATION A11).

    For variable j let h be the class that is observed more often (rate r_h) and l the other (rate r_l); every observed cell
    of a class-h row is dropped independently with probability q_j = 1 - r_l / r_h.  Rates come from *rates* (source training
    labels) when given, otherwise from (X, y) itself.  Uses source labels only, never target data; values are not changed.
    Only observed cells can be dropped; a no-op when a class is absent."""
    obs = ~np.isnan(X)
    rates = class_rates(X, y) if rates is None else rates
    if rates is None:
        return np.zeros(X.shape, bool)
    r1, r0 = rates
    pos = (np.asarray(y) == 1)[:, None]
    hi_is_pos = (r1 > r0)[None, :]
    r_hi = np.maximum(r1, r0); r_lo = np.minimum(r1, r0)
    q = np.where(r_hi > 0, 1.0 - r_lo / np.maximum(r_hi, 1e-9), 0.0).astype(np.float32)
    in_hi = np.where(hi_is_pos, pos, ~pos)                       # (n, d): row belongs to the more-often-observed class of variable j
    return obs & in_hi & (rng.random(X.shape, dtype=np.float32) < q[None, :])


def abm_drop(X: np.ndarray, y: np.ndarray, groups, rng, rho_max: float = 0.5, rates=None) -> np.ndarray:
    """One association-breaking augmentation draw: class-rate equalisation followed by an MCAR drop with rho ~ U(0, rho_max).
    Both steps use the same per-variable rate for both classes, so the per-class observation rates stay equal."""
    d1 = class_rate_equalise_drop(X, y, rng, rates)
    X1 = apply_drop(X, d1)
    d2 = mrm_drop(X1, groups, rng, {"mcar": 1.0}, rho_max)
    return d1 | d2


# ---------------------------------------------------------------- stage 4 (PREREGISTRATION A17): multi-site presence habits
def inject_gaps(X: np.ndarray, y: np.ndarray, rng, gap: np.ndarray, base: float = 0.25, lo: float = 0.02, hi: float = 0.9) -> np.ndarray:
    """Per-variable informative presence.  Variable j is dropped with probability base - gap_j/2 in class 1 and base + gap_j/2 in class 0,
    so the class-conditional observation gap r1 - r0 equals gap_j (before clipping).  gap has shape (d,)."""
    obs = ~np.isnan(X)
    p_pos = np.clip(base - gap / 2.0, lo, hi); p_neg = np.clip(base + gap / 2.0, lo, hi)
    p = np.where(np.asarray(y)[:, None] == 1, p_pos[None, :], p_neg[None, :]).astype(np.float32)
    return apply_drop(X, obs & (rng.random(X.shape, dtype=np.float32) < p))


def site_rate_table(X: np.ndarray, y: np.ndarray, site: np.ndarray, S: int):
    """Observed counts and class sizes per site: returns (k (S,2,d), n (S,2)); class index 1 = positive."""
    obs = ~np.isnan(X); y = np.asarray(y); site = np.asarray(site)
    k = np.zeros((S, 2, X.shape[1])); n = np.zeros((S, 2))
    for s in range(S):
        for c in (0, 1):
            m = (site == s) & (y == c); n[s, c] = m.sum()
            if m.any(): k[s, c] = obs[m].sum(0)
    return k, n


def habit_screen(X: np.ndarray, y: np.ndarray, site: np.ndarray, S: int, q: float = 0.05, z: float = 1.96, min_class: int = 10) -> dict:
    """Cross-site habit screen of A17.  For every variable: per-site class-conditional observation gaps g_sj, a Cochran Q test of their
    heterogeneity (inverse-variance weights), Benjamini-Hochberg at level q over variables, and for flagged variables the consensus core gamma_j
    (the gap every site agrees on with confidence z; 0 when the sites disagree in sign or any interval covers 0).
    Returns dict(flagged (d,), gamma (d,), p (d,), g (S,d), rates (S,2,d), usable (S,))."""
    from scipy import stats
    k, n = site_rate_table(X, y, site, S); d = X.shape[1]
    usable = (n >= min_class).all(1)
    rates = np.where(n[:, :, None] > 0, k / np.maximum(n[:, :, None], 1), 0.0)
    out = {"flagged": np.zeros(d, bool), "gamma": np.zeros(d), "p": np.ones(d), "g": rates[:, 1] - rates[:, 0], "rates": rates, "usable": usable}
    if usable.sum() < 2:
        return out
    ks, ns = k[usable], n[usable]
    rt = (ks + 1.0) / (ns[:, :, None] + 2.0)                                      # smoothed rates, used for the variance only
    var = (rt * (1 - rt) / (ns[:, :, None] + 2.0)).sum(1)                           # (S_u, d): Var(r1) + Var(r0)
    g = (ks[:, 1] / ns[:, 1][:, None]) - (ks[:, 0] / ns[:, 0][:, None])             # (S_u, d)
    w = 1.0 / var; ghat = (w * g).sum(0) / w.sum(0)
    Q = (w * (g - ghat) ** 2).sum(0)
    p = stats.chi2.sf(Q, usable.sum() - 1); out["p"] = p
    order = np.argsort(p); thr = q * (np.arange(1, d + 1) / d)
    below = p[order] <= thr
    if below.any():
        kmax = np.nonzero(below)[0].max(); out["flagged"][order[: kmax + 1]] = True
    se = np.sqrt(var); L = (g - z * se).min(0); U = (g + z * se).max(0)
    gam = np.where(L > 0, L, np.where(U < 0, U, 0.0))
    out["gamma"] = np.where(out["flagged"], gam, 0.0)
    return out


def site_drop_probs(rates: np.ndarray, flagged: np.ndarray, gamma: np.ndarray) -> np.ndarray:
    """Drop probabilities Q[s, c, j] that move the class-conditional gap of site s, variable j to gamma_j by dropping cells of ONE class only
    (A17).  g > gamma: reduce class 1 to r0 + gamma; g < gamma: reduce class 0 to r1 - gamma.  Unflagged variables: 0."""
    r1, r0 = rates[:, 1], rates[:, 0]; g = r1 - r0; S, d = g.shape
    Q = np.zeros((S, 2, d)); gam = np.broadcast_to(gamma[None, :], g.shape); fl = np.broadcast_to(flagged[None, :], g.shape)
    a = fl & (g > gam) & (r1 > 0); b = fl & (g < gam) & (r0 > 0)
    keep1 = np.clip((r0 + gam) / np.maximum(r1, 1e-9), 0.0, 1.0); keep0 = np.clip((r1 - gam) / np.maximum(r0, 1e-9), 0.0, 1.0)
    Q[:, 1] = np.where(a, 1.0 - keep1, 0.0); Q[:, 0] = np.where(b, 1.0 - keep0, 0.0)
    return Q.astype(np.float32)


def site_class_drop(X: np.ndarray, y: np.ndarray, site: np.ndarray, rng, Q: np.ndarray) -> np.ndarray:
    """Drop mask for one augmentation copy: every observed cell of a row of site s and class c in variable j is dropped with probability Q[s, c, j]."""
    obs = ~np.isnan(X)
    Qr = Q[np.asarray(site), (np.asarray(y) == 1).astype(int)]
    return obs & (rng.random(X.shape, dtype=np.float32) < Qr)


def site_augment_drop(X: np.ndarray, y: np.ndarray, groups, site: np.ndarray, rng, Q: np.ndarray, rho_max: float = 0.5) -> np.ndarray:
    """One CPM / per-site ABM augmentation draw: site- and class-specific drops (Q), then an MCAR drop with rho ~ U(0, rho_max) as in ABM."""
    d1 = site_class_drop(X, y, site, rng, Q)
    if rho_max <= 0:                                           # 'pure' variants (A19): class-conditional part only
        return d1
    d2 = mrm_drop(apply_drop(X, d1), groups, rng, {"mcar": 1.0}, rho_max)
    return d1 | d2
