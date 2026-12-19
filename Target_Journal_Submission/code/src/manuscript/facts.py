"""Facts and numbers injected into the manuscript text.  Placeholders in text files look like <<NAME>>; every one must resolve."""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from ..data import icu2012, tabular
from ..data.sepsis import load_sepsis_site
from ..models.methods import METHOD_SPECS
from ..preprocessing.features import get_builder
from ..utils import data_root, out_dir


def static_facts(cfg) -> dict:
    root = data_root(cfg); f = {}
    f["SEEDS"] = ", ".join(map(str, cfg["seeds"])); f["NSEEDS"] = str(len(cfg["seeds"]))
    aug = METHOD_SPECS["GB-MRM"]["aug"]; f["K"] = str(aug["K"]); f["RHOMAX"] = f"{aug['rho_max']:g}"
    nm = {"mcar": "MCAR", "mar": "MAR", "mnar": "MNAR-self", "block": "block outage"}
    f["MIX"] = ", ".join(f"{nm[k]} {v*100:.0f}%" for k, v in aug["mixture"].items())
    l = cfg["models"]["lgb"]
    f["LGB_PARAMS"] = (f"num_leaves {l['num_leaves']}, learning rate {l['learning_rate']}, at most {l['n_estimators']} trees with early stopping after {l['early_stopping_rounds']} rounds, "
                       f"feature fraction {l['feature_fraction']}, bagging fraction {l['bagging_fraction']}, minimum child samples {l['min_child_samples']} (20 for N2 and C because of their size), L2 regularisation {l['lambda_l2']}")
    f["MTRS_DRAWS"] = str(cfg["mtrs"]["draws"]); f["CB_B"] = f"{cfg['bootstrap']['n_resamples_cluster']:,}"
    f["N_BASE"] = "nine"; f["NEG_KEEP"] = f"{cfg['data']['neg_keep_prob']:g}"; f["C_MAXROWS"] = f"{cfg['data']['controlled']['max_rows']:,} (seeded stratified sub-sample)"
    f["C_N"] = str(cfg["data"]["controlled"]["n_datasets"])
    S = {s: load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays")) for s in "AB"}
    b = get_builder(S["A"]).build(S["A"].take_rows(np.arange(2000)))
    f["N1_NVAL"] = str(b.values.shape[1]); f["N1_NPRES"] = str(b.presence.shape[1]); f["N1_NVAR"] = str(S["A"].d)
    for s in "AB":
        f[f"N1_{s}_STAYS"] = f"{len(np.unique(S[s].groups)):,}"; f[f"N1_{s}_ROWS"] = f"{len(S[s]):,}"; f[f"N1_{s}_PREV"] = f"{S[s].y.mean()*100:.2f}%"
    names = list(S["A"].var_names); ra, rb = S["A"].observed_rate(), S["B"].observed_rate(); i = names.index("DBP")
    f["DBP_A"] = f"{ra[i]*100:.0f}%"; f["DBP_B"] = f"{rb[i]*100:.0f}%"
    heart = tabular.load_heart(root); f["N2_SITES"] = ", ".join(f"{k}, n = {len(v)}" for k, v in heart.items())
    air = tabular.load_air(root, cfg); sp = {s: tabular.split_air(air[s], cfg) for s in sorted(air)}
    obs = np.array([sp[s][2].observed_rate().mean() for s in sp]); f["N3_OBS_RANGE"] = f"mean observation rate {obs.min()*100:.1f}–{obs.max()*100:.1f}%"
    icu = icu2012.load_icu(root); f["N4_STAYS"] = f"{sum(len(v) for v in icu.values()):,}"; f["N4_DEATHS"] = f"{sum(int(v.y.sum()) for v in icu.values()):,}"
    f["N4_PREV"] = f"{sum(int(v.y.sum()) for v in icu.values()) / sum(len(v) for v in icu.values()) * 100:.1f}%"
    f["N4_SITES"] = "; ".join(f"{k} {len(v):,} stays with {int(v.y.sum()):,} deaths" for k, v in icu.items())
    f["N4_NVAR"] = str(next(iter(icu.values())).d)
    return f


def resolve(text: str, facts: dict, strict=True, access=None) -> str:
    missing = set()
    if access is not None:
        text = re.sub(r"<<@([a-z0-9_]+)\|(.*?)>>", lambda m: re.sub(r"(?<![\w.])-(?=\d)", "\u2212", str(access.call(m.group(1), *m.group(2).split("|")))), text)   # typographic minus
    def rep(m):
        k = m.group(1)
        if k in facts: return str(facts[k])
        missing.add(k); return m.group(0)
    out = re.sub(r"<<([A-Z0-9_]+)>>", rep, text)
    if strict and missing: raise KeyError(f"unresolved placeholders: {sorted(missing)}")
    return out
