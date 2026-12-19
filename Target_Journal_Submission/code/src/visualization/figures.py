"""All manuscript figures, generated from result files only (no hand-entered numbers)."""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.ticker
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from sklearn.metrics import roc_curve, precision_recall_curve

from ..utils import data_root, out_dir, PKG_ROOT
from . import style as S

BASE_ORDER = ["LR-imp", "MLP-imp", "XGB-native", "CatBoost-native", "GB-native", "GB-presence", "GB-impute", "GB-MCAR", "GB-IW", "GB-MRM"]


def _load(cfg):
    d = out_dir(cfg, "results")
    df = pd.read_csv(d / "raw_results.csv") if (d / "raw_results.csv").exists() else pd.DataFrame()
    st = json.load(open(d / "statistics.json")) if (d / "statistics.json").exists() else {}
    return df, st, d


def _fdir(cfg):
    p = out_dir(cfg, "figures"); return p


# ------------------------------------------------------------------------------------------------ Fig 1 workflow
def _box(ax, xy, w, h, text, fc="#f4f6f9", ec=S.INK2, fs=7.2, bold=False, tc=S.INK):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.008,rounding_size=0.012", fc=fc, ec=ec, lw=0.9))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", wrap=True)


def _arrow(ax, a, b, color=S.INK2):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, lw=1.0, color=color, shrinkA=1, shrinkB=1))


def fig_workflow(cfg, out):
    S.setup(); fig, ax = plt.subplots(figsize=(7.2, 4.1)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
    ax.text(0.01, 0.975, "a  Training: mechanism-randomised masking (MRM)", fontsize=8.5, fontweight="bold", va="top")
    _box(ax, (0.01, 0.68), 0.18, 0.21, "Raw measurement\nevents of the\nsource site\n(before feature\nconstruction)", fc="#eaf2fc", fs=6.6)
    mech = "mechanism drawn per copy:\nMCAR .4 | MAR .2 | MNAR-self .2 | block .2\nrate ρ ~ U(0, 0.5), label-agnostic"
    _box(ax, (0.22, 0.56), 0.31, 0.19, "K = 3 masked copies\n" + mech, fc="#fff3ea", fs=6.0)
    _box(ax, (0.24, 0.80), 0.27, 0.08, "original copy (unmasked)", fc="#f4f6f9")
    _box(ax, (0.56, 0.70), 0.16, 0.17, "Rebuild features\n(LOCF, hours-since,\ncounts, rolling\nstats) per copy", fc="#f4f6f9", fs=6.8)
    _box(ax, (0.78, 0.70), 0.21, 0.17, "One GBDT with\nnative NaN handling\n(trained on the\nstacked copies)", fc="#eaf2fc", bold=True)
    _arrow(ax, (0.18, 0.78), (0.24, 0.84)); _arrow(ax, (0.18, 0.76), (0.24, 0.69)); _arrow(ax, (0.51, 0.84), (0.56, 0.80)); _arrow(ax, (0.53, 0.66), (0.56, 0.74))
    _arrow(ax, (0.72, 0.785), (0.78, 0.785))
    ax.text(0.01, 0.52, "b  Diagnostic: rate-matched mask-transplant test (MTRS)", fontsize=8.5, fontweight="bold", va="top")
    _box(ax, (0.01, 0.30), 0.19, 0.15, "Labelled source\nvalidation data", fc="#eaf2fc")
    _box(ax, (0.01, 0.10), 0.19, 0.15, "Unlabelled target:\nobservation rate\nper variable r_tgt", fc="#f4f6f9")
    _box(ax, (0.25, 0.18), 0.31, 0.21, "Drop each observed source\ncell of variable j with\nprobability\nq_j = max(0, 1 − r_tgt,j / r_src,j)", fc="#fff3ea", fs=6.3)
    _box(ax, (0.61, 0.20), 0.15, 0.17, "Re-score with the\nfrozen model", fc="#f4f6f9")
    _box(ax, (0.80, 0.18), 0.19, 0.21, "MTRS =\nAUROC(validation) −\nAUROC(transplanted)", fc="#eaf2fc", bold=True, fs=6.2)
    _arrow(ax, (0.20, 0.375), (0.25, 0.33)); _arrow(ax, (0.20, 0.175), (0.25, 0.25)); _arrow(ax, (0.56, 0.285), (0.61, 0.285)); _arrow(ax, (0.76, 0.285), (0.80, 0.285))
    ax.text(0.5, 0.02, "Evaluated on: N1 sepsis hospital A↔B (natural shift) · N2 heart disease, 4 sites · N3 air quality, 12 stations (low-shift control) · C 12 OpenML tasks × 7 injected scenarios",
            ha="center", fontsize=6.6, color=S.INK2)
    S.save(fig, out / "fig01_workflow")


# ------------------------------------------------------------------------------------------------ Fig 2 N1 shift
def fig_n1_shift(cfg, out):
    from ..data.sepsis import load_sepsis_site
    S.setup(); root = data_root(cfg); sites = {s: load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays")) for s in "AB"}
    ra, rb = sites["A"].observed_rate(), sites["B"].observed_rate(); names = np.array(sites["A"].var_names)
    order = np.argsort(rb - ra); fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.0), gridspec_kw={"width_ratios": [1.5, 1]})
    ax = axes[0]; y = np.arange(len(names))
    ax.hlines(y, ra[order], rb[order], color=S.GRID, lw=2.0, zorder=1)
    ax.scatter(ra[order], y, s=22, color=S.BLUE, marker="o", label="Hospital A", zorder=3)
    ax.scatter(rb[order], y, s=22, color=S.ORANGE, marker="s", label="Hospital B", zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(names[order], fontsize=6.4); ax.set_xlabel("Fraction of ICU-hours with the variable measured")
    ax.legend(frameon=False, loc="center", bbox_to_anchor=(0.55, 0.45)); ax.grid(axis="y", visible=False); S.panel_label(ax, "a", dx=-0.28)
    ax = axes[1]
    prev = {s: float(sites[s].y.mean()) for s in "AB"}; nst = {s: len(np.unique(sites[s].groups)) for s in "AB"}
    ax.bar([0, 1], [prev["A"] * 100, prev["B"] * 100], color=[S.BLUE, S.ORANGE], width=0.55)
    for i, s in enumerate("AB"):
        ax.text(i, prev[s] * 100, f"{prev[s]*100:.2f}%\n{nst[s]:,} stays", ha="center", va="bottom", fontsize=7)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Hospital A", "Hospital B"]); ax.set_ylabel("Positive hours (%)"); ax.set_ylim(0, max(prev.values()) * 100 * 1.35)
    ax.grid(axis="x", visible=False); S.panel_label(ax, "b")
    fig.tight_layout(); S.save(fig, out / "fig02_n1_measurement_shift")


# ------------------------------------------------------------------------------------------------ Fig 3 main results
def _forest(ax, rec, label_p=True, xlabel="Mean ΔAUROC (GB-MRM − baseline)"):
    rec = rec.sort_values("mean_delta").reset_index(drop=True); y = np.arange(len(rec))
    ax.hlines(y, rec.mean_ci_lo, rec.mean_ci_hi, color=S.BLUE, lw=1.6); ax.scatter(rec.mean_delta, y, s=22, color=S.BLUE, zorder=3)
    ax.axvline(0, color=S.INK2, lw=0.9); ax.set_yticks(y)
    ax.set_yticklabels([f"{r.baseline}  (p$_H$ {'<0.001' if r.p_holm < 0.001 else '= %.3g' % r.p_holm})" for _, r in rec.iterrows()], fontsize=6.6)
    ax.set_xlabel(xlabel); ax.grid(axis="y", visible=False)


def fig_main_results(cfg, out):
    df, st, _ = _load(cfg); S.setup(); n1 = df[(df.testbed == "N1") & (df.kind == "main")]
    fig = plt.figure(figsize=(7.2, 9.0)); gs = fig.add_gridspec(3, 2, hspace=0.5, wspace=1.05)
    order = n1.groupby("method").auroc_cross.mean().sort_values().index.tolist()            # one common order for both directions
    axs = []
    for j, dr in enumerate(["A->B", "B->A"]):
        ax = fig.add_subplot(gs[0, j]); d = n1[n1.setting == dr]; axs.append(ax)
        for i, m in enumerate(order):
            c, mk, _ = S.sty(m); v = d[d.method == m].auroc_cross.to_numpy()
            ax.scatter(v, np.full(len(v), i), s=9, color=c, alpha=0.45, marker=mk, zorder=2)
            ax.scatter([v.mean()], [i], s=34 if m in S.FOCAL else 22, color=c, marker=mk, zorder=3, edgecolor="white", lw=0.6)
        ax.set_yticks(range(len(order))); ax.set_yticklabels(order, fontsize=6.8); ax.set_xlabel(f"Cross-site AUROC ({dr.replace('->', '→')}); small = seed, large = mean", fontsize=6.6)
        ax.grid(axis="y", visible=False); S.panel_label(ax, "ab"[j], dx=-0.95)
    # c : N1 paired stay-level bootstrap
    ax = fig.add_subplot(gs[1, 0]); cb = pd.DataFrame(st.get("n1_cluster_bootstrap", []))
    if len(cb):
        cb = cb[cb.baseline.isin(BASE_ORDER)]
        for k, (dr, col, off) in enumerate([("A->B", S.BLUE, -0.16), ("B->A", S.ORANGE, 0.16)]):
            r = cb[cb.direction == dr].set_index("baseline").reindex([m for m in order if m != "GB-MRM"]).dropna(subset=["delta_mean_over_seeds"])
            y = np.array([[m for m in order if m != "GB-MRM"].index(m) for m in r.index]) + off
            ax.hlines(y, r.ci_lo, r.ci_hi, color=col, lw=1.5); ax.scatter(r.delta_mean_over_seeds, y, s=20, color=col, zorder=3, marker="o" if k == 0 else "s", label=dr.replace("->", "→"))
        ax.axvline(0, color=S.INK2, lw=0.9); ax.set_yticks(range(len(order) - 1)); ax.set_yticklabels([m for m in order if m != "GB-MRM"], fontsize=6.8)
        ax.set_xlabel("N1 paired ΔAUROC (GB-MRM − baseline)\n95% stay-level bootstrap CI", fontsize=6.6); ax.legend(frameon=False, fontsize=6.6, loc="upper right"); ax.grid(axis="y", visible=False)
    S.panel_label(ax, "c", dx=-0.95)
    pt = st.get("paired_tests", {})
    for (r, c, tb, ttl, lab) in [(1, 1, "N2", "N2 heart disease (12 pairs)", "d"), (2, 0, "N3", "N3 air quality (132 pairs)", "e"), (2, 1, "C", "C series (84 dataset×scenario)", "f")]:
        ax = fig.add_subplot(gs[r, c]); rec = pd.DataFrame(pt.get(tb, []))
        if rec.empty: ax.axis("off"); continue
        _forest(ax, rec); ax.set_title(ttl, fontsize=7.4); S.panel_label(ax, lab, dx=-0.95)
    S.save(fig, out / "fig03_main_results")


# ------------------------------------------------------------------------------------------------ Fig 4 degradation
def fig_degradation(cfg, out):
    df, _, _ = _load(cfg); S.setup(); d = df[df.kind == "main"]
    tbs = [t for t in ["N1", "N2", "N3", "C"] if (d.testbed == t).any()]
    fig, axes = plt.subplots(1, len(tbs), figsize=(7.2, 3.3), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, tb in zip(axes, tbs):
        u = d[d.testbed == tb].groupby(["unit", "method"])["degradation"].mean().reset_index()
        g = u.groupby("method").degradation; mean, sd = g.mean(), g.std().fillna(0)
        order = [m for m in BASE_ORDER if m in mean.index]
        for i, m in enumerate(order):
            c, mk, _ = S.sty(m); ax.errorbar(mean[m], i, xerr=sd[m], fmt=mk, color=c, ms=5.5 if m in S.FOCAL else 4.5, capsize=2, lw=1.1)
        ax.axvline(0, color=S.INK2, lw=0.8); ax.set_yticks(range(len(order))); ax.set_yticklabels(order, fontsize=7); ax.grid(axis="y", visible=False)
        ax.set_title({"N1": "N1 sepsis", "N2": "N2 heart", "N3": "N3 air (control)", "C": "C injected"}[tb], fontsize=7.8)
        ax.set_xlabel("AUROC loss (in-site − cross-site)\nmean ± SD over units", fontsize=7)
    S.panel_label(axes[0], "a", dx=-0.9)
    fig.tight_layout(); S.save(fig, out / "fig04_degradation")


# ------------------------------------------------------------------------------------------------ Fig 5/6 N1 curves
def _n1_preds(d, src, tgt, seed, m):
    return np.load(d / "preds" / f"N1_{src}{tgt}_s{seed}_{m}.npz")["p"]


def fig_n1_curves(cfg, out):
    _, _, d = _load(cfg); S.setup(); seed = cfg["seeds"][0]
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.6))
    for r, (src, tgt) in enumerate([("A", "B"), ("B", "A")]):
        lab = np.load(d / "preds" / f"N1_labels_{tgt}.npz"); y = lab["y"]
        for m in S.FOCAL:
            p = _n1_preds(d, src, tgt, seed, m); c, mk, ls = S.sty(m)
            fpr, tpr, _ = roc_curve(y, p); sel = np.unique(np.linspace(0, len(fpr) - 1, 400).astype(int))
            axes[r, 0].plot(fpr[sel], tpr[sel], color=c, ls=ls, label=m)
            pr, rc, _ = precision_recall_curve(y, p); sel = np.unique(np.linspace(0, len(pr) - 1, 400).astype(int))
            axes[r, 1].plot(rc[sel], pr[sel], color=c, ls=ls, label=m)
        axes[r, 0].plot([0, 1], [0, 1], color=S.INK2, lw=0.7, ls=":")
        axes[r, 0].set_xlabel("False-positive rate"); axes[r, 0].set_ylabel(f"True-positive rate\n{src}→{tgt}")
        axes[r, 1].set_xlabel("Recall"); axes[r, 1].set_ylabel("Precision"); axes[r, 1].axhline(y.mean(), color=S.INK2, lw=0.7, ls=":")
    axes[0, 0].legend(frameon=False, loc="lower right"); S.panel_label(axes[0, 0], "a"); S.panel_label(axes[0, 1], "b")
    fig.tight_layout(); S.save(fig, out / "fig05_n1_roc_pr")


def fig_calibration(cfg, out):
    from ..evaluation.metrics import ece_equal_mass
    df, _, d = _load(cfg); S.setup(); seed = cfg["seeds"][0]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.3))
    for ax, (src, tgt) in zip(axes, [("A", "B"), ("B", "A")]):
        y = np.load(d / "preds" / f"N1_labels_{tgt}.npz")["y"]; lo = 1e-3; hi = 0.3
        ax.plot([lo, hi], [lo, hi], color=S.INK2, lw=0.8, ls=":")
        for m in ["GB-native", "GB-MRM"]:
            p = _n1_preds(d, src, tgt, seed, m); o = np.argsort(p); bins = np.array_split(o, 15)
            xp = np.array([p[b].mean() for b in bins]); yp = np.array([y[b].mean() for b in bins]); c, mk, ls = S.sty(m)
            ax.plot(xp, np.maximum(yp, 1e-4), color=c, marker=mk, ms=4, ls=ls, label=m)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Mean predicted risk (15 equal-mass bins)"); ax.set_ylabel("Observed positive fraction")
        ax.set_title(f"{src}→{tgt}", fontsize=8); ax.legend(frameon=False)
    S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b")
    fig.tight_layout(); S.save(fig, out / "fig06_n1_calibration")


# ------------------------------------------------------------------------------------------------ Fig 7 ablation
def fig_ablation(cfg, out):
    df, st, _ = _load(cfg); S.setup(); ab = st.get("ablation", {})
    if not ab: return
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.6), sharey=False)
    for ax, tb, ttl in zip(axes, ["N1", "N2", "C"], ["N1 sepsis (2 directions)", "N2 heart (12 pairs)", "C series (84 units)"]):
        if tb not in ab: ax.axis("off"); continue
        m = pd.Series(ab[tb]["mean_auroc_cross"]); ref = m.get("GB-MRM", np.nan); rows = []
        if tb == "N1":
            for k, v in m.items():
                if k != "GB-MRM": rows.append((k, v - ref, None, None))
        else:
            pv = pd.DataFrame(ab[tb].get("paired_vs_full", [])).set_index("baseline") if ab[tb].get("paired_vs_full") else pd.DataFrame()
            for k in m.index:
                if k == "GB-MRM": continue
                if k in pv.index: rows.append((k, -pv.loc[k, "mean_delta"], -pv.loc[k, "mean_ci_hi"], -pv.loc[k, "mean_ci_lo"]))
        rows.sort(key=lambda r: r[1]); y = np.arange(len(rows))
        for yi, (k, dlt, lo, hi) in zip(y, rows):
            c = S.BLUE if k.startswith("MRM-") else S.ORANGE
            if lo is not None: ax.hlines(yi, lo, hi, color=c, lw=1.5)
            ax.scatter([dlt], [yi], s=20, color=c, marker="o" if k.startswith("MRM-") else "s", zorder=3)
        ax.axvline(0, color=S.INK2, lw=0.9); ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=6.6)
        ax.xaxis.set_major_locator(plt.MaxNLocator(3)); ax.set_xlabel("ΔAUROC vs full GB-MRM"); ax.set_title(ttl, fontsize=7.6); ax.grid(axis="y", visible=False); S.panel_label(ax, "abc"[["N1", "N2", "C"].index(tb)], dx=-0.45)
    fig.tight_layout(); S.save(fig, out / "fig07_ablation")


# ------------------------------------------------------------------------------------------------ Fig 8 robustness
def _paired_vs_native(df, keys):
    """Mean and t-based 95% interval of (method - GB-native) over the paired (direction, seed) cells for each level."""
    from scipy import stats as _st
    w = df.pivot_table(index=keys + ["setting", "seed"], columns="method", values="auroc_cross").reset_index(); rows = []
    for lv, g in w.groupby(keys[0]):
        for m in S.FOCAL:
            if m == "GB-native" or m not in g: continue
            d = (g[m] - g["GB-native"]).dropna().to_numpy(); n = len(d)
            h = _st.t.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n) if n > 1 else 0.0
            rows.append((lv, m, d.mean(), h))
    return pd.DataFrame(rows, columns=["level", "method", "mean", "half"])


def fig_robustness(cfg, out):
    _, _, d = _load(cfg); S.setup()
    f1, f2 = d / "raw_results_N1_robust_severity.csv", d / "raw_results_N1_robust_trainsize.csv"
    if not f1.exists(): return
    r1 = pd.read_csv(f1); fig, axes = plt.subplots(2, 3, figsize=(7.4, 5.2)); fig.subplots_adjust(wspace=0.62, hspace=0.55)
    pert = [("mcar", "Extra random missingness\nat deployment (fraction)", axes[0, 0]), ("lab_outage", "Stays with laboratory\nfeed outage (fraction)", axes[0, 1]),
            ("noise", "Measurement noise\n(× variable SD)", axes[0, 2])]
    for kind, xl, ax in pert:
        x = r1[r1.perturbation == kind].rename(columns={"level": "lvl"})
        a = _paired_vs_native(x.rename(columns={"lvl": "level"}), ["level"])
        for m in [k for k in S.FOCAL if k != "GB-native"]:
            q = a[a.method == m]; c, mk, ls = S.sty(m)
            ax.errorbar(q["level"], q["mean"], yerr=q["half"], color=c, marker=mk, ls=ls, ms=4, capsize=1.5, lw=1.3, label=m)
        ax.axhline(0, color=S.INK2, lw=0.8); ax.set_xlabel(xl, fontsize=7); ax.set_ylabel("ΔAUROC vs GB-native", fontsize=7)
    axes[0, 0].legend(frameon=False, fontsize=6.2, loc="lower left"); [S.panel_label(a_, c, dx=-0.3) for a_, c in zip(axes[0], "abc")]
    if f2.exists():
        r2 = pd.read_csv(f2).rename(columns={"train_fraction": "level"}); a = _paired_vs_native(r2, ["level"]); ax = axes[1, 0]
        for m in [k for k in S.FOCAL if k != "GB-native"]:
            q = a[a.method == m]; c, mk, ls = S.sty(m); pos = q["level"].map({0.05: 0, 0.1: 1, 0.25: 2, 0.5: 3})
            ax.errorbar(pos, q["mean"], yerr=q["half"], color=c, marker=mk, ls=ls, ms=4, capsize=1.5, lw=1.3)
        ax.axhline(0, color=S.INK2, lw=0.8); ax.set_xticks(range(4)); ax.set_xticklabels(["5%", "10%", "25%", "50%"]); ax.set_xlabel("Source training stays used", fontsize=7); ax.set_ylabel("ΔAUROC vs GB-native", fontsize=7)
        ax = axes[1, 1]; g = r2[r2.method == "GB-native"].groupby(["setting", "level"]).auroc_cross.mean().reset_index()
        for (dr, col, mk) in [("A->B", S.BLUE, "o"), ("B->A", S.ORANGE, "s")]:
            q = g[g.setting.str.startswith(dr)]; ax.plot(q["level"].map({0.05: 0, 0.1: 1, 0.25: 2, 0.5: 3}), q["auroc_cross"], color=col, marker=mk, ms=4, lw=1.3, label=dr.replace("->", "→"))
        ax.set_xticks(range(4)); ax.set_xticklabels(["5%", "10%", "25%", "50%"]); ax.set_xlabel("Source training stays used", fontsize=7); ax.set_ylabel("GB-native cross-site AUROC", fontsize=7); ax.legend(frameon=False, fontsize=6.4)
        S.panel_label(axes[1, 0], "d", dx=-0.3); S.panel_label(axes[1, 1], "e", dx=-0.3)
    axes[1, 2].axis("off")
    S.save(fig, out / "fig08_robustness")


# ------------------------------------------------------------------------------------------------ Fig 9 efficiency
def fig_efficiency(cfg, out):
    df, _, _ = _load(cfg); S.setup(); d = df[(df.testbed == "N1") & (df.kind == "main")]
    g = d.groupby("method")[["fit_time_s", "latency_ms_per_1k", "n_trees"]].mean(); order = [m for m in BASE_ORDER if m in g.index]
    g["latency_ms_per_1k"] = g["latency_ms_per_1k"] * 1000.0      # stored column is SECONDS per 1,000 rows (historical name): convert to ms for display
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.1))
    for ax, col, xl in zip(axes, ["fit_time_s", "latency_ms_per_1k"], ["Training time (s)", "Inference latency (ms per 1,000 rows)"]):
        for i, m in enumerate(order):
            c, mk, _ = S.sty(m); ax.scatter(g.loc[m, col], i, color=c, marker=mk, s=28)
        ax.set_xscale("log"); ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1.0, 3.0), numticks=6)); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_yticks(range(len(order))); ax.set_yticklabels(order if col == "fit_time_s" else [], fontsize=7); ax.set_xlabel(xl); ax.grid(axis="y", visible=False)
    S.panel_label(axes[0], "a", dx=-0.5); S.panel_label(axes[1], "b", dx=-0.1)
    fig.tight_layout(); S.save(fig, out / "fig09_efficiency")


# ------------------------------------------------------------------------------------------------ Fig 10 critical difference
def _cd_panel(ax, fn, ttl):
    """Mean-rank dot plot (lower = better).  Hollow ring = within the Nemenyi critical difference of the best-ranked method."""
    ranks = pd.Series(fn["avg_ranks"]).sort_values(); cd = fn["nemenyi_cd_0.05"]; best = ranks.iloc[0]
    for i, (m, r) in enumerate(ranks.items()):
        c, mk, _ = S.sty(m); tie = (r - best) < cd
        ax.scatter([r], [i], s=40 if m in S.FOCAL else 26, color=c, marker=mk, zorder=3, edgecolor="white" if tie else c, lw=0.7)
        ax.text(r + 0.12, i, f"{r:.2f}", va="center", fontsize=6.2, color=S.INK2)
        ax.hlines(i, best, best + cd, color="#d9d9d9", lw=0.6, zorder=1) if i == 0 else None
    ax.axvspan(best, best + cd, color="#eeeeee", zorder=0)
    ax.set_yticks(range(len(ranks))); ax.set_yticklabels(ranks.index, fontsize=6.8); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Mean rank (lower = better); grey band = best rank + Nemenyi critical difference", fontsize=6.6)
    ax.set_title(f"{ttl}: N = {fn['N']} units, CD = {cd:.2f}", fontsize=7.2, loc="left")


def fig_cd(cfg, out):
    _, st, _ = _load(cfg); S.setup(); keys = [(k, t) for k, t in [("friedman_nemenyi_C", "C series"), ("friedman_nemenyi_N2", "N2 heart"), ("friedman_nemenyi_N3", "N3 air")] if k in st]
    if not keys: return
    fig, axes = plt.subplots(len(keys), 1, figsize=(5.4, 3.0 * len(keys)))
    for ax, (k, t) in zip(np.atleast_1d(axes), keys): _cd_panel(ax, st[k], t)
    for j, ax in enumerate(np.atleast_1d(axes)): S.panel_label(ax, "abc"[j], dx=-0.42)
    fig.tight_layout(h_pad=2.2); S.save(fig, out / "fig10_critical_difference")


# ------------------------------------------------------------------------------------------------ Fig 11 MTRS
def fig_mtrs(cfg, out):
    df, st, _ = _load(cfg); S.setup(); d = df[(df.kind == "main") & (df.method == "GB-native")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3))
    cols = {"N1": S.BLUE, "N2": S.ORANGE, "N3": S.AQUA, "C": S.YELLOW}; mks = {"N1": "o", "N2": "s", "N3": "^", "C": "D"}
    for ax, m in zip(axes, ["GB-native", "GB-MRM"]):
        dd = df[(df.kind == "main") & (df.method == m)]
        for tb in ["C", "N3", "N2", "N1"]:
            u = dd[dd.testbed == tb].groupby("unit")[["mtrs", "degradation"]].mean()
            if len(u): ax.scatter(u.mtrs, u.degradation, s=14 if tb != "N1" else 36, c=cols[tb], marker=mks[tb], alpha=0.75, label=tb, edgecolor="white", lw=0.4)
        diag = st.get("diagnostic_spearman", {}).get(f"pooled(N2+N3+C)|{m}")
        if diag and not np.isnan(diag.get("rho", np.nan)):
            ax.text(0.03, 0.97, f"pooled N2+N3+C: ρ = {diag['rho']:.2f}\n[{diag['lo']:.2f}, {diag['hi']:.2f}], n = {diag['n']}", transform=ax.transAxes, va="top", fontsize=6.8)
        ax.axhline(0, color=S.INK2, lw=0.7); ax.axvline(0, color=S.INK2, lw=0.7)
        ax.set_xlabel("MTRS (AUROC drop under mask transplant)"); ax.set_ylabel("Realised cross-site AUROC loss"); ax.set_title(m, fontsize=8)
    axes[0].legend(frameon=False, loc="lower right", fontsize=6.6, ncol=2); S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b")
    fig.tight_layout(); S.save(fig, out / "fig11_mtrs_vs_degradation")


# ------------------------------------------------------------------------------------------------ Fig 12 error analysis
def fig_error(cfg, out):
    from ..data.sepsis import load_sepsis_site
    from sklearn.metrics import roc_auc_score
    df, st, d = _load(cfg); S.setup(); root = data_root(cfg); seed = cfg["seeds"][0]
    fig = plt.figure(figsize=(7.2, 5.6)); gs = fig.add_gridspec(2, 2, hspace=0.5, wspace=0.38)
    # (a,b) AUROC by hours in ICU and by laboratory-sparsity tercile of the stay (A->B)
    src, tgt = "A", "B"; T = load_sepsis_site(root, tgt, n_stays=cfg["data"].get("sepsis_n_stays")); y = T.y
    iculos = T.time if T.time is not None else None
    P = {m: _n1_preds(d, src, tgt, seed, m) for m in ["GB-native", "GB-MCAR", "GB-MRM"]}
    names = list(T.var_names); lab = slice(names.index("BaseExcess"), names.index("Platelets") + 1)
    ug, inv = np.unique(T.groups, return_inverse=True); lab_rate = np.bincount(inv, weights=(~np.isnan(T.X[:, lab])).mean(1)) / np.bincount(inv)
    tert = np.digitize(lab_rate[inv], np.quantile(lab_rate, [1 / 3, 2 / 3]))
    ax = fig.add_subplot(gs[0, 0]); bins = [0, 12, 24, 48, 96, 1e9]; lbl = ["≤12", "12–24", "24–48", "48–96", ">96"]; h = T.time
    for m, c in zip(P, [S.ORANGE, S.AQUA, S.BLUE]):
        v = [roc_auc_score(y[(h > a) & (h <= b)], P[m][(h > a) & (h <= b)]) if len(np.unique(y[(h > a) & (h <= b)])) > 1 else np.nan for a, b in zip(bins[:-1], bins[1:])]
        ax.plot(range(5), v, color=c, marker=S.sty(m)[1], ls=S.sty(m)[2], label=m, ms=4)
    ax.set_xticks(range(5)); ax.set_xticklabels(lbl); ax.set_xlabel("Hours since ICU admission"); ax.set_ylabel("AUROC (A→B)"); ax.legend(frameon=False, fontsize=6.4); S.panel_label(ax, "a")
    ax = fig.add_subplot(gs[0, 1])
    for m, c in zip(P, [S.ORANGE, S.AQUA, S.BLUE]):
        v = [roc_auc_score(y[tert == t], P[m][tert == t]) for t in range(3)]; ax.plot(range(3), v, color=c, marker=S.sty(m)[1], ls=S.sty(m)[2], ms=4)
    ax.set_xticks(range(3)); ax.set_xticklabels(["lowest third", "middle third", "highest third"]); ax.set_xlabel("Stay-level laboratory measurement density (hospital B)"); ax.set_ylabel("AUROC (A→B)"); S.panel_label(ax, "b")
    # (c) sorted unit-level deltas on C: where does MRM lose?
    cdf = df[(df.testbed == "C") & (df.kind == "main")]
    ax = fig.add_subplot(gs[1, 0])
    if len(cdf):
        W = cdf.groupby(["unit", "method"]).auroc_cross.mean().unstack(); dd = (W["GB-MRM"] - W["GB-native"]).sort_values().to_numpy()
        ax.bar(range(len(dd)), dd, color=np.where(dd >= 0, S.BLUE, S.ORANGE), width=1.0); ax.axhline(0, color=S.INK2, lw=0.8)
        ax.set_xlabel("C-series units (dataset × scenario), sorted"); ax.set_ylabel("ΔAUROC GB-MRM − GB-native"); ax.grid(axis="x", visible=False)
        ax.text(0.03, 0.95, f"MRM better by >0.001 AUROC: {(dd > 0.001).mean()*100:.0f}%\nworse by >0.001: {(dd < -0.001).mean()*100:.0f}%; within ±0.001: {(np.abs(dd) <= 0.001).mean()*100:.0f}%", transform=ax.transAxes, va="top", fontsize=6.8)
    S.panel_label(ax, "c")
    ax = fig.add_subplot(gs[1, 1])
    if len(cdf):
        W = cdf.groupby(["scenario", "method"]).auroc_cross.mean().unstack(); dl = (W["GB-MRM"] - W["GB-native"]); dm = (W["GB-MCAR"] - W["GB-native"])
        scs = list(dl.index); x = np.arange(len(scs)); ax.bar(x - 0.2, dl.values, 0.38, color=S.BLUE, label="GB-MRM"); ax.bar(x + 0.2, dm.values, 0.38, color=S.AQUA, label="GB-MCAR")
        ax.axhline(0, color=S.INK2, lw=0.8); ax.set_xticks(x); ax.set_xticklabels(scs, fontsize=6.6); ax.set_ylabel("Mean ΔAUROC vs GB-native"); ax.legend(frameon=False, fontsize=6.4); ax.grid(axis="x", visible=False)
    S.panel_label(ax, "d")
    S.save(fig, out / "fig12_error_analysis")


# ------------------------------------------------------------------------------------------------ stage 2 (PREREGISTRATION A11)
S2_STYLE = {"GB-ABM": (S.BLUE, "o", "-", "GB-ABM (proposed)"), "GB-ABM-pure": (S.BLUE, "o", "--", "GB-ABM-pure (copies only)"), "GB-native": (S.ORANGE, "s", "--", "GB-native"),
            "GB-MCAR": (S.AQUA, "^", "-.", "GB-MCAR"), "GB-presence": (S.YELLOW, "D", ":", "GB-presence"), "GB-MRM": (S.NEUTRAL, "v", "-", "GB-MRM")}


def _fu(cfg):
    d = out_dir(cfg, "results"); f, r = d / "statistics_followup.json", d / "raw_results_followup_all.csv"
    return (json.load(open(f)), pd.read_csv(r), d) if f.exists() and r.exists() else (None, None, d)


def fig_s2_exposure(cfg, out):
    st, fu, _ = _fu(cfg)
    if st is None: return
    S.setup(); d = fu[(fu.method == "GB-native") & fu.testbed.isin(["N2", "N3", "C"])].groupby(["testbed", "unit"])[["mtrs", "ars", "exposure", "degradation"]].mean().reset_index()
    sc34 = d.unit.map(lambda u: str(u).split("|")[-1] in ("SC3", "SC4")); grp = np.where(sc34, "C: SC3 / SC4", np.where(d.testbed == "C", "C: other scenarios", d.testbed))
    sty = {"C: SC3 / SC4": (S.ORANGE, "D", 22), "C: other scenarios": (S.BLUE, "o", 12), "N2": (S.NEUTRAL, "s", 20), "N3": (S.AQUA, "^", 8)}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True); byM = st["H4"]["by_method"]["GB-native"]["pooled"]
    for ax, col, lab, key in ((axes[0], "mtrs", "MTRS: AUROC drop under rate-matched mask transplant", "mtrs"), (axes[1], "exposure", "E = max(MTRS, ARS)", "exposure")):
        for g in ["N3", "N2", "C: other scenarios", "C: SC3 / SC4"]:
            m = grp == g
            if m.any(): c, mk, sz = sty[g]; ax.scatter(d.loc[m, col], d.loc[m, "degradation"], s=sz, c=c, marker=mk, alpha=0.75, label=g, edgecolor="white", lw=0.4)
        r = byM[key]; ax.text(0.03, 0.97, f"pooled ρ = {r['rho']:.2f} [{r['lo']:.2f}, {r['hi']:.2f}], n = {r['n']}", transform=ax.transAxes, va="top", fontsize=6.8)
        ax.axhline(0, color=S.INK2, lw=0.7); ax.axvline(0, color=S.INK2, lw=0.7); ax.set_xlabel(lab)
    axes[0].set_ylabel("Realised cross-site AUROC loss (GB-native)"); axes[1].legend(frameon=False, loc="lower right", fontsize=6.4)
    S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b", dx=-0.04); fig.tight_layout(); S.save(fig, out / "fig13_stage2_exposure")


def fig_s2_scenarios(cfg, out):
    st, fu, _ = _fu(cfg)
    if st is None: return
    S.setup(); d = fu[fu.testbed == "C"].groupby(["scenario", "method"]).auroc_cross.mean().unstack("method"); scs = [x for x in ["SC0", "SC1a", "SC1b", "SC2", "SC5", "SC3", "SC4"] if x in d.index]
    fig, ax = plt.subplots(figsize=(7.2, 3.6)); y = np.arange(len(scs))[::-1]
    for m, (c, mk, ls, lab) in S2_STYLE.items():
        if m in d: ax.plot(d.loc[scs, m].to_numpy(), y, ls="none", marker=mk, color=c, mfc=("white" if m == "GB-ABM-pure" else c), mew=1.2, ms=6.5, label=lab, alpha=0.95)
    ax.set_yticks(y); ax.set_yticklabels(scs); ax.set_xlabel("Mean cross-site AUROC (12 datasets, five seeds)"); ax.grid(axis="y", visible=False)
    if "SC3" in scs: ax.axhspan(-0.5, 1.5 if "SC4" in scs else 0.5, color="#fdeee6", zorder=0)
    ax.legend(frameon=False, fontsize=6.8, loc="upper left", ncol=2, bbox_to_anchor=(0.0, 0.93)); fig.tight_layout(); S.save(fig, out / "fig14_stage2_scenarios")


def fig_s2_forest(cfg, out):
    st, fu, d = _fu(cfg)
    if st is None: return
    S.setup(); rows = []                                                             # (label, comparator, mean, lo, hi)
    try:
        cb = pd.read_csv(d / "n1_cluster_bootstrap_followup.csv")
    except (FileNotFoundError, pd.errors.EmptyDataError):                            # quick mode does not run every comparator
        cb = pd.DataFrame()
    for dr in ("A->B", "B->A"):
        for b in ("GB-native", "GB-MCAR"):
            r = cb[(cb.direction == dr) & (cb.baseline == b)] if len(cb) else []
            if len(r): rows.append((f"N1 {dr.replace('->', '→')} (stay bootstrap)", b, r.iloc[0].delta_mean_over_seeds, r.iloc[0].ci_lo, r.iloc[0].ci_hi))
    cs = st["secondary"]["cluster_sensitivity_ABM"]
    for tb, lab in (("N2", "N2 (site clusters)"), ("N3", "N3 (station clusters)"), ("C_no_association_shift", "C, no informative presence (dataset clusters)")):
        for b in ("GB-native", "GB-MCAR"):
            if tb in cs and b in cs[tb]: r = cs[tb][b]; rows.append((lab, b, r["mean_delta"], r["ci_lo"], r["ci_hi"]))
    for sc in ("SC3", "SC4"):
        for r in st["secondary"]["GB-ABM"].get(f"C:{sc}", []):
            if r["baseline"] in ("GB-native", "GB-MCAR"): rows.append((f"C {sc} (dataset units)", r["baseline"], r["mean_delta"], r["mean_ci_lo"], r["mean_ci_hi"]))
    labs = list(dict.fromkeys(r[0] for r in rows)); fig, ax = plt.subplots(figsize=(7.2, 0.5 * len(labs) + 1.4))
    for b, c, mk, off in (("GB-native", S.ORANGE, "s", 0.13), ("GB-MCAR", S.AQUA, "^", -0.13)):
        rr = [r for r in rows if r[1] == b]
        yy = np.array([len(labs) - 1 - labs.index(r[0]) + off for r in rr]); ax.hlines(yy, [r[3] for r in rr], [r[4] for r in rr], color=c, lw=1.6)
        ax.scatter([r[2] for r in rr], yy, s=26, color=c, marker=mk, zorder=3, label=f"GB-ABM − {b}")
    ax.axvline(0, color=S.INK2, lw=0.9); ax.axvline(-0.005, color=S.INK2, lw=0.9, ls=":"); ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs[::-1], fontsize=6.8)
    ax.set_xscale("symlog", linthresh=0.01); ax.set_xticks([-0.02, -0.01, -0.005, 0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]); ax.set_xticklabels(["−0.02", "−0.01", "−0.005", "0", "0.005", "0.01", "0.02", "0.05", "0.1", "0.2", "0.5"], fontsize=6.8)
    ax.set_xlim(-0.04, 0.8); ax.set_xlabel("Mean paired ΔAUROC with 95% CI (symmetric-log axis; dotted line: −0.005 non-inferiority margin)"); ax.grid(axis="y", visible=False); ax.legend(frameon=False, fontsize=6.8, loc="center right")
    fig.tight_layout(); S.save(fig, out / "fig15_stage2_forest")


def fig_s2_workflow(cfg, out):
    S.setup(); fig, ax = plt.subplots(figsize=(7.2, 3.8)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
    ax.text(0.01, 0.985, "a  Diagnostic: association-removal stress test (ARS)", fontsize=8.5, fontweight="bold", va="top")
    _box(ax, (0.01, 0.62), 0.19, 0.22, "Labelled source\ntraining rows:\nper-class observation\nrate r_j,1 and r_j,0", fc="#eaf2fc", fs=6.3)
    _box(ax, (0.25, 0.60), 0.31, 0.26, "Source validation rows of the class\nobserved more often: drop each\nobserved cell of variable j with\nprobability q_j = 1 − r_j,low / r_j,high\n(equal rates in both classes)", fc="#fff3ea", fs=6.1)
    _box(ax, (0.61, 0.64), 0.15, 0.18, "Re-score with the\nfrozen model", fc="#f4f6f9", fs=6.4)
    _box(ax, (0.80, 0.60), 0.19, 0.26, "ARS =\nAUROC(validation) −\nAUROC(equalised)\n\nE = max(MTRS, ARS)", fc="#eaf2fc", bold=True, fs=6.0)
    _arrow(ax, (0.20, 0.73), (0.25, 0.73)); _arrow(ax, (0.56, 0.73), (0.61, 0.73)); _arrow(ax, (0.76, 0.73), (0.80, 0.73))
    ax.text(0.01, 0.50, "b  Training: association-breaking masking (ABM)", fontsize=8.5, fontweight="bold", va="top")
    _box(ax, (0.01, 0.17), 0.19, 0.22, "Raw events of the\nsource site with\nsource labels", fc="#eaf2fc", fs=6.6)
    _box(ax, (0.25, 0.28), 0.20, 0.14, "1. Equalise per-class\nobservation rates\n(as in ARS)", fc="#fff3ea", fs=5.9)
    _box(ax, (0.25, 0.07), 0.20, 0.14, "2. Drop completely at\nrandom, ρ ~ U(0, 0.5)", fc="#fff3ea", fs=5.9)
    _box(ax, (0.51, 0.16), 0.17, 0.24, "K = 3 copies,\nstacked below the\noriginal rows;\nfeatures rebuilt", fc="#f4f6f9", fs=6.3)
    _box(ax, (0.73, 0.16), 0.26, 0.24, "One GBDT, native NaN\nhandling.\nGB-MCAR = the same\nwithout step 1", fc="#eaf2fc", bold=True, fs=6.2)
    _arrow(ax, (0.20, 0.30), (0.25, 0.34)); _arrow(ax, (0.35, 0.28), (0.35, 0.21)); _arrow(ax, (0.45, 0.14), (0.51, 0.22)); _arrow(ax, (0.45, 0.35), (0.51, 0.34)); _arrow(ax, (0.68, 0.28), (0.73, 0.28))
    S.save(fig, out / "fig16_stage2_workflow")


def fig_s2_sweep(cfg, out):
    st, fu, _ = _fu(cfg)
    if st is None or not st.get("sweep"): return
    S.setup(); by = st["sweep"]["by_g"]; gs = sorted(by, key=float); x = [float(g) for g in gs]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1))
    for m in ("GB-ABM", "GB-MCAR", "GB-native", "GB-presence"):
        if not all(m in by[g]["mean_cross"] for g in gs): continue                                   # quick mode runs a reduced method list
        c, mk, ls, lab = S2_STYLE[m]; axes[0].plot(x, [by[g]["mean_cross"][m] for g in gs], color=c, marker=mk, ls=ls, label=lab)
    axes[0].set_xlabel("Presence-pattern strength g (training)"); axes[0].set_ylabel("Mean cross-site AUROC (test: MCAR 25%)"); axes[0].legend(frameon=False, fontsize=6.6, loc="lower left")
    axes[1].plot(x, [by[g]["native_mean_degradation"] for g in gs], color=S.ORANGE, marker="s", ls="--", label="realised loss (GB-native)")
    axes[1].plot(x, [by[g]["native_mean_ars"] for g in gs], color=S.BLUE, marker="o", label="ARS (GB-native)")
    axes[1].plot(x, [by[g]["native_mean_mtrs"] for g in gs], color=S.NEUTRAL, marker="v", ls="-.", label="MTRS (GB-native)")
    axes[1].plot(x, [by[g]["abm_mean_ars"] for g in gs], color=S.BLUE, marker="o", ls=":", mfc="white", label="ARS (GB-ABM)")
    axes[1].set_xlabel("Presence-pattern strength g (training)"); axes[1].set_ylabel("AUROC loss / stress-test drop"); axes[1].legend(frameon=False, fontsize=6.6, loc="upper left")
    S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b"); fig.tight_layout(); S.save(fig, out / "fig17_stage2_sweep")


# ------------------------------------------------------------------------------------------------ stage 3 (A14-A16)
def fig_s3_floor(cfg, out):
    d = out_dir(cfg, "results"); f = d / "statistics_stage3.json"
    if not f.exists(): return
    st = json.load(open(f)); dv = st.get("A16_dev_scenario_means"); nul = st.get("dev_scenario_means", {})
    if not dv: return
    from .tables import SC_LAB, SC_ORDER
    S.setup(); scs = [s for s in SC_ORDER if s in dv]; x = np.arange(len(scs))
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    for key, lab, c, mk in (("ars", "ARS (raw)", S.BLUE, "o"), ("ars_null", "permutation-null mean (A14)", S.NEUTRAL, "v"), ("ars_rev", "ARS_rev (other class)", S.ORANGE, "s"), ("ars_val", r"ARS$^{\mathrm{val}}$ (validation table)", S.AQUA, "D")):
        y = [(nul.get(s_, {}).get("ars_null_mean") if key == "ars_null" else dv[s_].get(key)) for s_ in scs]
        ax.plot(x, y, color=c, marker=mk, ls="none", ms=4.5, label=lab)
    ax.axhline(0, color=S.INK2, lw=0.6); ax.axhline(0.02, color=S.INK2, lw=0.6, ls=":")
    ax.set_xticks(x); ax.set_xticklabels([s_ for s_ in scs], rotation=60, fontsize=6.4); ax.set_yscale("symlog", linthresh=0.01); ax.set_ylabel("AUROC drop under the stress test"); ax.set_ylim(-0.1, 0.6)
    ax.legend(frameon=False, fontsize=6.2, loc="upper left")
    ho = d / "raw_results_heldout_arsval_all.csv"; ax = axes[1]
    if ho.exists():
        h = pd.read_csv(ho); h = h[(h.method == "GB-native") & h.scenario.isin(scs)].groupby(["dataset", "scenario"])[["ars_val", "mtrs"]].mean().reset_index()
        rng = np.random.default_rng(0)
        for i, s_ in enumerate(scs):
            g = h[h.scenario == s_]; ax.scatter(i + rng.uniform(-.18, .18, len(g)), g.ars_val, s=8, color=S.AQUA if s_ in ("SC3", "SC4", "SW1", "SW2", "SW4", "SP3", "CV3") else S.NEUTRAL, alpha=.85, lw=0)
        ax.axhline(0.02, color=S.INK2, lw=0.6, ls=":"); ax.axhline(0, color=S.INK2, lw=0.6)
        ax.set_xticks(x); ax.set_xticklabels(scs, rotation=60, fontsize=6.4); ax.set_yscale("symlog", linthresh=0.01); ax.set_ylabel(r"ARS$^{\mathrm{val}}$, held-out tasks"); ax.set_ylim(-0.1, 0.6)
    S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b"); fig.tight_layout(); S.save(fig, out / "fig18_stage3_floor")


# ------------------------------------------------------------------------------------------------ stage 4 (A17-A18)
def fig_s4_workflow(cfg, out):
    """Schematic of CPM (illustrative values, not results): per-site presence gaps of a stable and of a habit variable, and the three steps."""
    S.setup(); fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw={"width_ratios": [1.0, 1.25]})
    ax = axes[0]; sites = np.array([1, 2, 3]); stable = np.array([0.30, 0.27, 0.33]); habit = np.array([0.32, -0.18, 0.12])
    ax.axhline(0, color=S.INK2, lw=0.7)
    ax.plot(sites - 0.08, stable, "o", color=S.AQUA, ms=6, label="variable A: gap similar at every site")
    ax.plot(sites + 0.08, habit, "s", color=S.ORANGE, ms=6, label="variable B: gap differs between sites")
    ax.axhline(stable.min() - 0.04, color=S.AQUA, lw=0.8, ls=":"); ax.text(1.2, stable.min() - 0.055, "variable A: gap kept (consensus core)", color=S.AQUA, fontsize=6.2, ha="left", va="top")
    for xs, g in zip(sites + 0.08, habit):
        ax.annotate("", xy=(xs, 0.0), xytext=(xs, g), arrowprops=dict(arrowstyle="-|>", color=S.ORANGE, lw=0.9, shrinkA=3, shrinkB=0))
    ax.text(3.45, -0.07, "variable B: no common\ngap, so each site's gap\nis thinned to 0", color=S.ORANGE, fontsize=6.2, ha="right", va="center")
    ax.set_xticks(sites); ax.set_xticklabels([f"site {i}" for i in sites]); ax.set_xlim(0.5, 3.5); ax.set_ylim(-0.3, 0.5)
    ax.set_ylabel("Gap: test recorded in the sick\nminus in the well"); ax.legend(frameon=False, fontsize=6.2, loc="upper right", bbox_to_anchor=(1.0, 1.0))
    ax.text(0.02, 0.02, "schematic, illustrative values", transform=ax.transAxes, fontsize=5.8, color=S.INK2, style="italic")
    S.panel_label(ax, "a")
    ax = axes[1]; ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.grid(False)
    ys = [0.78, 0.50, 0.22]; txt = ["1. Habit screen\nDoes the gap of variable j differ\nbetween the source sites more than\nchance? (Cochran Q, FDR 5%)", "2. Consensus core\nWhat gap do all sites agree on?\n(conservative interval limit)", "3. Selective masking\nThin only the excess gap of flagged\nvariables, per site; then random drops;\nkeep the original rows"]
    for y, t in zip(ys, txt): _box(ax, (0.02, y - 0.10), 0.74, 0.22, t, fc="#fff3ea" if t[0] != "3" else "#eaf2fc", fs=6.3)
    _arrow(ax, (0.39, ys[0] - 0.115), (0.39, ys[1] + 0.125)); _arrow(ax, (0.39, ys[1] - 0.115), (0.39, ys[2] + 0.125))
    _box(ax, (0.80, 0.30), 0.19, 0.40, "One GBDT,\nnative NaN\nhandling.\nNo target\ndata.", fc="#f4f6f9", fs=6.1, bold=True); _arrow(ax, (0.76, 0.33), (0.80, 0.42))
    S.panel_label(axes[1], "b"); fig.tight_layout(); S.save(fig, out / "fig20_stage4_workflow")


def fig_s4_cpm(cfg, out):
    d = out_dir(cfg, "results"); f = d / "statistics_stage4.json"; g = d / "raw_results_MS_heldout_all.csv"
    if not f.exists() or not g.exists(): return
    df = pd.read_csv(g); S.setup(); scs = [s for s in ["MH0", "MH1", "MH2", "MH3", "MH4", "MH5", "MH6"] if s in set(df.scenario)]
    u = df.groupby(["dataset", "scenario", "method"]).auroc_cross.mean().unstack("method")
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw={"width_ratios": [1.6, 1]}); ax = axes[0]
    x = np.arange(len(scs)); rng = np.random.default_rng(0)
    SER = ((-0.24, "MS-CPM", "MS-native", "CPM vs native", S.BLUE), (0.0, "MS-CPM-pure", "MS-native", "CPM-pure vs native", S.AQUA), (0.24, "MS-CPM", "MS-ABM-site", "CPM vs ABM (per-site rates)", S.ORANGE))
    for off, first, other, lab, c in SER:
        if first not in u.columns: continue
        for i, sc in enumerate(scs):
            w = u.xs(sc, level="scenario"); dv = (w[first] - w[other]).dropna().to_numpy()
            ax.plot(i + off + rng.uniform(-0.05, 0.05, len(dv)), dv, "o", ms=2.4, color=c, alpha=0.45, mew=0)
            ax.plot([i + off - 0.09, i + off + 0.09], [dv.mean()] * 2, color=c, lw=2.2, label=lab if i == 0 else None)
    ax.axhline(0, color=S.INK2, lw=0.6); ax.set_yscale("symlog", linthresh=0.02); ax.set_xticks(x); ax.set_xticklabels(scs, fontsize=7)
    ax.set_ylabel("Method minus comparator (AUROC)"); ax.legend(frameon=False, fontsize=6.3, loc="lower left")
    ax = axes[1]; nat = d / "raw_results_MS_natural_all.csv"
    if nat.exists():
        n = pd.read_csv(nat); k = 0; ticks = []
        for tb in ("N2", "N3", "N4"):
            gdf = n[n.testbed == tb]
            if gdf.empty: continue
            W = gdf.groupby(["target", "method"]).auroc_cross.mean().unstack("method")
            for first, other, c, off in (("MS-CPM", "MS-native", S.BLUE, -0.24), ("MS-CPM-pure", "MS-native", S.AQUA, 0.0), ("MS-CPM", "MS-ABM-site", S.ORANGE, 0.24)):
                if first not in W.columns: continue
                dv = (W[first] - W[other]).dropna().to_numpy()
                ax.plot(k + off + rng.uniform(-0.04, 0.04, len(dv)), dv, "o", ms=3, color=c, alpha=0.6, mew=0); ax.plot([k + off - 0.09, k + off + 0.09], [dv.mean()] * 2, color=c, lw=2.2)
            ticks.append((k, tb)); k += 1
        ax.set_xticks([t[0] for t in ticks]); ax.set_xticklabels([t[1] for t in ticks])
    ax.axhline(0, color=S.INK2, lw=0.6); ax.axhline(-0.005, color=S.INK2, lw=0.6, ls=":"); ax.set_ylabel("Method minus comparator (AUROC)")
    S.panel_label(axes[0], "a"); S.panel_label(axes[1], "b"); fig.tight_layout(); S.save(fig, out / "fig19_stage4_cpm")


REGISTRY = [("workflow", fig_workflow), ("n1_shift", fig_n1_shift), ("main_results", fig_main_results), ("degradation", fig_degradation),
            ("n1_curves", fig_n1_curves), ("calibration", fig_calibration), ("ablation", fig_ablation), ("robustness", fig_robustness),
            ("efficiency", fig_efficiency), ("cd", fig_cd), ("mtrs", fig_mtrs), ("error", fig_error), ("s2_exposure", fig_s2_exposure), ("s2_scenarios", fig_s2_scenarios), ("s2_forest", fig_s2_forest), ("s2_workflow", fig_s2_workflow), ("s2_sweep", fig_s2_sweep), ("s3_floor", fig_s3_floor), ("s4_cpm", fig_s4_cpm), ("s4_workflow", fig_s4_workflow)]


def make_all_figures(cfg, only=None, log=print):
    out = _fdir(cfg); ok, bad = [], []
    for name, fn in REGISTRY:
        if only and name not in only: continue
        try:
            fn(cfg, out); ok.append(name); log(f"[fig] {name} ok")
        except Exception as e:                                 # one failing figure must not hide the others
            bad.append(name); log(f"[fig] {name} FAILED: {e!r}\n{traceback.format_exc()}")
    return ok, bad
