"""Citation manager: every in-text citation key must exist in literature/references_verified.json (citation audit by construction)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..utils import PKG_ROOT

PARTICLES = {"le", "van", "von", "de", "der", "da", "di", "del", "den"}


def _fam_init(name: str):
    toks = name.replace(".", " ").split()
    if len(toks) == 1:
        return toks[0], ""
    i = len(toks) - 1
    while i > 0 and toks[i - 1].lower() in PARTICLES:
        i -= 1
    fam = " ".join(toks[i:]); ini = "".join(t[0] for t in toks[:i] if t and t[0].isalpha())
    return fam, ini


def fmt_authors(names, max_n=6):
    out = []
    for n in names[:max_n if len(names) <= max_n else 3]:
        f, i = _fam_init(n); out.append(f"{f} {i}".strip())
    s = ", ".join(out)
    return s + (", et al." if len(names) > max_n else "")


class Citations:
    def __init__(self, path=None):
        path = Path(path or PKG_ROOT / "literature" / "references_verified.json")
        self.db = {r["key"]: r for r in json.load(open(path))}
        self.order: list[str] = []

    def num(self, key):
        if key not in self.db:
            raise KeyError(f"citation key not in verified reference list: {key}")
        if key not in self.order:
            self.order.append(key)
        return self.order.index(key) + 1

    def render(self, text: str) -> str:
        """Replace [@a; @b] by [n, m] (ranges collapsed) in order of first appearance."""
        def rep(m):
            keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
            ns = sorted({self.num(k) for k in keys}); parts = []; i = 0
            while i < len(ns):
                j = i
                while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
                parts.append(str(ns[i]) if i == j else (f"{ns[i]}, {ns[j]}" if j == i + 1 else f"{ns[i]}–{ns[j]}")); i = j + 1
            return "[" + ", ".join(parts) + "]"
        return re.sub(r"\[(@[^\]]+)\]", rep, text)

    def bibliography(self):
        items = []
        for n, k in enumerate(self.order, 1):
            r = self.db[k]; au = fmt_authors(r.get("authors") or [r["author"]]); title = FULL_TITLES.get(k, r["registry_title"]).strip().rstrip(".")
            title = re.sub(r"<[^>]+>", "", title).replace("\n", " ")
            title = re.sub(r"\s+", " ", title)
            yr = r.get("year")
            end = "" if title.endswith("?") else "."
            if r.get("arxiv"):
                s = f"{au} ({yr}) {title}{end} arXiv:{re.sub(r'v[0-9]+$', '', str(r['arxiv']))}"
            else:
                v = VENUE_FIX.get(k, r.get("venue") or ""); vol = f" {r['volume']}" if r.get("volume") else ""; iss = f"({r['issue']})" if r.get("issue") else ""
                pg = f":{r['page']}" if r.get("page") else ""
                s = f"{au} ({yr}) {title}{end} {v}{vol}{iss}{pg}"
                if r.get("doi"): s += f". https://doi.org/{r['doi']}"
            items.append((n, s))
        return items

    def assert_all_known(self):
        return all(k in self.db for k in self.order)


# registry titles that are abbreviated in Crossref metadata; the full titles were verified against the DOI landing record / OpenAlex
FULL_TITLES = {
    "vanschoren2014openml": "OpenML: networked science in machine learning",
    "goldberger2000physionet": "PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals",
    "globerson2006nightmare": "Nightmare at test time: robust learning by feature deletion",
    "chen2016xgboost": "XGBoost: a scalable tree boosting system",
    "vanbuuren2011mice": "mice: multivariate imputation by chained equations in R",
}

VENUE_FIX = {"ke2017lightgbm": "Advances in Neural Information Processing Systems", "chen2016xgboost": "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining"}
