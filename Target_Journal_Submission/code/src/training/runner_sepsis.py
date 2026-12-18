"""N1 testbed: PhysioNet/CinC 2019 sepsis, hospital system A <-> B."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from ..data.sepsis import load_sepsis_site
from ..evaluation.metrics import all_metrics
from ..models.methods import METHOD_SPECS, TrainContext, fit_method
from ..preprocessing.features import get_builder
from ..preprocessing.masking import apply_drop, class_rate_equalise_drop, class_rates, rate_matched_transplant
from ..utils import data_root, out_dir
from .arsnull import ars_null_stats, ars_variant_stats
from .store import ResultStore


def split_groups(groups, fractions, rng):
    ug = np.unique(groups); rng.shuffle(ug)
    n = len(ug); a = int(fractions[0] * n); b = a + int(fractions[1] * n)
    return ug[:a], ug[a:b], ug[b:]


def neg_subsample(y, p_neg, rng):
    pos = y == 1
    keep = pos | (rng.random(len(y)) < p_neg) if p_neg < 1 else np.ones(len(y), bool)
    idx = np.nonzero(keep)[0]
    w = np.where(pos[idx], 1.0, 1.0 / p_neg).astype(np.float32) if p_neg < 1 else np.ones(len(idx), np.float32)
    return idx, w


def latency_ms_per_1k(pred, F, n=20000):
    """NOTE: despite its name this returns SECONDS per 1,000 rows (1000*dt/(rows/1000)/1000 = dt*1000/rows).  The column name is kept so that the released raw CSVs
    stay valid; tables and figures convert to milliseconds for display."""
    sub = F.take(np.arange(min(n, len(F))))
    t = time.perf_counter(); pred.predict(sub); dt = time.perf_counter() - t
    return 1000.0 * dt / (len(sub) / 1000.0) / 1000.0


def run_sepsis(cfg: dict, methods: list[str], tag: str = "main", save_preds: bool = True, log=print, ars: bool = False,
               ars_null: int = 0, null_methods=("GB-native",), ars_variants: bool = False):
    methods = [m for m in methods if not METHOD_SPECS[m].get("tabular_only")]      # e.g. masked-validation variants (A10) are defined for i.i.d. tabular data only
    root = data_root(cfg); odir = out_dir(cfg, "results")
    store = ResultStore(odir / f"raw_results_N1_{tag}.csv")
    n_stays = cfg["data"].get("sepsis_n_stays")
    sites = {s: load_sepsis_site(root, s, n_stays=n_stays) for s in "AB"}
    builder = get_builder(sites["A"])
    feats = {s: builder.build(sites[s]) for s in "AB"}
    p_neg = cfg["data"]["neg_keep_prob"]; pdir = odir / ("preds_followup" if tag == "followup" else "preds"); pdir.mkdir(exist_ok=True)      # stage-2 predictions never overwrite stage-1 files
    for src, tgt in (("A", "B"), ("B", "A")):
        setting = f"{src}->{tgt}"
        S, T, FS, FT = sites[src], sites[tgt], feats[src], feats[tgt]
        for seed in cfg["seeds"]:
            todo = [m for m in methods if not store.has(setting, seed, m)]
            if not todo: continue
            rng = np.random.default_rng(seed)
            tr, va, te = split_groups(S.groups, cfg["data"]["sepsis_split"], rng)
            r_tr = np.nonzero(np.isin(S.groups, tr))[0]; r_va = np.nonzero(np.isin(S.groups, va))[0]
            r_te = np.nonzero(np.isin(S.groups, te))[0]
            train_raw = S.take_rows(r_tr); F_train = FS.take(r_tr)
            sidx, w_row = neg_subsample(train_raw.y, p_neg, rng)
            vsub, w_val = neg_subsample(S.y[r_va], p_neg, rng)
            val_feats = FS.take(r_va[vsub]); y_val = S.y[r_va][vsub]
            val_raw_full = S.take_rows(r_va); F_val_full = FS.take(r_va)
            F_in, y_in = FS.take(r_te), S.y[r_te]
            r_src, r_tgt = train_raw.observed_rate(), T.observed_rate()
            ctx = TrainContext(train_raw=train_raw, val_feats=val_feats, y_val=y_val, w_val=w_val, builder=builder,
                               sample_idx=sidx, w_row=w_row, seed=seed, cfg=cfg, n_jobs=cfg["compute"]["n_jobs"],
                               F_train=F_train, target_presence=FT.presence, var_names=S.var_names)
            # MTRS inputs: transplanted validation features (same draw for every method -> paired)
            trng = np.random.default_rng(seed + 101)
            transplanted = [builder.build(val_raw_full, rate_matched_transplant(val_raw_full.X, trng, r_src, r_tgt))
                            for _ in range(cfg["mtrs"]["draws"])]
            ars_sets = []
            if ars:                                       # stage 2 (A11): association-removal stress test on the labelled source validation stays
                arng = np.random.default_rng(seed + 202); rates = class_rates(train_raw.X, train_raw.y)
                ars_sets = [builder.build(val_raw_full, apply_drop(val_raw_full.X, class_rate_equalise_drop(val_raw_full.X, val_raw_full.y, arng, rates)))
                            for _ in range(cfg["mtrs"]["draws"])]
            log(f"[N1] {setting} seed {seed}: train rows {len(sidx):,} (of {len(r_tr):,}), val {len(vsub):,}, "
                f"in-site test {len(r_te):,}, cross-site {len(FT):,}")
            for m in todo:
                t0 = time.time()
                pred = fit_method(m, ctx)
                p_in = pred.predict(F_in); p_x = pred.predict(FT)
                mi, mx = all_metrics(y_in, p_in), all_metrics(T.y, p_x)
                a_val = all_metrics(val_raw_full.y, pred.predict(F_val_full))["auroc"]
                a_tr = np.nanmean([all_metrics(val_raw_full.y, pred.predict(Ft))["auroc"] for Ft in transplanted])
                row = {"testbed": "N1", "setting": setting, "seed": seed, "method": m,
                       **{f"{k}_cross": v for k, v in mx.items()}, **{f"{k}_in": v for k, v in mi.items()},
                       "auroc_val_full": a_val, "auroc_val_transplant": a_tr, "mtrs": a_val - a_tr,
                       "degradation": mi["auroc"] - mx["auroc"], "fit_time_s": pred.meta["fit_time_s"],
                       "latency_ms_per_1k": latency_ms_per_1k(pred, F_in), "n_trees": pred.meta.get("n_trees", ""),
                       "n_params": pred.meta.get("n_params", ""), "n_train_rows": pred.meta["n_train_rows"]}
                if ars_sets:
                    a_eq = np.nanmean([all_metrics(val_raw_full.y, pred.predict(Fe))["auroc"] for Fe in ars_sets])
                    row.update({"auroc_val_equalised": a_eq, "ars": a_val - a_eq, "exposure": max(a_val - a_tr, a_val - a_eq)})
                    if ars_null and m in null_methods:        # stage 3 (A14): permutation-calibrated ARS (one fitted model; lazily, after everything else)
                        tn = time.time()
                        nl = ars_null_stats(builder, pred, train_raw, val_raw_full, seed, cfg["mtrs"]["draws"], ars_null, a_val - a_eq, a_val)
                        row.update(nl); row["exposure_excess"] = max(a_val - a_tr, nl["ars_excess"])
                        log(f"    {m:16s} ARS null: mean {nl['ars_null_mean']:+.4f} sd {nl['ars_null_sd']:.4f} excess {nl['ars_excess']:+.4f} p {nl['ars_p']:.3f} (R={nl['ars_null_R']}, {time.time() - tn:.0f}s)")
                    if ars_variants and m in null_methods:    # stage 3 (A16, post hoc): ARS_rev and ARS^val
                        vv = ars_variant_stats(builder, pred, train_raw, val_raw_full, seed, cfg["mtrs"]["draws"], a_val)
                        row.update(vv); row["exposure_val"] = max(a_val - a_tr, vv["ars_val"]) if vv["ars_val"] == vv["ars_val"] else np.nan
                        log(f"    {m:16s} ARS_rev {vv['ars_rev']:+.4f}  ARS^val {vv['ars_val']:+.4f}")
                store.add(row)
                if save_preds:
                    np.savez_compressed(pdir / f"N1_{src}{tgt}_s{seed}_{m}.npz", p=p_x.astype(np.float32))
                log(f"    {m:16s} cross AUROC {mx['auroc']:.4f} | in-site {mi['auroc']:.4f} | fit {pred.meta['fit_time_s']:.0f}s "
                    f"| MTRS {a_val - a_tr:+.4f}" + (f" ARS {row['ars']:+.4f}" if ars_sets else "") + f" | wall {time.time() - t0:.0f}s")
            if save_preds:                                # labels/groups of the cross-site test set, once
                np.savez_compressed(pdir / f"N1_labels_{tgt}.npz", y=T.y.astype(np.int8), g=T.groups)
    return store.path
