"""Append-only result store with resume support (one CSV per testbed)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

KEY_COLS = ("setting", "seed", "method")


class ResultStore:
    def __init__(self, path: Path):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        self.done = set(); self.cols = None
        if self.path.exists() and self.path.stat().st_size > 0:
            with open(self.path) as fh:
                rd = csv.DictReader(fh); self.cols = rd.fieldnames
                for r in rd:
                    self.done.add(tuple(r[c] for c in KEY_COLS))

    def has(self, setting, seed, method) -> bool:
        return (str(setting), str(seed), str(method)) in self.done

    def add(self, row: dict):
        row = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in row.items()}
        if self.cols is None:
            self.cols = list(row.keys())
            with open(self.path, "w", newline="") as fh:
                csv.DictWriter(fh, self.cols).writeheader()
        extra = [k for k in row if k not in self.cols]
        if extra:                                         # schema grew: rewrite file with the union of columns
            import pandas as pd
            old = pd.read_csv(self.path); self.cols = list(self.cols) + extra
            old.reindex(columns=self.cols).to_csv(self.path, index=False)
        with open(self.path, "a", newline="") as fh:
            csv.DictWriter(fh, self.cols).writerow({c: row.get(c, "") for c in self.cols})
        self.done.add(tuple(str(row[c]) for c in KEY_COLS))
