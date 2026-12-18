"""Regression test for the stage-4 analysis parser: a column of single flagged indices is read back from CSV as float (quick mode)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.statistics import stage4 as S4  # noqa: E402


def test_h14_parses_float_flag_indices():
    rows = []
    for tgt in range(4):
        for m in ("MS-native", "MS-CPM"):
            rows.append(dict(testbed="N2", target=tgt, seed=11, method=m, auroc_cross=0.7 + 0.01 * tgt, auroc_in=0.8,
                             n_flagged=1.0 if m == "MS-CPM" else np.nan, n_vars=12, flagged_vars=10.0 if m == "MS-CPM" else np.nan, var_names="a|b|c|d|e|f|g|h|i|j|k|l"))
    r = S4.h14(pd.DataFrame(rows), 50)
    assert r["N2"]["top_flagged"][0]["variable"] == "k" and r["N2"]["top_flagged"][0]["share_of_fits"] == 1.0
