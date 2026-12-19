"""N4 (PREREGISTRATION A21): the PhysioNet/CinC 2012 parser and the H16 analysis."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import icu2012  # noqa: E402
from src.statistics import stage4 as S4  # noqa: E402

REC = """Time,Parameter,Value
00:00,RecordID,132539
00:00,Age,54
00:00,Gender,0
00:00,Height,-1
00:00,ICUType,4
00:00,Weight,-1
00:07,GCS,15
00:07,HR,73
00:37,HR,77
01:07,pH,-1
01:07,Urine,300
02:07,Urine,100
02:07,Weight,81
"""


def test_parse_record_means_missing_markers_and_descriptors():
    r = icu2012.parse_record(REC)
    x = dict(zip(icu2012.VAR_NAMES, r["x"]))
    assert r["id"] == 132539 and r["icu"] == 4
    assert x["HR"] == 75.0 and x["GCS"] == 15.0 and x["Urine"] == 200.0 and x["Weight"] == 81.0
    assert np.isnan(x["pH"]) and np.isnan(x["Height"]) and np.isnan(x["Lactate"])          # -1 is the challenge's missing marker; never measured = NaN
    assert r["static"][0] == 54.0 and r["static"][1] == 0.0                                  # age and gender are static covariates, not table columns
    assert "ICUType" not in icu2012.VAR_NAMES and "Age" not in icu2012.VAR_NAMES


def test_build_table_groups_by_unit_and_attaches_outcomes():
    recs = [icu2012.parse_record(REC.replace("132539", str(i)).replace("ICUType,4", f"ICUType,{1 + i % 2}")) for i in range(10)]
    tab = icu2012.build_table(recs, {i: int(i % 3 == 0) for i in range(10)})
    assert set(tab) == {"CCU", "CSRU"} and sum(len(t) for t in tab.values()) == 10
    assert all(t.X.shape[1] == len(icu2012.VAR_NAMES) and t.static.shape[1] == 2 for t in tab.values())


def test_h16_recovers_planted_differences():
    rows = []
    for t in ("CCU", "CSRU", "MICU", "SICU"):
        for seed in (1, 2):
            for m, v in {"MS-native": 0.80, "MS-CPM-pure": 0.81, "MS-ABM-site-pure": 0.79, "MS-CPM": 0.805}.items():
                rows.append(dict(testbed="N4", target=t, seed=seed, method=m, auroc_cross=v + 0.001 * seed, auroc_in=0.85, n_flagged=3, n_vars=38, flagged_vars="1|2|3"))
    r = S4.h16(pd.DataFrame(rows), 200)
    assert abs(r["cpm_pure_minus_native"]["mean_delta"] - 0.01) < 1e-9 and r["cpm_pure_minus_native"]["n_favouring_first"] == 4
    assert r["supported"] == {"H16a": True, "H16b": True, "H16c": True}
    assert abs(r["flagged_share_mean"] - 3 / 38) < 1e-9
