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
    if fmt == "pct": return f"{x*100:.0f}%"
    if fmt == "peq": return "< 0.001" if x < 0.001 else f"= {x:.3f}"      # use after the letter p:  "p <<...|peq>>"
    if fmt in ("p", "pv"):
        return "<0.001" if x < 0.001 else f"{x:.3f}"
    return fmt % x if "%" in fmt else format(x, fmt)


class ResultsAccess:
    def __init__(self, cfg):
        d = out_dir(cfg, "results"); self.cfg = cfg
        self.st = json.load(open(d / "statistics.json")); self.raw = pd.read_csv(d / "raw_results.csv")
        self.summ = pd.read_csv(d / "summary_by_testbed_method.csv"); self.tdir = PKG_ROOT / "tables"
        cbp = d / "n1_cluster_bootstrap.csv"; self.cb_ = pd.read_csv(cbp) if cbp.exists() else pd.DataFrame()
        f2 = d / "statistics_followup.json"; self.fu = json.load(open(f2)) if f2.exists() else {}
        cf = d / "n1_cluster_bootstrap_followup.csv"; self.cbf_ = pd.read_csv(cf) if cf.exists() else pd.DataFrame()
        ff = d / "raw_results_followup_all.csv"; self.fur_ = pd.read_csv(ff) if ff.exists() else pd.DataFrame()
        f3 = d / "statistics_stage3.json"; self.s3_ = json.load(open(f3)) if f3.exists() else {}
        f4 = d / "statistics_stage4.json"; self.s4_ = json.load(open(f4)) if f4.exists() else {}
        af = self.tdir.parent / "supplementary" / "association_shift_audit.csv"; self.aud_ = pd.read_csv(af) if af.exists() else pd.DataFrame()
        aj = self.tdir.parent / "supplementary" / "association_shift_audit.json"; self.audj = json.load(open(aj)) if aj.exists() else {}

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
    def diag(self, *a):                                   # key itself contains "|" (e.g. pooled(N2+N3+C)|GB-native): last two args are FIELD, FMT
        key, field, fmt = "|".join(a[:-2]), a[-2], a[-1]; return _f(self.st["diagnostic_spearman"][key][field], fmt)
    def hyp(self, *a):                                    # hyp|H2|rho|FMT   or   hyp|H3|SC3|mean_delta_MRM_minus_MCAR|FMT
        h = self.st["hypotheses"]; node = h[a[0]]
        for k in a[1:-1]: node = node[k]
        return _f(node, a[-1])
    def rob(self, tag, *a):                               # rob|sev|mcar|0.7|GB-presence|mean_delta_vs_native|%+.4f   or   rob|size|0.05|GB-MRM|field|fmt
        key = "|".join((tag,) + a[:-2]); return _f(self.st["n1_robustness_vs_native"][key][a[-2]], a[-1])
    def dup(self, tag, *a):                               # dup|without_duplicate_datasets|GB-MCAR|mean_delta|%+.4f   or   dup|all|n_units|d   or   dup|threshold|pct
        node = self.st["c_duplicate_sensitivity"][tag]
        for k in a[:-1]: node = node[k]
        return _f(node, a[-1])
    def dupds(self, _=None): return ", ".join(self.st["c_duplicate_sensitivity"]["datasets_with_duplicates"])
    def cl(self, tb, b, field, fmt):                      # cl|C|GB-impute|ci_lo|%+.4f
        return _f(self.st["cluster_sensitivity"][tb]["by_baseline"][b][field], fmt)
    def clci(self, tb, b):
        r = self.st["cluster_sensitivity"][tb]["by_baseline"][b]; return f"{r['mean_delta']:+.4f} [95% CI {r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    def cln(self, tb): return str(self.st["cluster_sensitivity"][tb]["n_clusters"])
    def mvm(self, tb, m, which, fmt):                     # mvm|C|MRM-mval|mean_cross|%.4f
        return _f(self.st["masked_validation"][tb][which][m], fmt)
    def mv(self, tb, a, b, field, fmt):                   # mv|C|MRM-mval|GB-MRM|mean_delta|%+.4f
        return _f(self.st["masked_validation"][tb]["pairs"][f"{a}|{b}"][field], fmt)
    def dec(self, dr, m, field, fmt): return _f(self.st["n1_rate_component"][f"{dr}|{m}"][field], fmt)
    def leak(self, *a):
        node = json.load(open(self.tdir.parent / "supplementary" / "leakage_checks.json"))
        for k in a[:-1]: node = node[k]
        return _f(node, a[-1])
    def cov(self, method, field, fmt):                    # mean over (direction, seed) of the realised-mechanism-coverage table (supplementary)
        t = pd.read_csv(self.tdir.parent / "supplementary" / "mrm_mechanism_coverage_N1.csv"); return _f(float(t[t.method == method][field].astype(float).mean()), fmt)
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

    # ---- stage 2 (PREREGISTRATION A11/A12), statistics_followup.json
    def s2(self, *a):                                    # s2|H5|SC3|mean_delta|%+.4f   (generic path into statistics_followup.json)
        node = self.fu
        for k in a[:-1]: node = node[k]
        return _f(node, a[-1])
    def s2m(self, tb, m, col, fmt):                      # s2m|N1|GB-ABM|auroc_cross|%.3f   (mean over units of seed-averaged values)
        return _f(self.fu["mean_by_testbed_method"][tb][m][col], fmt)
    def s2sc(self, sc, m, col, fmt):                     # s2sc|SC3|GB-ABM|auroc_cross|%.3f   (C-series scenario mean)
        return _f(self.fu["mean_by_testbed_method"]["C_by_scenario"][sc][m][col], fmt)
    def _s2sec(self, ref, fam, b):
        for r in self.fu["secondary"][ref][fam]:
            if r["baseline"] == b: return r
        raise KeyError((ref, fam, b))
    def s2sec(self, ref, fam, b, field, fmt): return _f(self._s2sec(ref, fam, b)[field], fmt)         # s2sec|GB-ABM|C:SC3|GB-MCAR|p_holm|p
    def s2secci(self, ref, fam, b):
        r = self._s2sec(ref, fam, b); return f"{r['mean_delta']:+.4f} [95% CI {r['mean_ci_lo']:+.4f}, {r['mean_ci_hi']:+.4f}]"
    def s2cl(self, tb, b, field, fmt): return _f(self.fu["secondary"]["cluster_sensitivity_ABM"][tb][b][field], fmt)          # s2cl|C|GB-native|mean_delta|%+.4f
    def s2clci(self, tb, b):
        r = self.fu["secondary"]["cluster_sensitivity_ABM"][tb][b]; return f"{r['mean_delta']:+.4f} [95% CI {r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    def s2cb(self, dr, b):                               # N1 stay-level bootstrap with GB-ABM as reference
        r = self.cbf_[(self.cbf_.direction == dr) & (self.cbf_.baseline == b)].iloc[0]; return f"{r.delta_mean_over_seeds:+.4f} [95% CI {r.ci_lo:+.4f}, {r.ci_hi:+.4f}]"
    def s2rho(self, m, grp, q):                          # s2rho|GB-native|pooled|exposure   ->  "0.49 (95% CI 0.35 to 0.61)"
        r = self.fu["H4"]["by_method"][m][grp][q]; return f"{r['rho']:.2f} (95% CI {r['lo']:.2f} to {r['hi']:.2f})"
    def s2sw(self, g, field, fmt): return _f(self.fu["sweep"]["by_g"][g][field], fmt)          # s2sw|0.4|abm_minus_mcar|%+.4f
    def s2swm(self, g, m, fmt): return _f(self.fu["sweep"]["by_g"][g]["mean_cross"][m], fmt)
    def s2n1(self, dr, m, col, fmt):                     # s2n1|A->B|GB-ABM|auroc_cross|%.3f   (N1 stage-2 rows, mean over seeds)
        d = self.fur_; return _f(float(d[(d.testbed == "N1") & (d.setting == dr) & (d.method == m)][col].mean()), fmt)
    def aud(self, tb, col, fmt, how="mean"):             # aud|N1|source_assoc|%.3f|mean   (descriptive association-shift audit)
        x = self.aud_[self.aud_.testbed == tb][col]; return _f(float(getattr(x, how)()), fmt)
    def audp(self, setting, col, fmt):                   # aud pair value, e.g. audp|A->B|source_assoc|%.3f   (N1 only)
        r = self.aud_[(self.aud_.testbed == "N1") & (self.aud_.setting == setting)].iloc[0]; return _f(float(r[col]), fmt)
    def audj_(self, tb, x, y, field, fmt): return _f(self.audj["spearman"][f"{tb}|{x}|{y}"][field], fmt)       # audj_|N2|assoc_shift|presence_gain|rho|%+.2f
    def s2sh(self, sc, field, fmt): return _f(self.fu["shape"][sc][field], fmt)                            # s2sh|CV3|native_mean_ars|%.3f
    def s2shm(self, sc, m, fmt): return _f(self.fu["shape"][sc]["mean_cross"][m], fmt)                     # s2shm|CV3|GB-ABM|%.4f
    def s2shci(self, sc, key):                                                                              # s2shci|CV3|abm_minus_mcar
        r = self.fu["shape"][sc][key]; return f"{r['mean_delta']:+.4f} [95% CI {r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    def s2shfav(self, sc, key): r = self.fu["shape"][sc][key]; return f"{r['clusters_favouring_first']} of {r['n_clusters']}"
    def s2ins(self, tb, m, field, fmt): return _f(self.fu["secondary"]["in_site_cost"][f"{tb}|{m}"][field], fmt)          # s2ins|C|GB-ABM|mean_in_site_delta_vs_native|%+.4f

    # ---- stage 3 (PREREGISTRATION A14-A16), statistics_stage3.json
    def s3(self, *a):                                    # s3|H7|SC3|mean_delta|%+.4f   (generic path into statistics_stage3.json; last argument is the format)
        node = self.s3_
        for k in a[:-1]: node = node[k]
        return _f(node, a[-1])
    def s3ci(self, *a):                                  # s3ci|H8|auroc|ars_excess|auroc|ci_lo|ci_hi|%.2f  -> "0.93 (95% CI 0.88 to 0.96)"; path, then est/lo/hi keys, then format
        node = self.s3_
        for k in a[:-4]: node = node[k]
        est, lo, hi, fmt = a[-4:]
        return f"{_f(node[est], fmt)} (95% CI {_f(node[lo], fmt)} to {_f(node[hi], fmt)})"
    def s3sc(self, block, sc, col, fmt):                 # s3sc|dev_scenario_means|SC0|ars|%.3f   (scenario means of GB-native; blocks: dev_scenario_means, heldout_scenario_means, A16_dev_scenario_means, A16_heldout_scenario_means)
        return _f(self.s3_[block][sc][col], fmt)
    def s3hv(self, block, a, b, fmt):                    # s3hv|heldout_secondary|abm_minus_mcar|SC3  ... use s3 for fields; kept for symmetry
        return _f(self.s3_[block][a][b], fmt)

    # ---- stage 4 (PREREGISTRATION A17-A19), statistics_stage4.json
    def s4(self, *a):                                    # s4|H11|MH3|native|mean_delta|%+.4f   (generic path into statistics_stage4.json; last argument is the format; digits index lists)
        node = self.s4_
        for k in a[:-1]: node = node[int(k)] if isinstance(node, list) else node[k]
        return _f(node, a[-1])
    def s4ci(self, *a):                                  # s4ci|H11|MH3|native|mean_delta|ci_lo|ci_hi|%+.3f  -> "+0.003 (95% CI -0.007 to +0.012)"
        node = self.s4_
        for k in a[:-4]: node = node[int(k)] if isinstance(node, list) else node[k]
        est, lo, hi, fmt = a[-4:]
        return f"{_f(node[est], fmt)} (95% CI {_f(node[lo], fmt)} to {_f(node[hi], fmt)})"

    def call(self, kind, *args):
        return getattr(self, kind)(*args)
