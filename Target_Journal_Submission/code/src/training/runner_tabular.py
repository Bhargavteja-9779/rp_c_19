"""N2 (heart disease, 4 hospitals), N3 (Beijing air quality, 12 stations), C-series (OpenML + injected shift)."""
from __future__ import annotations

import itertools
import zlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from sklearn.model_selection import train_test_split

from ..data import tabular
from ..preprocessing.masking import inject
from ..utils import data_root, out_dir
from .core import local_cfg, run_source
from .store import ResultStore


def _strat_split(y, fractions, seed):
    idx = np.arange(len(y))
    tr, rest = train_test_split(idx, train_size=fractions[0], stratify=y, random_state=seed)
    va, te = train_test_split(rest, train_size=fractions[1] / (fractions[1] + fractions[2]),
                              stratify=y[rest], random_state=seed + 1)
    return tr, va, te


def run_heart(cfg, methods, tag="main", log=print, ars=False, ars_null=0, ars_variants=False):
    cfg = local_cfg(cfg, "N2"); root = data_root(cfg); store = ResultStore(out_dir(cfg, "results") / f"raw_results_N2_{tag}.csv")
    sites = tabular.load_heart(root)
    for src, seed in itertools.product(sites, cfg["seeds"]):
        S = sites[src]
        try:
            tr, va, te = _strat_split(S.y, (0.7, 0.1, 0.2), seed)
        except ValueError:                                   # a class too small to stratify
            rng = np.random.default_rng(seed); p = rng.permutation(len(S)); tr, va, te = p[:int(.7*len(S))], p[int(.7*len(S)):int(.8*len(S))], p[int(.8*len(S)):]
        targets = {t: sites[t] for t in sites if t != src}
        run_source(cfg, methods, "N2", src, seed, S.take_rows(tr), S.take_rows(va), S.take_rows(te), targets,
                   lambda t, src=src: f"{src}->{t}", store, log, ars=ars, ars_null=ars_null, ars_variants=ars_variants)
    return store.path


def run_air(cfg, methods, tag="main", log=print, ars=False, ars_null=0, ars_variants=False):
    cfg = local_cfg(cfg, "N3"); root = data_root(cfg); store = ResultStore(out_dir(cfg, "results") / f"raw_results_N3_{tag}.csv")
    air = tabular.load_air(root, cfg); names = sorted(air)
    if cfg.get("air_pairs_max"):
        names = names[: cfg["air_pairs_max"]]
    splits = {s: tabular.split_air(air[s], cfg) for s in names}
    for src, seed in itertools.product(names, cfg["seeds"]):
        tr, va, te = splits[src]
        targets = {t: splits[t][2] for t in names if t != src}      # same calendar window as the in-site test set
        run_source(cfg, methods, "N3", src, seed, tr, va, te, targets, lambda t, src=src: f"{src}->{t}", store, log, ars=ars, ars_null=ars_null, ars_variants=ars_variants)
    return store.path


# ------------------------------------------------------------------------------------------------ controlled series
def _controlled_task(args):
    cfg, methods, rec, seed, ars, ars_null, ars_variants = args
    cfg = local_cfg(cfg, "C"); cfg["compute"]["fit_threads"] = 1
    root = data_root(cfg); raw = tabular.load_openml(root, rec, cfg["data"]["controlled"]["max_rows"])
    tr, va, te = _strat_split(raw.y, cfg["data"]["tabular_split"], seed)
    rows = []
    for sc_name, sc in cfg["controlled_scenarios"].items():
        rng = np.random.default_rng([seed, rec["id"], zlib.crc32(sc_name.encode()) % 10_000])
        T, V, E = raw.take_rows(tr), raw.take_rows(va), raw.take_rows(te)
        Ti = T.with_X(inject(T.X, T.y, T.groups, rng, sc["train"]))
        Vi = V.with_X(inject(V.X, V.y, V.groups, rng, sc["train"]))
        Ein = E.with_X(inject(E.X, E.y, E.groups, rng, sc["train"]))        # in-site: same mechanism as training
        Ext = E.with_X(inject(E.X, E.y, E.groups, rng, sc["test"]))         # deployment: shifted mechanism
        run_source(cfg, methods, "C", rec["name"], seed, Ti, Vi, Ein, {"shift": Ext}, lambda t, d=rec["name"], s=sc_name: f"{d}|{s}",
                   None, lambda *_: None, extra={"dataset": rec["name"], "scenario": sc_name}, collect=rows, ars=ars, ars_null=ars_null, ars_variants=ars_variants)
    return rows


def run_controlled(cfg, methods, tag="main", log=print, ars=False, ars_null=0, datasets=None, ars_variants=False):
    root = data_root(cfg); store = ResultStore(out_dir(cfg, "results") / f"raw_results_C_{tag}.csv")
    recs = tabular.select_openml_tasks(root, cfg)[: cfg["data"]["controlled"]["n_datasets"]]
    if datasets == "heldout":                       # stage 3 (A15): the eligible tasks that stages 1-2 never fitted
        recs = tabular.select_openml_tasks(root, cfg, held_out=True)
    jobs = [(cfg, methods, r, s, ars, ars_null, ars_variants) for r in recs for s in cfg["seeds"]
            if not all(store.has(f"{r['name']}|{sc}", s, m) for sc in cfg["controlled_scenarios"] for m in methods)]
    log(f"[C] {len(jobs)} (dataset, seed) jobs on {cfg['compute']['proc_pool']} processes")
    with ProcessPoolExecutor(cfg["compute"]["proc_pool"], mp_context=mp.get_context("spawn")) as ex:   # spawn: fork after OpenMP use deadlocks
        futs = {ex.submit(_controlled_task, j): j for j in jobs}
        for f in as_completed(futs):
            rows = f.result()
            for r in rows:
                if not store.has(r["setting"], r["seed"], r["method"]):      # a resumed (dataset, seed) job re-runs every method: never store a row twice
                    store.add(r)
            j = futs[f]; log(f"[C] done {j[2]['name']} seed {j[3]} ({len(rows)} rows)")
    return store.path
