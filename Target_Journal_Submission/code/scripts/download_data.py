#!/usr/bin/env python3
"""Download every public dataset used in the study into <repo>/data_raw (idempotent).

  PhysioNet/CinC 2019 sepsis (open access, ~315 MB, 40,336 .psv files, via the PhysioNet open S3 mirror)
  UCI Heart Disease (id 45), UCI Beijing Multi-Site Air Quality (id 501), OpenML-CC18 tasks (selection rule in config)
  PhysioNet/CinC 2012 ICU mortality sets A, B, C and their outcome files (open access, ~25 MB; N4)
"""
import argparse, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils import load_config, data_root
from src.data import icu2012, tabular

S3 = "https://physionet-open.s3.amazonaws.com/challenge-2019/1.0.0/training/training_set{s}/{f}"
IDX = "https://physionet.org/files/challenge-2019/1.0.0/training/training_set{s}/"


def sepsis(root: Path):
    import re
    for s in "AB":
        d = root / "sepsis_raw" / f"set{s}"; d.mkdir(parents=True, exist_ok=True)
        files = re.findall(r'href="([^"]+\.psv)"', requests.get(IDX.format(s=s), timeout=120).text)
        todo = [f for f in files if not (d / f).exists() or (d / f).stat().st_size == 0]
        print(f"sepsis set{s}: {len(files)} files, {len(todo)} to download")
        def get(f):
            for _ in range(3):
                try:
                    r = requests.get(S3.format(s=s, f=f), timeout=60)
                    if r.status_code == 200 and r.content:
                        (d / f).write_bytes(r.content); return
                except Exception:
                    pass
        with ThreadPoolExecutor(12) as ex: list(ex.map(get, todo))


def icu(root: Path):
    d = root / "physionet2012"; d.mkdir(parents=True, exist_ok=True)
    for f in icu2012.FILES:
        if (d / f).exists() and (d / f).stat().st_size > 0:
            continue
        r = requests.get(icu2012.BASE + f, timeout=300); r.raise_for_status(); (d / f).write_bytes(r.content)
        print("physionet2012", f, len(r.content), "bytes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only", choices=["sepsis", "uci", "openml", "icu", "all"], default="all")
    a = ap.parse_args(); cfg = load_config(); root = data_root(cfg)
    if a.only in ("sepsis", "all"): sepsis(root)
    if a.only in ("uci", "all"):
        tabular.load_heart(root); tabular.load_air(root, cfg); print("UCI datasets ready")
    if a.only in ("icu", "all"):
        icu(root); print("ICU table ready:", {k: len(v) for k, v in icu2012.load_icu(root).items()})
    if a.only in ("openml", "all"):
        recs = tabular.select_openml_tasks(root, cfg)
        for r in recs: tabular.load_openml(root, r); print("openml", r["id"], r["name"])
