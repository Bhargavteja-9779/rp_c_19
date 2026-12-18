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
SUPP = PKG_ROOT / "manuscript" / "text_supplement"
TITLE = "Habit or medicine? Which test-ordering clues should a hospital risk model trust?"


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
    front = {"title": TITLE, "running_title": "Habit or medicine in hospital risk models",
             "author_lines": ["[Author names, affiliations and corresponding-author e-mail: to be completed by the submitting author]"],
             "abstract_blocks": [("Abstract", abstract)],
             "keywords": "missing data; informative presence; distribution shift; multi-site learning; gradient boosting; clinical prediction; stress testing; data augmentation",
             "declarations": declarations}
    files = sorted(p for p in TEXT.glob("[0-9][0-9]_*.md"))
    supp_files = sorted(SUPP.glob("S[0-9][0-9]_*.md"))
    supp_front = {"title": "Supplementary material: " + TITLE, "running_title": "Supplementary material \u2013 Habit or medicine in hospital risk models",
                  "author_lines": ["[Author names, affiliations and corresponding-author e-mail: to be completed by the submitting author]"]}
    out = PKG_ROOT / "manuscript" / "Final_Manuscript.docx"
    info = build(cfg, facts, files, front, out, PKG_ROOT / "manuscript" / "Final_Manuscript.md", line_numbers=not a.no_line_numbers, access=access,
                 supp_files=supp_files, supp_front=supp_front, out_supp_docx=PKG_ROOT / "manuscript" / "Supplementary_Material.docx",
                 out_supp_md=PKG_ROOT / "manuscript" / "Supplementary_Material.md")
    body = "\n".join(re.sub(r"[#*_]", "", (TEXT / f.name).read_text()) for f in files)
    info["abstract_words"] = word_count(abstract); info["body_words_approx"] = word_count(resolve(body, facts, strict=False))
    sbody = "\n".join(re.sub(r"[#*_]", "", f.read_text()) for f in supp_files); info["supplement_words_approx"] = word_count(resolve(sbody, facts, strict=False))
    (PKG_ROOT / "manuscript" / "build_info.json").write_text(json.dumps(info, indent=1, default=str)); print(json.dumps({k: v for k, v in info.items() if k != "cited"}, default=str))


if __name__ == "__main__":
    main()
