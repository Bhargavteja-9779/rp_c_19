"""All learning methods compared in the study, behind one interface.

fit_method(spec, ctx) -> Predictor      Predictor.predict(Features) -> probabilities in [0, 1]

`spec` is a dict (see METHOD_SPECS).  `ctx` is a TrainContext holding the (pre-built, pre-subsampled) training data
for one (testbed, pair, seed) so that every method sees exactly the same rows.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from ..data.raw_table import RawTable
from ..preprocessing.features import Features
from ..preprocessing.masking import abm_drop, apply_drop, class_rates, mrm_drop, stratified_kinds
from ..utils import get_device

# --------------------------------------------------------------------------------------------- method registry
MRM_MIX = {"mcar": 0.4, "mar": 0.2, "mnar": 0.2, "block": 0.2}


def _mix_without(drop: str) -> dict:
    m = {k: v for k, v in MRM_MIX.items() if k != drop}
    s = sum(m.values()); return {k: v / s for k, v in m.items()}


METHOD_SPECS: dict[str, dict] = {
    "LR-imp":       {"family": "lr", "presence": True},
    "MLP-imp":      {"family": "mlp", "presence": True},
    "XGB-native":   {"family": "xgb"},
    "CatBoost-native": {"family": "cat"},
    "GB-native":    {"family": "lgb"},
    "GB-presence":  {"family": "lgb", "presence": True},
    "GB-impute":    {"family": "lgb", "impute": True},
    "GB-MCAR":      {"family": "lgb", "aug": {"K": 3, "mixture": {"mcar": 1.0}, "rho_max": 0.5}},
    "GB-IW":        {"family": "lgb", "iw": True},
    "GB-MRM":       {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5}},
    # ---- ablations / sensitivity of the proposed method (RQ4, RQ5)
    "MRM-noMAR":    {"family": "lgb", "aug": {"K": 3, "mixture": _mix_without("mar"), "rho_max": 0.5}},
    "MRM-noMNAR":   {"family": "lgb", "aug": {"K": 3, "mixture": _mix_without("mnar"), "rho_max": 0.5}},
    "MRM-noBlock":  {"family": "lgb", "aug": {"K": 3, "mixture": _mix_without("block"), "rho_max": 0.5}},
    "MRM-K1":       {"family": "lgb", "aug": {"K": 1, "mixture": MRM_MIX, "rho_max": 0.5}},
    "MRM-K6":       {"family": "lgb", "aug": {"K": 6, "mixture": MRM_MIX, "rho_max": 0.5}},
    "MRM-rho25":    {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.25}},
    "MRM-rho75":    {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.75}},
    "MRM-presence": {"family": "lgb", "presence": True, "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5}},
    "MRM-featlevel": {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5, "feature_level": True}},
    "MRM-dup":      {"family": "lgb", "aug": {"K": 3, "mixture": {"mcar": 1.0}, "rho_max": 0.0}},   # control: K stacked UNMASKED copies (same data volume, no masking)
    "MRM-strat":    {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5, "strat": True}},   # POST-HOC (A9): K mechanisms drawn without replacement
    # POST HOC (A10): early stopping on a *masked* validation set (unmasked rows + K masked copies drawn with the same mixture); i.i.d. tabular testbeds only
    "MRM-mval":     {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5}, "val_mask": True, "tabular_only": True},
    "MCAR-mval":    {"family": "lgb", "aug": {"K": 3, "mixture": {"mcar": 1.0}, "rho_max": 0.5}, "val_mask": True, "tabular_only": True},
    # STAGE 2 (A11): association-breaking masking = GB-MCAR copies that are first class-rate-equalised (source labels); '-pure' trains on the copies only
    "GB-ABM":       {"family": "lgb", "aug": {"K": 3, "mixture": {"mcar": 1.0}, "rho_max": 0.5, "abm": True}},
    "GB-ABM-pure":  {"family": "lgb", "aug": {"K": 3, "mixture": {"mcar": 1.0}, "rho_max": 0.5, "abm": True, "pure": True}},
    "MRM-wAug0.5":  {"family": "lgb", "aug": {"K": 3, "mixture": MRM_MIX, "rho_max": 0.5, "w_aug": 0.5}},
}


@dataclass
class TrainContext:
    train_raw: RawTable            # original training rows (full, sequences intact) -- needed for re-masking
    val_feats: Features            # features of the (unmasked) source validation rows, already row-subsampled
    y_val: np.ndarray
    w_val: np.ndarray
    builder: object
    sample_idx: np.ndarray         # rows of the training table used (row subsample, shared by all methods)
    w_row: np.ndarray              # sampling weights (1/p for sub-sampled negatives), aligned with sample_idx
    seed: int
    cfg: dict
    n_jobs: int = 4
    F_train: Features | None = None             # features of the full original training table
    target_presence: np.ndarray | None = None   # unlabelled TARGET presence features (GB-IW only)
    lgb_override: dict | None = None            # hyper-parameter override (tuned-baseline check only)
    var_names: list = field(default_factory=list)


class Predictor:
    def __init__(self, fn, meta: dict):
        self.fn, self.meta = fn, meta

    def predict(self, F: Features) -> np.ndarray:
        return self.fn(F)


# --------------------------------------------------------------------------------------------- helpers
def _stack_training(spec: dict, ctx: TrainContext):
    """Return (X_train, y, w) after optional MRM augmentation.  Features follow spec['presence']."""
    presence = bool(spec.get("presence"))
    idx, w0 = ctx.sample_idx, ctx.w_row
    Fo = ctx.F_train.take(idx)
    Xs = [Fo.matrix(presence)]; ys = [ctx.train_raw.y[idx]]; ws = [w0]
    aug = spec.get("aug")
    if aug:
        rng = np.random.default_rng(ctx.seed * 7919 + 13)
        pos = ctx.train_raw.y == 1
        abm_rates = class_rates(ctx.train_raw.X, ctx.train_raw.y) if aug.get("abm") else None
        kinds_k = stratified_kinds(rng, aug["mixture"], aug["K"]) if aug.get("strat") else [None] * aug["K"]
        for k in range(aug["K"]):
            if aug.get("feature_level"):
                # ablation: mask the *derived* value features instead of the raw measurement events
                Fk = Fo.take(np.arange(len(idx)))
                V = Fk.values.copy()
                nc = ctx.train_raw.d
                drop = mrm_drop(V[:, :nc], ctx.train_raw.groups[idx], rng, aug["mixture"], aug["rho_max"], kind=kinds_k[k])
                V[:, :nc][drop] = np.nan
                Fk = Features(V, Fk.presence, Fk.vnames, Fk.pnames)
                Xs.append(Fk.matrix(presence)); ys.append(ctx.train_raw.y[idx]); ws.append(w0 * aug.get("w_aug", 1.0))
                continue
            if aug.get("abm"):
                drop = abm_drop(ctx.train_raw.X, ctx.train_raw.y, ctx.train_raw.groups, rng, aug["rho_max"], abm_rates)
            else:
                drop = mrm_drop(ctx.train_raw.X, ctx.train_raw.groups, rng, aug["mixture"], aug["rho_max"], kind=kinds_k[k])
            Xk = apply_drop(ctx.train_raw.X, drop)
            Fk = ctx.builder.build(ctx.train_raw, Xk)
            # independent negative sub-sample per copy; all positives kept (same sampling weights as the original)
            p_neg = ctx.cfg["data"].get("neg_keep_prob", 1.0)
            if p_neg < 1.0:
                keep = pos | (rng.random(len(pos)) < p_neg)
                ik = np.nonzero(keep)[0]; wk = np.where(pos[ik], 1.0, 1.0 / p_neg)
            else:
                ik = np.arange(len(pos)); wk = np.ones(len(ik))
            Xs.append(Fk.take(ik).matrix(presence)); ys.append(ctx.train_raw.y[ik]); ws.append(wk * aug.get("w_aug", 1.0))
    if aug and aug.get("pure"):                      # stage-2 variant: equalised copies only, no original rows
        Xs, ys, ws = Xs[1:], ys[1:], ws[1:]
    return np.vstack(Xs).astype(np.float32), np.concatenate(ys), np.concatenate(ws).astype(np.float32)


def _median_fill(F: np.ndarray, med: np.ndarray) -> np.ndarray:
    out = F.copy(); r, c = np.nonzero(np.isnan(out)); out[r, c] = med[c]; return out


FALLBACK_ROUNDS = 150      # used only when the validation split contains a single class (tiny sites)


def _train_lgb(X, y, w, Xv, yv, wv, cfg, seed, n_jobs, override=None):
    import lightgbm as lgb
    p = dict(cfg["models"]["lgb"]); p.update(override or {}); n_est = p.pop("n_estimators"); es = p.pop("early_stopping_rounds")
    p.update(objective="binary", metric="auc", seed=seed, num_threads=n_jobs, verbose=-1, deterministic=True,
             force_row_wise=True)
    dtr = lgb.Dataset(X, y, weight=w, free_raw_data=True)
    if len(np.unique(yv)) < 2:
        return lgb.train(p, dtr, num_boost_round=min(n_est, FALLBACK_ROUNDS))
    dva = lgb.Dataset(Xv, yv, weight=wv, reference=dtr)
    booster = lgb.train(p, dtr, num_boost_round=n_est, valid_sets=[dva],
                        callbacks=[lgb.early_stopping(es, verbose=False)])
    return booster


def _masked_validation(spec: dict, ctx: TrainContext, presence: bool):
    """POST HOC (A10).  Validation set for early stopping = the unmasked source validation rows plus K copies whose value block is masked with the same
    mixture as the training augmentation (separate RNG stream, no label, no target data).  Only valid where the value block is the raw table (i.i.d. tabular data)."""
    aug = spec["aug"]; vf = ctx.val_feats; n = vf.values.shape[0]; nc = ctx.train_raw.d
    assert len(np.unique(ctx.train_raw.groups)) == len(ctx.train_raw.groups), "masked validation is defined for i.i.d. tabular data only"
    rng = np.random.default_rng(ctx.seed * 104729 + 31)
    Xs, ys, ws = [vf.matrix(presence)], [ctx.y_val], [ctx.w_val]
    for _ in range(aug["K"]):
        V = vf.values.copy(); drop = mrm_drop(V[:, :nc], np.arange(n), rng, aug["mixture"], aug["rho_max"]); V[:, :nc][drop] = np.nan
        Xs.append(Features(V, vf.presence, vf.vnames, vf.pnames).matrix(presence)); ys.append(ctx.y_val); ws.append(ctx.w_val)
    return np.vstack(Xs).astype(np.float32), np.concatenate(ys), np.concatenate(ws).astype(np.float32)


# --------------------------------------------------------------------------------------------- main entry
def fit_method(name: str, ctx: TrainContext) -> Predictor:
    spec = METHOD_SPECS[name]; fam = spec["family"]; cfg = ctx.cfg
    t0 = time.perf_counter()
    presence = bool(spec.get("presence"))
    Xv = ctx.val_feats.matrix(presence); yv, wv = ctx.y_val, ctx.w_val

    if fam == "lgb":
        X, y, w = _stack_training(spec, ctx)
        Xtr, Xva = X, Xv
        if spec.get("val_mask"):
            Xva, yv, wv = _masked_validation(spec, ctx, presence); Xv = Xva
        med = None
        if spec.get("impute"):
            med = np.nanmedian(X, axis=0); med = np.where(np.isnan(med), 0.0, med)
            Xtr, Xva = _median_fill(X, med), _median_fill(Xv, med)
        if spec.get("iw") and ctx.target_presence is not None:
            w = w * _importance_weights(ctx, X.shape[0], presence)
        booster = _train_lgb(Xtr, y, w, Xva, yv, wv, cfg, ctx.seed, ctx.n_jobs, ctx.lgb_override)
        fit_time = time.perf_counter() - t0
        def fn(F, booster=booster, presence=presence, med=med):
            M = F.matrix(presence)
            if med is not None: M = _median_fill(M, med)
            return booster.predict(M, num_threads=1)
        return Predictor(fn, {"fit_time_s": fit_time, "n_trees": booster.num_trees(), "n_train_rows": int(X.shape[0]),
                              "best_iter": booster.best_iteration})

    if fam == "xgb":
        import xgboost as xgb
        X, y, w = _stack_training(spec, ctx)
        p = dict(cfg["models"]["xgb"]); n_est = p.pop("n_estimators"); es = p.pop("early_stopping_rounds")
        if len(np.unique(yv)) < 2:
            m = xgb.XGBClassifier(n_estimators=min(n_est, FALLBACK_ROUNDS), tree_method="hist", random_state=ctx.seed,
                                  n_jobs=ctx.n_jobs, **p)
            m.fit(X, y, sample_weight=w, verbose=False); n_tr = min(n_est, FALLBACK_ROUNDS)
        else:
            m = xgb.XGBClassifier(n_estimators=n_est, early_stopping_rounds=es, eval_metric="auc", tree_method="hist",
                                  random_state=ctx.seed, n_jobs=ctx.n_jobs, **p)
            m.fit(X, y, sample_weight=w, eval_set=[(Xv, yv)], sample_weight_eval_set=[wv], verbose=False)
            n_tr = int(m.best_iteration + 1)
        fit_time = time.perf_counter() - t0
        return Predictor(lambda F, m=m: m.predict_proba(F.matrix(False))[:, 1],
                         {"fit_time_s": fit_time, "n_trees": n_tr, "n_train_rows": int(X.shape[0])})

    if fam == "cat":
        from catboost import CatBoostClassifier, Pool
        X, y, w = _stack_training(spec, ctx)
        p = dict(cfg["models"]["cat"])
        m = CatBoostClassifier(iterations=p["iterations"], learning_rate=p["learning_rate"], depth=p["depth"],
                               l2_leaf_reg=p["l2_leaf_reg"], eval_metric="AUC", random_seed=ctx.seed,
                               thread_count=ctx.n_jobs, verbose=False, od_type="Iter", od_wait=p["od_wait"],
                               nan_mode="Min")
        if len(np.unique(yv)) < 2:
            m.set_params(iterations=min(p["iterations"], FALLBACK_ROUNDS), od_type=None, od_wait=None)
            m.fit(Pool(X, y, weight=w))
        else:
            m.fit(Pool(X, y, weight=w), eval_set=Pool(Xv, yv, weight=wv), use_best_model=True)
        fit_time = time.perf_counter() - t0
        return Predictor(lambda F, m=m: m.predict_proba(F.matrix(False))[:, 1],
                         {"fit_time_s": fit_time, "n_trees": int(m.tree_count_), "n_train_rows": int(X.shape[0])})

    if fam in ("lr", "mlp"):
        X, y, w = _stack_training(spec, ctx)
        prep = _DensePrep().fit(X, ctx.F_train.vnames if False else None, n_values=ctx.val_feats.values.shape[1])
        Xd, Xvd = prep.transform(X), prep.transform(Xv)
        if fam == "lr":
            from sklearn.linear_model import LogisticRegression
            m = LogisticRegression(C=cfg["models"]["lr"]["C"], max_iter=cfg["models"]["lr"]["max_iter"])
            m.fit(Xd, y, sample_weight=w)
            fit_time = time.perf_counter() - t0
            return Predictor(lambda F, m=m, prep=prep: m.predict_proba(prep.transform(F.matrix(True)))[:, 1],
                             {"fit_time_s": fit_time, "n_params": int(m.coef_.size + 1), "n_train_rows": int(X.shape[0])})
        net, dev = _train_mlp(Xd, y, w, Xvd, yv, wv, cfg, ctx.seed)
        fit_time = time.perf_counter() - t0
        import torch
        def fn(F, net=net, prep=prep, dev=dev):
            net.eval(); out = []
            A = prep.transform(F.matrix(True))
            with torch.no_grad():
                for i in range(0, len(A), 65536):
                    out.append(torch.sigmoid(net(torch.from_numpy(A[i:i + 65536]).to(dev))).squeeze(1).cpu().numpy())
            return np.concatenate(out)
        return Predictor(fn, {"fit_time_s": fit_time, "n_params": int(sum(p.numel() for p in net.parameters())),
                              "n_train_rows": int(X.shape[0]), "device": dev})
    raise ValueError(fam)


# --------------------------------------------------------------------------------------------- importance weights
def _importance_weights(ctx: TrainContext, n_rows_total: int, presence: bool) -> np.ndarray:
    """DAMS-style weights on mask patterns: w(m) = p_T(m)/p_S(m) from a domain classifier trained on the PRESENCE
    features (indicators / time-since / counts) of source-train rows versus *unlabelled* target rows.  Uses target
    information (no labels); clipped to [0.05, 20] and normalised to mean 1 on the source rows."""
    import lightgbm as lgb
    Ps = ctx.F_train.take(ctx.sample_idx).presence
    Pt = ctx.target_presence
    rng = np.random.default_rng(ctx.seed)
    nt = min(len(Pt), 3 * len(Ps)); it = rng.choice(len(Pt), nt, replace=False)
    Xd = np.vstack([Ps, Pt[it]]); yd = np.r_[np.zeros(len(Ps)), np.ones(nt)]
    p = dict(objective="binary", num_leaves=15, learning_rate=0.1, min_child_samples=100, feature_fraction=0.8,
             seed=ctx.seed, num_threads=ctx.n_jobs, verbose=-1)
    clf = lgb.train(p, lgb.Dataset(Xd, yd), num_boost_round=60)
    ps = np.clip(clf.predict(Ps), 1e-4, 1 - 1e-4)
    ratio = ps / (1 - ps) * (len(Ps) / nt)                      # p_T(m)/p_S(m) (prior-corrected)
    ratio = np.clip(ratio, 0.05, 20.0); ratio = ratio / ratio.mean()
    out = np.ones(n_rows_total, np.float32); out[: len(Ps)] = ratio
    return out


# --------------------------------------------------------------------------------------------- dense (LR / MLP) prep
class _DensePrep:
    """median-impute + NaN-indicator + signed-log transform of the presence block + standardise."""
    def fit(self, X, _unused=None, n_values: int = 0):
        self.nv = n_values
        self.med = np.nanmedian(X, axis=0); self.med = np.where(np.isnan(self.med), 0.0, self.med)
        Z = self._raw(X)
        self.mu = Z.mean(0); sd = Z.std(0)
        self.sd = np.where(sd < 1e-3, 1.0, sd)           # (near-)constant source features carry no scale: never divide by ~0 (amendment A5)
        return self

    def _raw(self, X):
        nan = np.isnan(X)
        Xi = X.copy(); r, c = np.nonzero(nan); Xi[r, c] = self.med[c]
        Xi[:, self.nv:] = np.sign(Xi[:, self.nv:]) * np.log1p(np.abs(Xi[:, self.nv:]))
        flags = nan[:, : self.nv].astype(np.float32)
        return np.hstack([Xi, flags])

    def transform(self, X):
        return np.clip((self._raw(X) - self.mu) / self.sd, -10.0, 10.0).astype(np.float32)   # clip: standard guard against out-of-range target values (A5)


def _train_mlp(X, y, w, Xv, yv, wv, cfg, seed):
    import torch
    from torch import nn
    from sklearn.metrics import roc_auc_score
    dev = get_device()
    torch.set_num_threads(int(cfg["compute"].get("fit_threads", cfg["compute"]["n_jobs"])))     # avoid CPU oversubscription inside process pools
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed)
    h = cfg["models"]["mlp"]["hidden"]
    net = nn.Sequential(nn.Linear(X.shape[1], h), nn.ReLU(), nn.Dropout(0.1), nn.Linear(h, h), nn.ReLU(),
                        nn.Dropout(0.1), nn.Linear(h, 1)).to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=cfg["models"]["mlp"]["lr"], weight_decay=1e-4)
    Xt = torch.from_numpy(X).to(dev); yt = torch.from_numpy(y.astype(np.float32)).to(dev)
    wt = torch.from_numpy(w.astype(np.float32)).to(dev)
    Xvt = torch.from_numpy(Xv).to(dev)
    bs = cfg["models"]["mlp"]["batch_size"]; best, best_state, bad = -1, None, 0
    for ep in range(cfg["models"]["mlp"]["max_epochs"]):
        net.train(); perm = torch.randperm(len(Xt), generator=g)
        for i in range(0, len(Xt), bs):
            b = perm[i:i + bs].to(dev)
            loss = (nn.functional.binary_cross_entropy_with_logits(net(Xt[b]).squeeze(1), yt[b], reduction="none") * wt[b]).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            pv = torch.sigmoid(net(Xvt)).squeeze(1).cpu().numpy()
        auc = roc_auc_score(yv, pv, sample_weight=wv) if len(np.unique(yv)) > 1 else float(ep)   # no val signal: keep last epoch
        if auc > best + 1e-5:
            best, bad = auc, 0; best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= cfg["models"]["mlp"]["patience"]: break
    net.load_state_dict(best_state); net.eval()
    return net, dev
