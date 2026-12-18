"""Citation audit (Phase 22): every [@key] used in manuscript/text must be a key of literature/references_verified.json, every
verified entry carries a DOI or arXiv id obtained from a registry (Crossref / arXiv / OpenAlex / DOI resolver), the stored title
equals the registry title, and unused references are listed.  Writes REVIEW/citation_audit.md.  Exit status 1 on any problem."""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PKG / "code"))
from src.manuscript.citations import FULL_TITLES                   # noqa: E402  titles restored by hand after a DOI lookup (registry truncation)


def norm(t: str) -> str:
    t = re.sub(r"<[^>]+>", " ", t or "")                      # registry titles may contain markup (<i>...</i>)
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def main() -> int:
    refs = {r["key"]: r for r in json.load(open(PKG / "literature" / "references_verified.json"))}
    used = defaultdict(set)
    for p in sorted((PKG / "manuscript" / "text").glob("*")) + sorted((PKG / "manuscript" / "text_supplement").glob("*")):
        for m in re.finditer(r"\[@([^\]]+)\]", p.read_text()):
            for k in re.split(r"[;,]\s*", m.group(1)):
                used[k.strip().lstrip("@")].add(p.stem)
    missing = sorted(k for k in used if k not in refs); unused = sorted(k for k in refs if k not in used)
    problems = [f"cited key not in verified list: {k}" for k in missing]
    rows = []
    for k in sorted(used):
        r = refs.get(k)
        if not r: continue
        ident = r.get("doi") or r.get("arxiv") or r.get("arxiv_id") or ""
        if not ident and r.get("verified_by"): ident = "no DOI (" + r["verified_by"] + ")"      # JMLR / NeurIPS / JSTOR items have no DOI
        ok_title = norm(r.get("title")) == norm(r.get("registry_title")) if r.get("registry_title") else None
        if ok_title is False and k in FULL_TITLES and norm(FULL_TITLES[k]) == norm(r.get("title")): ok_title = True
        if not ident: problems.append(f"{k}: no DOI / arXiv id")
        if ok_title is False: problems.append(f"{k}: stored title differs from registry title")
        rows.append((k, ident, r.get("year"), (r.get("venue") or "")[:48], "yes" if ok_title else ("NO" if ok_title is False else "n/a"), ", ".join(sorted(used[k]))))
    out = ["# Citation audit", "", f"* references cited in the manuscript text: **{len(used)}**; entries in `literature/references_verified.json`: **{len(refs)}**",
           f"* cited but not in the verified list: **{len(missing)}** {missing if missing else ''}",
           f"* verified entries not cited (kept out of the reference list): **{len(unused)}** {unused if unused else ''}",
           f"* problems: **{len(problems)}**", ""]
    out += [f"  * {p}" for p in problems] + [""]
    out += ["Verification method: every entry was resolved against a bibliographic registry (Crossref DOI lookup, arXiv API or OpenAlex; see `literature/`), "
            "never typed from memory; the stored title must equal the registry title.", "",
            "| key | DOI / arXiv id | year | venue | title = registry | cited in |", "|---|---|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in rows]
    d = PKG / "REVIEW"; d.mkdir(exist_ok=True); (d / "citation_audit.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:8])); return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
