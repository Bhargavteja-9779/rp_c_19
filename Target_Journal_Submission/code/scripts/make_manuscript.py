#!/usr/bin/env python3
"""Build manuscript/Final_Manuscript.docx (+ .md twin) from manuscript/text/*.md and the result files.

Usage:  python scripts/make_manuscript.py [--no-line-numbers]
Fails loudly if a placeholder, citation key, figure or table is missing.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.manuscript.build import build
from src.manuscript.facts import static_facts
from src.manuscript.results_access import ResultsAccess
from src.utils import PKG_ROOT, load_config

TEXT = PKG_ROOT / "manuscript" / "text"
TITLE = ("Does randomising the missingness mechanism during training protect tree-ensemble risk models against measurement-pattern shift? "
         "A pre-registered evaluation on natural and injected shift")


def word_count(s: str) -> int:
    return len(re.findall(r"\b[\w'’-]+\b", re.sub(r"\[[^\]]*\]", "", s)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--no-line-numbers", action="store_true"); a = ap.parse_args()
    cfg = load_config(None, "full"); facts = static_facts(cfg); access = ResultsAccess(cfg)
    from src.manuscript.facts import resolve
    abstract = resolve((TEXT / "00_abstract.txt").read_text().strip(), facts, access=access)
    decl = (TEXT / "99_declarations.txt").read_text()
    sections = [s.strip() for s in re.split(r"^## ", decl, flags=re.M) if s.strip()]
    declarations = [("Declarations", "")] + [tuple(s.split("\n", 1)) for s in sections]
    declarations = [(h.strip(), b.strip()) for h, b in declarations]
    front = {"title": TITLE, "running_title": "Mechanism-randomised masking under measurement shift",
             "author_lines": ["[Author names, affiliations and corresponding-author e-mail: to be completed by the submitting author]"],
             "abstract_blocks": [("Abstract", abstract)],
             "keywords": "missing data; distribution shift; informative missingness; gradient boosting; clinical prediction; external validation; sepsis; robustness",
             "declarations": declarations}
    files = sorted(p for p in TEXT.glob("[0-9][0-9]_*.md"))
    out = PKG_ROOT / "manuscript" / "Final_Manuscript.docx"
    info = build(cfg, facts, files, front, out, PKG_ROOT / "manuscript" / "Final_Manuscript.md", line_numbers=not a.no_line_numbers, access=access)
    body = "\n".join(re.sub(r"[#*_]", "", (TEXT / f.name).read_text()) for f in files)
    info["abstract_words"] = word_count(abstract); info["body_words_approx"] = word_count(resolve(body, facts, strict=False))
    (PKG_ROOT / "manuscript" / "build_info.json").write_text(json.dumps(info, indent=1, default=str)); print(json.dumps({k: v for k, v in info.items() if k != "cited"}, default=str))


if __name__ == "__main__":
    main()
