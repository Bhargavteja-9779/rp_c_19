"""Generic runner for tabular (i.i.d.-row) testbeds: N2 heart, N3 air quality and the controlled C-series."""
from __future__ import annotations

import copy
import time

import numpy as np

from ..evaluation.metrics import all_metrics
from ..models.methods import METHOD_SPECS, TrainContext, fit_method
from ..preprocessing.features import TabularBuilder
from ..preprocessing.masking import apply_drop, class_rate_equalise_drop, class_rates, rate_matched_transplant
from .arsnull import ars_null_stats, ars_variant_stats
from .store import ResultStore


def run_source(cfg, methods, testbed, src_name, seed, train_raw, val_raw, in_raw, targets: dict, setting_fn,
               store: ResultStore | None, log=print, extra: dict | None = None, collect: list | None = None, ars: bool = False,
               ars_null: int = 0, null_methods=("GB-native",), ars_variants: bool = False):
    """Train every method on one source (train/val) and evaluate on the in-site test set and on each target.

    targets: {target_name: RawTable (labels present but used only for evaluation)}.  Rows are appended to *store*
    (or to *collect* when running inside a worker process).  Methods that use target information (GB-IW) are re-fit per
    target; all others are fit once and evaluated on every target.
    """
    builder = TabularBuilder(); extra = extra or {}
    todo = [m for m in methods if any(not (store.has(setting_fn(t), seed, m) if store else False) for t in targets)]
    if not todo:
        return
    F_train, F_val, F_in = builder.build(train_raw), builder.build(val_raw), builder.build(in_raw)
    FT = {t: builder.build(r) for t, r in targets.items()}
    n = len(train_raw)
    r_src = train_raw.observed_rate()
    trans = {}
    for t, r in targets.items():
        rng = np.random.default_rng(seed + 101)
        trans[t] = [builder.build(val_raw, rate_matched_transplant(val_raw.X, rng, r_src, r.observed_rate()))
                    for _ in range(cfg["mtrs"]["draws"])]
    ars_sets = []
    if ars:                                                  # stage 2 (A11): association-removal stress test; source labels only, no target data
        arng = np.random.default_rng(seed + 202); rates = class_rates(train_raw.X, train_raw.y)
        ars_sets = [builder.build(val_raw, apply_drop(val_raw.X, class_rate_equalise_drop(val_raw.X, val_raw.y, arng, rates)))
                    for _ in range(cfg["mtrs"]["draws"])]
    base = dict(train_raw=train_raw, val_feats=F_val, y_val=val_raw.y, w_val=np.ones(len(val_raw), np.float32),
                builder=builder, sample_idx=np.arange(n), w_row=np.ones(n, np.float32), seed=seed, cfg=cfg,
                n_jobs=cfg["compute"].get("fit_threads", cfg["compute"]["n_jobs"]), F_train=F_train,
                var_names=train_raw.var_names)

    null_cache: dict = {}

    def emit(m, t, pred, mi, a_val):
        mx = all_metrics(targets[t].y, pred.predict(FT[t]))
        a_tr = np.nanmean([all_metrics(val_raw.y, pred.predict(Ft))["auroc"] for Ft in trans[t]])
        deg = mi["auroc"] - mx["auroc"]
        row = {"testbed": testbed, "setting": setting_fn(t), "source": src_name, "target": t, "seed": seed, "method": m,
               **{f"{k}_cross": v for k, v in mx.items()}, **{f"{k}_in": v for k, v in mi.items()},
               "auroc_val_full": a_val, "auroc_val_transplant": a_tr, "mtrs": a_val - a_tr, "degradation": deg,
               "fit_time_s": pred.meta["fit_time_s"], "n_trees": pred.meta.get("n_trees", ""),
               "n_params": pred.meta.get("n_params", ""), "n_train_rows": pred.meta["n_train_rows"], **extra}
        if ars_sets:
            a_eq = np.nanmean([all_metrics(val_raw.y, pred.predict(Fe))["auroc"] for Fe in ars_sets])
            row.update({"auroc_val_equalised": a_eq, "ars": a_val - a_eq, "exposure": max(a_val - a_tr, a_val - a_eq)})
            if ars_null and m in null_methods:               # stage 3 (A14): permutation-calibrated ARS, computed once per fitted model
                if m not in null_cache:
                    null_cache[m] = ars_null_stats(builder, pred, train_raw, val_raw, seed, cfg["mtrs"]["draws"], ars_null, a_val - a_eq, a_val)
                nl = null_cache[m]
                row.update(nl); row["exposure_excess"] = max(a_val - a_tr, nl["ars_excess"])
            if ars_variants and m in null_methods:           # stage 3 (A16, post hoc): ARS_rev and ARS^val
                if ("v", m) not in null_cache:
                    null_cache[("v", m)] = ars_variant_stats(builder, pred, train_raw, val_raw, seed, cfg["mtrs"]["draws"], a_val)
                vv = null_cache[("v", m)]
                row.update(vv); row["exposure_val"] = max(a_val - a_tr, vv["ars_val"]) if vv["ars_val"] == vv["ars_val"] else np.nan
        t0 = time.perf_counter(); pred.predict(F_in); dt = time.perf_counter() - t0
        row["latency_ms_per_1k"] = 1000 * dt / max(len(F_in), 1) * 1000 / 1000 * 1.0
        if store: store.add(row)
        if collect is not None: collect.append(row)
        return mx

    for m in todo:
        if METHOD_SPECS[m].get("iw"):
            for t in targets:
                ctx = TrainContext(target_presence=FT[t].presence, **base)
                pred = fit_method(m, ctx)
                mi = all_metrics(in_raw.y, pred.predict(F_in)); a_val = all_metrics(val_raw.y, pred.predict(F_val))["auroc"]
                emit(m, t, pred, mi, a_val)
        else:
            ctx = TrainContext(target_presence=None, **base)
            pred = fit_method(m, ctx)
            mi = all_metrics(in_raw.y, pred.predict(F_in)); a_val = all_metrics(val_raw.y, pred.predict(F_val))["auroc"]
            for t in targets:
                emit(m, t, pred, mi, a_val)
    log(f"[{testbed}] {src_name} seed {seed}: {len(todo)} methods x {len(targets)} targets done")


def local_cfg(cfg, testbed: str):
    """Per-testbed model settings that depend only on data size (documented in PREREGISTRATION.md section 3)."""
    c = copy.deepcopy(cfg)
    if testbed in ("N2", "C"):
        c["models"]["lgb"]["min_child_samples"] = 20
    return c
