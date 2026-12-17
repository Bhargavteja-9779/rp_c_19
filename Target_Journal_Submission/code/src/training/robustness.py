"""Robustness / generalisation / sensitivity experiments (RQ3-RQ5, Phases 15-16, 19).

R1  N1 severity sweep: extra missingness / lab-system outage / measurement noise applied to the *target hospital*
R2  N1 training-set size sweep
R3  Tuned-baseline check: 12-configuration random search (default + 11 random) selected on SOURCE validation AUROC only,
    for GB-native, GB-MCAR, GB-MRM on N2, a subset of N3 stations and a subset of C tasks
"""
from __future__ import annotations

import itertools
import zlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from ..data import tabular
from ..data.sepsis import load_sepsis_site
from ..evaluation.metrics import all_metrics
from ..models.methods import METHOD_SPECS, TrainContext, fit_method
from ..preprocessing.features import TabularBuilder, get_builder
from ..preprocessing.masking import inject
from ..utils import data_root, out_dir
from .core import local_cfg
from .runner_sepsis import neg_subsample, split_groups
from .store import ResultStore

R_METHODS = ["GB-native", "GB-presence", "GB-MCAR", "GB-MRM"]

PERTURBATIONS = ([("mcar", r) for r in (0.0, 0.1, 0.3, 0.5, 0.7)] + [("lab_outage", f) for f in (0.5, 1.0)] +
                 [("noise", s) for s in (0.1, 0.3)])


def perturb_target(T, kind, level, rng):
    X = T.X.copy(); obs = ~np.isnan(X)
    if kind == "mcar" and level > 0:
        X[obs & (rng.random(X.shape, dtype=np.float32) < level)] = np.nan
    elif kind == "lab_outage":
        names = list(T.var_names); lab = list(range(names.index("BaseExcess"), names.index("Platelets") + 1))   # 26 laboratory variables
        ug, inv = np.unique(T.groups, return_inverse=True); sel = (rng.random(len(ug)) < level)[inv]
        X[np.ix_(np.nonzero(sel)[0], lab)] = np.nan
    elif kind == "noise":
        sd = np.nanstd(X, axis=0); X = X + (rng.normal(size=X.shape) * sd * level).astype(np.float32); X[~obs] = np.nan
    return T.with_X(X)


def _sepsis_setup(cfg, src, tgt, seed, sites, feats, builder, train_frac=1.0):
    S, FS = sites[src], feats[src]; rng = np.random.default_rng(seed)
    tr, va, te = split_groups(S.groups, cfg["data"]["sepsis_split"], rng)
    if train_frac < 1.0:
        tr = tr[: max(20, int(len(tr) * train_frac))]
    r_tr = np.nonzero(np.isin(S.groups, tr))[0]; r_va = np.nonzero(np.isin(S.groups, va))[0]
    train_raw = S.take_rows(r_tr); sidx, w_row = neg_subsample(train_raw.y, cfg["data"]["neg_keep_prob"], rng)
    vsub, w_val = neg_subsample(S.y[r_va], cfg["data"]["neg_keep_prob"], rng)
    return TrainContext(train_raw=train_raw, val_feats=FS.take(r_va[vsub]), y_val=S.y[r_va][vsub], w_val=w_val,
                        builder=builder, sample_idx=sidx, w_row=w_row, seed=seed, cfg=cfg,
                        n_jobs=cfg["compute"]["n_jobs"], F_train=FS.take(r_tr), var_names=S.var_names)


def run_sepsis_robustness(cfg, log=print):
    root = data_root(cfg); odir = out_dir(cfg, "results")
    s1 = ResultStore(odir / "raw_results_N1_robust_severity.csv"); s2 = ResultStore(odir / "raw_results_N1_robust_trainsize.csv")
    sites = {s: load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays")) for s in "AB"}
    builder = get_builder(sites["A"]); feats = {s: builder.build(sites[s]) for s in "AB"}
    for src, tgt in (("A", "B"), ("B", "A")):
        T = sites[tgt]
        for seed in cfg["seeds"]:
            setting = f"{src}->{tgt}"
            # ---- R1: severity sweep ------------------------------------------------------------------------
            todo = [m for m in R_METHODS if any(not s1.has(f"{setting}|{k}@{l}", seed, m) for k, l in PERTURBATIONS)]
            if todo:
                ctx = _sepsis_setup(cfg, src, tgt, seed, sites, feats, builder)
                preds = {m: fit_method(m, ctx) for m in todo}
                for k, l in PERTURBATIONS:
                    Tp = perturb_target(T, k, l, np.random.default_rng(seed * 31 + int(l * 100) + len(k)))
                    Fp = builder.build(Tp)
                    for m in todo:
                        mx = all_metrics(T.y, preds[m].predict(Fp))
                        s1.add({"testbed": "N1", "setting": f"{setting}|{k}@{l}", "source": src, "target": tgt, "seed": seed, "method": m,
                                "perturbation": k, "level": l, **{f"{a}_cross": b for a, b in mx.items()}})
                log(f"[R1] {setting} seed {seed} done")
            # ---- R2: training size ---------------------------------------------------------------------------
            for frac in (0.05, 0.1, 0.25, 0.5):
                todo = [m for m in R_METHODS if not s2.has(f"{setting}|frac@{frac}", seed, m)]
                if not todo: continue
                ctx = _sepsis_setup(cfg, src, tgt, seed, sites, feats, builder, train_frac=frac)
                for m in todo:
                    mx = all_metrics(T.y, fit_method(m, ctx).predict(feats[tgt]))
                    s2.add({"testbed": "N1", "setting": f"{setting}|frac@{frac}", "source": src, "target": tgt, "seed": seed, "method": m,
                            "train_fraction": frac, **{f"{a}_cross": b for a, b in mx.items()}})
                log(f"[R2] {setting} seed {seed} frac {frac} done")


# ------------------------------------------------------------------------------------------------ R3 tuned baselines
def _grid(seed):
    rng = np.random.default_rng(seed + 777)
    out = [{}]                                                                 # default config always a candidate
    for _ in range(11):
        out.append({"num_leaves": int(rng.choice([7, 15, 31, 63])), "learning_rate": float(rng.choice([0.03, 0.05, 0.1])),
                    "min_child_samples": int(rng.choice([10, 20, 50, 100])), "feature_fraction": float(rng.choice([0.5, 0.8, 1.0])),
                    "lambda_l2": float(rng.choice([0.0, 1.0, 10.0]))})
    return out


def tune_and_eval(cfg, ctx, builder, F_in, in_raw, targets_F, targets_raw, val_raw_labels, F_val_full, methods=("GB-native", "GB-MCAR", "GB-MRM")):
    out = []
    for m in methods:
        best = None
        for ov in _grid(ctx.seed):
            ctx.lgb_override = ov or None
            pred = fit_method(m, ctx)
            a = all_metrics(val_raw_labels, pred.predict(F_val_full))["auroc"]
            if best is None or (np.nan_to_num(a, nan=-1) > best[0]): best = (a, pred, ov)
        ctx.lgb_override = None
        a, pred, ov = best
        mi = all_metrics(in_raw.y, pred.predict(F_in))
        for t, FT in targets_F.items():
            mx = all_metrics(targets_raw[t].y, pred.predict(FT))
            out.append({"method": m, "target": t, "auroc_cross": mx["auroc"], "auroc_in": mi["auroc"], "val_auroc": a, "chosen": str(ov)})
    return out


def _tuned_task(args):
    cfg, kind, payload, seed = args
    cfg = local_cfg(cfg, "C" if kind == "C" else "N2"); cfg["compute"]["fit_threads"] = 1
    builder = TabularBuilder(); root = data_root(cfg); rows = []
    def ctx_for(T, V):
        n = len(T)
        return TrainContext(train_raw=T, val_feats=builder.build(V), y_val=V.y, w_val=np.ones(len(V), np.float32), builder=builder,
                            sample_idx=np.arange(n), w_row=np.ones(n, np.float32), seed=seed, cfg=cfg, n_jobs=1,
                            F_train=builder.build(T), var_names=T.var_names)
    from .runner_tabular import _strat_split
    if kind == "N2":
        sites = tabular.load_heart(root); src = payload; S = sites[src]
        try: tr, va, te = _strat_split(S.y, (0.7, 0.1, 0.2), seed)
        except ValueError:
            rng = np.random.default_rng(seed); p = rng.permutation(len(S)); tr, va, te = p[:int(.7*len(S))], p[int(.7*len(S)):int(.8*len(S))], p[int(.8*len(S)):]
        T, V, E = S.take_rows(tr), S.take_rows(va), S.take_rows(te)
        targets = {t: sites[t] for t in sites if t != src}
        ctx = ctx_for(T, V)
        for r in tune_and_eval(cfg, ctx, builder, builder.build(E), E, {t: builder.build(r) for t, r in targets.items()}, targets, V.y, builder.build(V)):
            rows.append({**r, "testbed": "N2", "setting": f"{src}->{r['target']}", "seed": seed})
    elif kind == "N3":
        air = tabular.load_air(root, cfg); names = sorted(air)[:4]; src = payload
        sp = {s: tabular.split_air(air[s], cfg) for s in names}; T, V, E = sp[src]
        targets = {t: sp[t][2] for t in names if t != src}; ctx = ctx_for(T, V)
        for r in tune_and_eval(cfg, ctx, builder, builder.build(E), E, {t: builder.build(r) for t, r in targets.items()}, targets, V.y, builder.build(V)):
            rows.append({**r, "testbed": "N3", "setting": f"{src}->{r['target']}", "seed": seed})
    else:
        rec = payload; raw = tabular.load_openml(root, rec, cfg["data"]["controlled"]["max_rows"])
        tr, va, te = _strat_split(raw.y, cfg["data"]["tabular_split"], seed)
        for sc_name, sc in cfg["controlled_scenarios"].items():
            rng = np.random.default_rng([seed, rec["id"], zlib.crc32(sc_name.encode()) % 10_000])
            T, V, E = raw.take_rows(tr), raw.take_rows(va), raw.take_rows(te)
            Ti = T.with_X(inject(T.X, T.y, T.groups, rng, sc["train"])); Vi = V.with_X(inject(V.X, V.y, V.groups, rng, sc["train"]))
            Ein = E.with_X(inject(E.X, E.y, E.groups, rng, sc["train"])); Ext = E.with_X(inject(E.X, E.y, E.groups, rng, sc["test"]))
            ctx = ctx_for(Ti, Vi)
            for r in tune_and_eval(cfg, ctx, builder, builder.build(Ein), Ein, {"shift": builder.build(Ext)}, {"shift": Ext}, Vi.y, builder.build(Vi)):
                rows.append({**r, "testbed": "C", "setting": f"{rec['name']}|{sc_name}", "seed": seed, "dataset": rec["name"], "scenario": sc_name})
    return rows


def run_tuned(cfg, log=print):
    root = data_root(cfg); store = ResultStore(out_dir(cfg, "results") / "raw_results_tuned.csv")
    recs = tabular.select_openml_tasks(root, cfg)[:4]
    jobs = [(cfg, "N2", s, seed) for s in ("cleveland", "hungary", "switzerland", "va") for seed in cfg["seeds"]]
    jobs += [(cfg, "N3", s, seed) for s in ("Aotizhongxin", "Changping", "Dingling", "Dongsi") for seed in cfg["seeds"]]
    jobs += [(cfg, "C", r, seed) for r in recs for seed in cfg["seeds"]]
    with ProcessPoolExecutor(cfg["compute"]["proc_pool"], mp_context=mp.get_context("spawn")) as ex:
        futs = {ex.submit(_tuned_task, j): j for j in jobs}
        for f in as_completed(futs):
            for r in f.result():
                if not store.has(r["setting"], r["seed"], r["method"]):
                    store.add(r)
            log(f"[R3] done {futs[f][1]} {futs[f][2] if futs[f][1] != 'C' else futs[f][2]['name']} seed {futs[f][3]}")
    return store.path


def run_robustness(cfg, log=print):
    log("== R1/R2 sepsis robustness"); run_sepsis_robustness(cfg, log)
    log("== R3 tuned baselines"); run_tuned(cfg, log)
