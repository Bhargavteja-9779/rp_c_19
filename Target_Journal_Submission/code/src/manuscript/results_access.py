"""Pull numbers from result files into manuscript text:  <<@kind|arg|arg|...>>  (all arguments are literal strings).

 pt|FAMILY|BASELINE|FIELD|FMT        paired test field (statistics.json paired_tests[FAMILY]);  FIELD in mean_delta, median_delta, wilcoxon_p, p_holm, rank_biserial, win_rate, n_units, mean_ci_lo, mean_ci_hi
 ptci|FAMILY|BASELINE               "+0.0123 [95% CI +0.0100, +0.0150]"
 pp|FAMILY|BASELINE                 Holm p formatted ("<0.001" or "0.012")
 met|TESTBED|METHOD|COL|FMT         mean over units of seed-averaged metric (summary_by_testbed_method.csv; COL e.g. auroc_cross_mean, auroc_cross_sd)
 n1|DIRECTION|METHOD|COL|FMT        N1 mean over seeds (raw_results.csv), COL e.g. auroc_cross
 n1sd|DIRECTION|METHOD|COL|FMT      N1 SD over seeds
 cb|DIRECTION|BASELINE              "+0.0123 [95% CI +0.0100, +0.0150]" paired stay-level cluster bootstrap
 cbp|DIRECTION|BASELINE             bootstrap p
 ins|TESTBED|FIELD|FMT              in-site cost of GB-MRM vs GB-native
 diag|KEY|FIELD|FMT                 Spearman result (statistics.json diagnostic_spearman[KEY])
 fr|KEY|FIELD|FMT                   friedman_nemenyi_<KEY> field
 rank|KEY|METHOD                    average rank
 ab|TESTBED|VARIANT                 mean cross AUROC of ablation variant (statistics.json ablation)
 abd|TESTBED|VARIANT                difference to full GB-MRM  "+0.0010"
 abp|TESTBED|VARIANT                Holm p of paired test vs full
 cnt|TESTBED                        number of units
 csv|FILE|ROW_COL|ROW_VAL|COL|FMT   any cell of tables/<FILE>.csv (string cells returned as is)
 scen|SCENARIO|METHOD|FMT           C-series mean cross AUROC by scenario
 scend|SCENARIO|A|B                 mean difference A-B of scenario-mean cross AUROC
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..utils import out_dir, PKG_ROOT


def _f(x, fmt):
    if x is None or (isinstance(x, float) and np.isnan(x)): return "n/a"
    if fmt in ("p", "pv"):
        return "<0.001" if x < 0.001 else f"{x:.3f}"
    return fmt % x if "%" in fmt else format(x, fmt)


class ResultsAccess:
    def __init__(self, cfg):
        d = out_dir(cfg, "results"); self.cfg = cfg
        self.st = json.load(open(d / "statistics.json")); self.raw = pd.read_csv(d / "raw_results.csv")
        self.summ = pd.read_csv(d / "summary_by_testbed_method.csv"); self.tdir = PKG_ROOT / "tables"
        cbp = d / "n1_cluster_bootstrap.csv"; self.cb_ = pd.read_csv(cbp) if cbp.exists() else pd.DataFrame()

    # ---- helpers
    def _pt(self, fam, b):
        for r in self.st["paired_tests"][fam]:
            if r["baseline"] == b: return r
        raise KeyError(f"no paired test {fam}/{b}")

    def pt(self, fam, b, field, fmt): return _f(self._pt(fam, b)[field], fmt)
    def pp(self, fam, b): return _f(self._pt(fam, b)["p_holm"], "p")
    def ptci(self, fam, b):
        r = self._pt(fam, b); return f"{r['mean_delta']:+.4f} [95% CI {r['mean_ci_lo']:+.4f}, {r['mean_ci_hi']:+.4f}]"
    def met(self, tb, m, col, fmt):
        r = self.summ[(self.summ.testbed == tb) & (self.summ.method == m)]; return _f(float(r.iloc[0][col]), fmt)
    def cnt(self, tb): return str(int(self.summ[self.summ.testbed == tb].n_units.iloc[0]))
    def _n1(self, dr, m, col):
        r = self.raw[(self.raw.testbed == "N1") & (self.raw.setting == dr) & (self.raw.method == m) & (self.raw.kind == "main")][col]; return r
    def n1(self, dr, m, col, fmt): return _f(float(self._n1(dr, m, col).mean()), fmt)
    def n1sd(self, dr, m, col, fmt): return _f(float(self._n1(dr, m, col).std()), fmt)
    def _cb(self, dr, b):
        r = self.cb_[(self.cb_.direction == dr) & (self.cb_.baseline == b)]; return r.iloc[0]
    def cb(self, dr, b):
        r = self._cb(dr, b); return f"{r.delta_mean_over_seeds:+.4f} [95% CI {r.ci_lo:+.4f}, {r.ci_hi:+.4f}]"
    def cbp(self, dr, b): return _f(float(self._cb(dr, b).p_boot_two_sided), "p")
    def ins(self, tb, field, fmt): return _f(self.st["in_site_cost_vs_GB-native"][tb][field], fmt)
    def diag(self, key, field, fmt): return _f(self.st["diagnostic_spearman"][key][field], fmt)
    def fr(self, key, field, fmt):
        v = self.st[f"friedman_nemenyi_{key}"][field]; return _f(v, fmt)
    def rank(self, key, m): return f"{self.st[f'friedman_nemenyi_{key}']['avg_ranks'][m]:.2f}"
    def ab(self, tb, v): return f"{self.st['ablation'][tb]['mean_auroc_cross'][v]:.4f}"
    def abd(self, tb, v):
        m = self.st["ablation"][tb]["mean_auroc_cross"]; return f"{m[v] - m['GB-MRM']:+.4f}"
    def abp(self, tb, v):
        for r in self.st["ablation"][tb].get("paired_vs_full", []):
            if r["baseline"] == v: return _f(r["p_holm"], "p")
        return "n/a"
    def _scen(self):
        d = self.raw[(self.raw.testbed == "C") & (self.raw.kind == "main")]; return d.groupby(["scenario", "method"]).auroc_cross.mean().unstack()
    def scen(self, sc, m, fmt): return _f(float(self._scen().loc[sc, m]), fmt)
    def scend(self, sc, a, b): return f"{self._scen().loc[sc, a] - self._scen().loc[sc, b]:+.4f}"
    def csv(self, f, rc, rv, col, fmt="s"):
        t = pd.read_csv(self.tdir / f"{f}.csv", dtype=str, keep_default_na=False); r = t[t[rc] == rv]; return str(r.iloc[0][col])

    def call(self, kind, *args):
        return getattr(self, kind)(*args)
