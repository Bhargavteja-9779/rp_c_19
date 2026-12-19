"""Stage 4 (PREREGISTRATION A17): multi-source-site training with consensus-presence masking (CPM) and its comparators.

Testbeds: the injected multi-site series (C; scenarios MH0-MH5), natural leave-one-site-out on N2 (heart disease) and N3 (air quality).
Every method is LightGBM with native NaN handling on the pooled source rows (no presence features); CPM and the ABM variants add K masked copies."""
from __future__ import annotations

import itertools
import multiprocessing as mp
import time
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from ..data import icu2012, tabular
from ..data.raw_table import RawTable
from ..evaluation.metrics import all_metrics
from ..models.methods import _train_lgb
from ..preprocessing.features import TabularBuilder
from ..preprocessing.masking import (abm_drop, apply_drop, class_rates, habit_screen, inject_gaps, mrm_drop, site_augment_drop,
                                     site_drop_probs)
from ..utils import data_root, out_dir
from .core import local_cfg
from .runner_tabular import _strat_split
from .store import ResultStore

MS_METHODS = ["MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-CPM", "MS-oracle", "MS-CPM-pure", "MS-ABM-site-pure"]
NATURAL_METHODS = ["MS-native", "MS-MCAR", "MS-ABM", "MS-ABM-site", "MS-CPM"]


# ------------------------------------------------------------------------------------------------ scenarios
def scenario_gaps(name: str, d: int, S: int, rng, stable_rng, magnitude: float = 0.3, habit_magnitude: float | None = None):
    """Per-site gaps G (S, d), target gaps Gt (d,) and the set of variables whose gap differs between the source sites and the target (A17)."""
    hm = magnitude if habit_magnitude is None else habit_magnitude
    zero = np.zeros((S, d)); one = np.full((S, d), magnitude)
    if name == "MH0":
        return zero, np.zeros(d), np.zeros(d, bool)
    if name == "MH1":
        return one, np.full(d, magnitude), np.zeros(d, bool)
    if name == "MH4":
        return one, np.full(d, -magnitude), np.ones(d, bool)

    def habit_block(mag):
        sg = rng.choice([-1.0, 1.0], size=(S, d))
        for j in np.nonzero(np.abs(sg.sum(0)) == S)[0]:                      # every habit variable must have both signs among the sites
            sg[rng.integers(S), j] *= -1.0
        return mag * sg, -np.sign(sg.sum(0)) * mag
    if name == "MH2":
        G, Gt = habit_block(magnitude); return G, Gt, np.ones(d, bool)
    if name == "MH6":                                                          # A18: sparse mixed: d/8 stable and d/8 habit variables, the rest carries no gap
        k = max(2, d // 8); perm = stable_rng.permutation(d); stable = np.zeros(d, bool); habit = np.zeros(d, bool)
        stable[perm[:k]] = True; habit[perm[k:2 * k]] = True
        Gh, Gth = habit_block(magnitude)
        G = np.where(stable[None, :], magnitude, np.where(habit[None, :], Gh, 0.0)); Gt = np.where(stable, magnitude, np.where(habit, Gth, 0.0))
        return G, Gt, habit
    if name in ("MH3", "MH5"):
        mag = magnitude if name == "MH3" else (0.15 if habit_magnitude is None else hm)
        stable = np.zeros(d, bool); stable[stable_rng.permutation(d)[: d // 2]] = True
        G, Gt = habit_block(mag)
        G = np.where(stable[None, :], magnitude, G); Gt = np.where(stable, magnitude, Gt)
        return G, Gt, ~stable
    raise ValueError(name)


def assign_sites(y: np.ndarray, S: int, rng) -> np.ndarray:
    """Class-stratified round-robin assignment of rows to S sites."""
    site = np.zeros(len(y), int)
    for c in (0, 1):
        idx = np.nonzero(np.asarray(y) == c)[0]; idx = idx[rng.permutation(len(idx))]
        site[idx] = np.arange(len(idx)) % S
    return site


def concat_raw(parts: list[RawTable]) -> tuple[RawTable, np.ndarray]:
    X = np.vstack([p.X for p in parts]); y = np.concatenate([p.y for p in parts]); site = np.concatenate([np.full(len(p), i) for i, p in enumerate(parts)])
    st = None if parts[0].static is None else np.vstack([p.static for p in parts])
    return RawTable(X, y, np.arange(len(y), dtype=np.int64), st, None, parts[0].var_names, parts[0].static_names, False), site


# ------------------------------------------------------------------------------------------------ fitting
def _plan(method: str, T: RawTable, site: np.ndarray, S: int, cfg4: dict, true_shift: np.ndarray | None):
    """Per-fit masking plan: None (no association handling), or (Q, flagged, gamma, screen) for the site-wise methods."""
    sc = habit_screen(T.X, T.y, site, S, q=cfg4["bh_q"], z=cfg4["z"], min_class=cfg4["min_class"])
    d = T.X.shape[1]
    if method in ("MS-CPM", "MS-CPM-pure"):
        return site_drop_probs(sc["rates"], sc["flagged"], sc["gamma"]), sc["flagged"], sc["gamma"], sc
    if method in ("MS-ABM-site", "MS-ABM-site-pure"):
        fl = np.ones(d, bool); return site_drop_probs(sc["rates"], fl, np.zeros(d)), fl, np.zeros(d), sc
    if method == "MS-oracle":
        fl = np.zeros(d, bool) if true_shift is None else true_shift.copy()
        return site_drop_probs(sc["rates"], fl, np.zeros(d)), fl, np.zeros(d), sc
    return None


def fit_ms(method: str, T: RawTable, site: np.ndarray, V: RawTable, builder, cfg, seed: int, n_jobs: int, S: int, true_shift=None, screen_cache: dict | None = None):
    """Fit one stage-4 method; returns (predict_fn, meta)."""
    cfg4 = cfg["stage4"]; t0 = time.perf_counter()
    F = builder.build(T); Fv = builder.build(V)
    Xs = [F.matrix(False)]; ys = [T.y]
    meta = {"n_flagged": np.nan, "n_vars": T.X.shape[1]}
    if method != "MS-native":
        rng = np.random.default_rng(seed * 7919 + 13)
        plan = None
        if method in ("MS-CPM", "MS-ABM-site", "MS-oracle", "MS-CPM-pure", "MS-ABM-site-pure"):
            key = (method.replace("-pure", ""),)
            if screen_cache is not None and key in screen_cache:
                plan = screen_cache[key]
            else:
                plan = _plan(method.replace("-pure", ""), T, site, S, cfg4, true_shift)
                if screen_cache is not None: screen_cache[key] = plan
            meta["n_flagged"] = int(plan[1].sum()); meta["_flagged"] = plan[1]; meta["_p"] = plan[3]["p"]
        pooled = class_rates(T.X, T.y) if method == "MS-ABM" else None
        for _ in range(cfg4["K"]):
            if method == "MS-MCAR":
                drop = mrm_drop(T.X, T.groups, rng, {"mcar": 1.0}, cfg4["rho_max"])
            elif method == "MS-ABM":
                drop = abm_drop(T.X, T.y, T.groups, rng, cfg4["rho_max"], pooled)
            else:
                drop = site_augment_drop(T.X, T.y, T.groups, site, rng, plan[0], 0.0 if method.endswith("-pure") else cfg4["rho_max"])
            Xs.append(builder.build(T, apply_drop(T.X, drop)).matrix(False)); ys.append(T.y)
    X = np.vstack(Xs).astype(np.float32); y = np.concatenate(ys); w = np.ones(len(y), np.float32)
    booster = _train_lgb(X, y, w, Fv.matrix(False), V.y, np.ones(len(V), np.float32), cfg, seed, n_jobs)
    meta.update(fit_time_s=time.perf_counter() - t0, n_trees=booster.num_trees(), n_train_rows=int(X.shape[0]))
    return (lambda Fx, b=booster: b.predict(Fx.matrix(False), num_threads=1)), meta


def _evaluate(rows: list, base: dict, methods, T, site, V, builder, cfg, seed, S, in_raw, targets: dict, true_shift=None, true_habit=None):
    cache: dict = {}
    F_in = builder.build(in_raw); FT = {t: builder.build(r) for t, r in targets.items()}
    for m in methods:
        pred, meta = fit_ms(m, T, site, V, builder, cfg, seed, cfg["compute"].get("fit_threads", 1), S, true_shift, cache)
        a_in = all_metrics(in_raw.y, pred(F_in))["auroc"]
        for t, r in targets.items():
            row = {**base, "setting": base["setting_fn"](t), "target": t, "seed": seed, "method": m,
                   "auroc_cross": all_metrics(r.y, pred(FT[t]))["auroc"], "auroc_in": a_in,
                   "n_flagged": meta["n_flagged"], "n_vars": meta["n_vars"], "fit_time_s": meta["fit_time_s"], "n_trees": meta["n_trees"],
                   "n_train_rows": meta["n_train_rows"], "n_sites": S}
            row.pop("setting_fn")
            fl = meta.get("_flagged")
            if m.startswith("MS-CPM") and fl is not None:
                row["flagged_vars"] = "|".join(str(i) for i in np.nonzero(fl)[0])
                if base["testbed"] in ("N2", "N3", "N4"):
                    row["screen_p"] = "|".join(f"{v:.3g}" for v in meta["_p"])
            if m == "MS-CPM" and fl is not None and true_habit is not None:
                row["n_true_habit"] = int(true_habit.sum())
                row["habit_sensitivity"] = float(fl[true_habit].mean()) if true_habit.any() else np.nan
                row["habit_false_flag_share"] = float(fl[~true_habit].mean()) if (~true_habit).any() else np.nan
            rows.append(row)


# ------------------------------------------------------------------------------------------------ injected series
def _c_task(args):
    cfg, rec, seed, methods, done = args
    cfg = local_cfg(cfg, "C"); cfg["compute"]["fit_threads"] = 1; cfg4 = cfg["stage4"]; S = cfg4["n_sites"]
    raw = tabular.load_openml(data_root(cfg), rec, cfg["data"]["controlled"]["max_rows"])
    tr, va, te = _strat_split(raw.y, cfg["data"]["tabular_split"], seed)
    builder = TabularBuilder(); rows: list = []
    for sc in cfg4["scenarios"]:
        rng = np.random.default_rng([seed, rec["id"], zlib.crc32(sc.encode()) % 10_000, 17])
        stable_rng = np.random.default_rng([rec["id"], 4242])
        T0, V0, E0 = raw.take_rows(tr), raw.take_rows(va), raw.take_rows(te); d = raw.d
        G, Gt, shift = scenario_gaps(sc, d, S, rng, stable_rng, cfg4["magnitude"], cfg4.get("habit_magnitude", {}).get(sc))
        true_habit = shift if sc in ("MH3", "MH5", "MH6") else (np.ones(d, bool) if sc == "MH2" else np.zeros(d, bool))
        parts = {}
        for nm, R in (("T", T0), ("V", V0), ("E", E0)):
            site = assign_sites(R.y, S, rng); Xn = R.X.copy()
            for s in range(S):
                m = site == s; Xn[m] = inject_gaps(R.X[m], R.y[m], rng, G[s], cfg4["base_rate"])
            parts[nm] = (R.with_X(Xn), site)
        (T, siteT), (V, _), (Ein, _) = parts["T"], parts["V"], parts["E"]
        Ext = E0.with_X(inject_gaps(E0.X, E0.y, rng, Gt, cfg4["base_rate"]))
        base = {"testbed": "C", "dataset": rec["name"], "scenario": sc, "source": rec["name"],
                "setting_fn": (lambda t, d_=rec["name"], s_=sc: f"{d_}|{s_}")}
        meths = [m for m in methods if (m != "MS-oracle" or sc != "MH0") and (f"{rec['name']}|{sc}", str(seed), m) not in done]
        if not meths: continue
        _evaluate(rows, base, meths, T, siteT, V, builder, cfg, seed, S, Ein, {"shift": Ext}, true_shift=shift, true_habit=true_habit)
    return rows


def run_injected(cfg, methods, tag: str, datasets: str = "dev", log=print):
    root = data_root(cfg); store = ResultStore(out_dir(cfg, "results") / f"raw_results_MS_C_{tag}.csv")
    recs = tabular.select_openml_tasks(root, cfg)[: cfg["data"]["controlled"]["n_datasets"]]
    if datasets == "heldout":
        recs = tabular.select_openml_tasks(root, cfg, held_out=True)
    scs = cfg["stage4"]["scenarios"]
    jobs = [(cfg, r, s, methods, set(store.done)) for r in recs for s in cfg["seeds"]
            if not all(store.has(f"{r['name']}|{sc}", s, m) for sc in scs for m in methods if not (m == "MS-oracle" and sc == "MH0"))]
    log(f"[MS-C {tag}] {len(jobs)} (dataset, seed) jobs on {cfg['compute']['proc_pool']} processes")
    with ProcessPoolExecutor(cfg["compute"]["proc_pool"], mp_context=mp.get_context("spawn")) as ex:
        futs = {ex.submit(_c_task, j): j for j in jobs}
        for f in as_completed(futs):
            rows = f.result()
            for r in rows:
                if not store.has(r["setting"], r["seed"], r["method"]): store.add(r)
            j = futs[f]; log(f"[MS-C {tag}] done {j[1]['name']} seed {j[2]} ({len(rows)} rows)")
    return store.path


# ------------------------------------------------------------------------------------------------ natural multi-site
def _heart_task(args):
    cfg, target, seed, methods = args
    cfg = local_cfg(cfg, "N2"); cfg["compute"]["fit_threads"] = 1; S_all = tabular.load_heart(data_root(cfg))
    srcs = [s for s in S_all if s != target]; parts_tr, parts_va, parts_te = [], [], []
    for s in srcs:
        R = S_all[s]
        try:
            tr, va, te = _strat_split(R.y, (0.7, 0.1, 0.2), seed)
        except ValueError:
            r = np.random.default_rng(seed).permutation(len(R)); tr, va, te = r[:int(.7 * len(R))], r[int(.7 * len(R)):int(.8 * len(R))], r[int(.8 * len(R)):]
        parts_tr.append(R.take_rows(tr)); parts_va.append(R.take_rows(va)); parts_te.append(R.take_rows(te))
    T, site = concat_raw(parts_tr); V, _ = concat_raw(parts_va); Ein, _ = concat_raw(parts_te)
    rows: list = []; base = {"testbed": "N2", "dataset": "heart", "scenario": "natural", "source": "+".join(srcs), "setting_fn": (lambda t: f"->{t}")}
    _evaluate(rows, base, methods, T, site, V, TabularBuilder(), cfg, seed, len(srcs), Ein, {target: S_all[target]})
    for r in rows: r["var_names"] = "|".join(T.var_names)
    return rows


def _air_task(args):
    cfg, target, seed, methods = args
    cfg = local_cfg(cfg, "N3"); cfg["compute"]["fit_threads"] = 1; cfg4 = cfg["stage4"]
    air = tabular.load_air(data_root(cfg), cfg); names = sorted(air); splits = {s: tabular.split_air(air[s], cfg) for s in names}
    others = [n for n in names if n != target]
    rng = np.random.default_rng([seed + 505, zlib.crc32(target.encode()) % 10_000])
    srcs = sorted(rng.choice(others, cfg4["n_air_sources"], replace=False).tolist())
    parts_tr, parts_va, parts_te = [], [], []
    for s in srcs:
        tr, va, te = splits[s]
        for lst, R, cap in ((parts_tr, tr, cfg4["air_cap_train"]), (parts_va, va, cfg4["air_cap_val"]), (parts_te, te, cfg4["air_cap_val"])):
            idx = np.sort(rng.choice(len(R), min(cap, len(R)), replace=False)); lst.append(R.take_rows(idx))
    T, site = concat_raw(parts_tr); V, _ = concat_raw(parts_va); Ein, _ = concat_raw(parts_te)
    rows: list = []; base = {"testbed": "N3", "dataset": "air", "scenario": "natural", "source": "+".join(srcs), "setting_fn": (lambda t: f"->{t}")}
    _evaluate(rows, base, methods, T, site, V, TabularBuilder(), cfg, seed, len(srcs), Ein, {target: splits[target][2]})
    for r in rows: r["var_names"] = "|".join(T.var_names)
    return rows


def _cap_rows(R: RawTable, cap) -> RawTable:
    """Quick mode only: a fixed, class-stratified sub-sample of at most `cap` rows."""
    if not cap or len(R) <= cap:
        return R
    from sklearn.model_selection import train_test_split
    keep, _ = train_test_split(np.arange(len(R)), train_size=int(cap), stratify=R.y, random_state=0)
    return R.take_rows(np.sort(keep))


def _icu_task(args):
    """N4 (PREREGISTRATION A21): PhysioNet/CinC 2012 ICU stays; sites = the four care-unit types; leave one unit type out as the target."""
    cfg, target, seed, methods = args
    cfg = local_cfg(cfg, "N4"); cfg["compute"]["fit_threads"] = 1; cap = cfg["stage4"].get("icu_cap")
    S_all = icu2012.load_icu(data_root(cfg)); srcs = [s for s in S_all if s != target]; parts_tr, parts_va, parts_te = [], [], []
    for s in srcs:
        R = _cap_rows(S_all[s], cap)
        tr, va, te = _strat_split(R.y, tuple(cfg["stage4"]["icu_split"]), seed)
        parts_tr.append(R.take_rows(tr)); parts_va.append(R.take_rows(va)); parts_te.append(R.take_rows(te))
    T, site = concat_raw(parts_tr); V, _ = concat_raw(parts_va); Ein, _ = concat_raw(parts_te)
    rows: list = []; base = {"testbed": "N4", "dataset": "icu2012", "scenario": "natural", "source": "+".join(srcs), "setting_fn": (lambda t: f"->{t}")}
    _evaluate(rows, base, methods, T, site, V, TabularBuilder(), cfg, seed, len(srcs), Ein, {target: _cap_rows(S_all[target], cap)})
    for r in rows: r["var_names"] = "|".join(T.var_names)
    return rows


def run_natural(cfg, methods, log=print):
    root = data_root(cfg); out = {}
    for tb, fn in (("N2", _heart_task), ("N3", _air_task), ("N4", _icu_task)):
        store = ResultStore(out_dir(cfg, "results") / f"raw_results_MS_{tb}.csv")
        names = list(tabular.load_heart(root)) if tb == "N2" else (sorted(tabular.load_air(root, cfg)) if tb == "N3" else list(icu2012.load_icu(root)))
        if tb == "N3" and cfg.get("air_pairs_max"):
            names = names[: cfg["air_pairs_max"]]
        jobs = [(cfg, t, s, [m for m in methods if not store.has(f"->{t}", s, m)]) for t in names for s in cfg["seeds"] if not all(store.has(f"->{t}", s, m) for m in methods)]
        log(f"[MS-{tb}] {len(jobs)} (target, seed) jobs")
        with ProcessPoolExecutor(cfg["compute"]["proc_pool"], mp_context=mp.get_context("spawn")) as ex:
            futs = {ex.submit(fn, j): j for j in jobs}
            for f in as_completed(futs):
                for r in f.result():
                    if not store.has(r["setting"], r["seed"], r["method"]): store.add(r)
                j = futs[f]; log(f"[MS-{tb}] done target {j[1]} seed {j[2]}")
        out[tb] = store.path
    return out
