#!/usr/bin/env python3
"""Calibrate the manuscript against the journal's recent output (descriptive, not a prediction of acceptance).

Input directory (downloaded, untrusted data; run with `python3 -I`):  raw_openalex_2026.json (OpenAlex works of ISSN 1319-1578 published since 2026-01-01)
and raw_crossref_2026.json (Crossref records of the same period, for exact reference counts).
Reads ../gap_analysis.md (hand-written text, appended as the last section).  Writes ../recent_papers_calibration.md and ../data/recent_papers_features.csv (DOI, title, date, counts and flags; no abstract text is stored).
usage: python3 -I calibrate_level.py <input_dir> <manuscript_md>"""
import csv, json, re, statistics as st, sys
from pathlib import Path

indir, ms = Path(sys.argv[1]), Path(sys.argv[2]); here = Path(__file__).resolve().parent.parent
oa = json.load(open(indir / "raw_openalex_2026.json")); cr = {x["DOI"].lower(): x for x in json.load(open(indir / "raw_crossref_2026.json"))}


def abstract_of(w):
    inv = w.get("abstract_inverted_index") or {}
    if not inv: return ""
    pos = sorted((p, t) for t, ps in inv.items() for p in ps); return " ".join(t for _, t in pos)


FLAGS = {
 "proposes a new method/framework": r"\b(we|this (paper|study|work|article)) (propose|proposes|introduce|introduces|present|presents|develop|develops|design|designs)\b|\bnovel\b|\bproposed (method|model|framework|approach)",
 "claims superiority (outperform / state-of-the-art / improvement)": r"outperform|state[- ]of[- ]the[- ]art|\bsota\b|superior|surpass|improv(e|es|ed|ement|ements)\b",
 "reports a percentage in the abstract": r"\d+(\.\d+)?\s?%",
 "survey / review": r"\b(survey|systematic review|literature review|scoping review|a review)\b",
 "empirical / benchmark / comparative study": r"\b(comparative|benchmark|empirical (study|evaluation|analysis)|we (evaluate|compare|benchmark)|systematic (evaluation|comparison))",
 "mentions a negative or null finding": r"negative result|null result|did not (improve|outperform|help)|no significant|not supported|fails to|failure mode",
 "pre-registration / hypotheses stated in advance": r"pre-?regist|hypothes",
 "healthcare / clinical data": r"\b(patient|patients|clinical|medical|healthcare|health care|hospital|disease|diagnos\w*|icu|ehr|sepsis|cancer)\b",
 "missing data / distribution shift": r"missing (data|values|ness)|imputation|distribution(al)? shift|domain shift|covariate shift|dataset shift|concept drift|out-of-distribution|\bood\b",
 "tabular / tree ensembles": r"tabular|gradient[- ]boost|xgboost|lightgbm|catboost|random forest|decision tree",
 "robustness / generalisation": r"robust|generali[sz]|transfer",
 "LLM / transformer / large model": r"\bllm|large language|transformer|foundation model|gpt|diffusion|\bbert\b",
 "deep learning (any)": r"deep learning|neural network|\bcnn\b|\blstm\b|attention",
 "federated / privacy / security": r"federated|privacy|intrusion|attack|malware|blockchain|phishing",
}
RX = {k: re.compile(v, re.I) for k, v in FLAGS.items()}


def profile(title, abstract):
    t = f"{title}. {abstract}"; return {k: bool(r.search(t)) for k, r in RX.items()}


rows = []
for w in oa:
    doi = (w.get("doi") or "").replace("https://doi.org/", "").lower(); ab = abstract_of(w); c = cr.get(doi, {})
    p = profile(w.get("title") or "", ab)
    rows.append({"doi": doi, "title": w.get("title") or "", "date": w.get("publication_date"), "references": c.get("references-count"), "abstract_words": len(ab.split()), "n_authors": len(w.get("authorships") or []), **{k: int(v) for k, v in p.items()}})
with open(here / "data" / "recent_papers_features.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)

# ---- our manuscript
txt = ms.read_text(); title = txt.split("\n", 1)[0].lstrip("# ").strip(); m = re.search(r"\*\*Abstract\*\* (.*?)\n", txt); our_abs = m.group(1) if m else ""
refs = len(re.findall(r"^\d+\. ", txt[txt.index("# References"):], re.M)); ours = profile(title, our_abs)

def pct_rank(vals, x): return 100.0 * sum(v <= x for v in vals) / len(vals)
R = [r["references"] for r in rows if r["references"] is not None]; A = [r["abstract_words"] for r in rows if r["abstract_words"] > 0]; N = len(rows)
q = lambda v, p: st.quantiles(v, n=100)[p - 1]
out = [f"# Calibration against the journal's recent output (descriptive)", "",
       f"Source: OpenAlex and Crossref records of all {N} items with publication date ≥ 2026-01-01 in ISSN 1319-1578 ({min(r['date'] for r in rows)} to {max(r['date'] for r in rows)}). "
       "Flags are keyword rules applied to title + abstract (a crude proxy, see the script `tools/calibrate_level.py`); the share of papers with a flag is a description of what the journal has recently published, **not** a model of what its editors accept, and nothing here predicts the decision on this manuscript.", "",
       "## Size and format", "",
       f"| Quantity | Journal, 2026 (n = {N}) | This manuscript |", "|---|---|---|",
       f"| References | median {st.median(R):.0f} (IQR {q(R,25):.0f}–{q(R,75):.0f}; 10th–90th percentile {q(R,10):.0f}–{q(R,90):.0f}) | {refs} (percentile {pct_rank(R, refs):.0f}) |",
       f"| Abstract words | median {st.median(A):.0f} (IQR {q(A,25):.0f}–{q(A,75):.0f}) | {len(our_abs.split())} (percentile {pct_rank(A, len(our_abs.split())):.0f}) |",
       f"| Authors per paper | median {st.median([r['n_authors'] for r in rows]):.0f} | placeholder (an AI agent cannot be an author) |", "",
       "## What kind of paper the journal published", "", "| Feature of title + abstract | Share of the journal's papers | This manuscript |", "|---|---|---|"]
for k in FLAGS:
    share = 100.0 * sum(r[k] for r in rows) / N; out.append(f"| {k} | {share:.0f}% ({sum(r[k] for r in rows)}) | {'yes' if ours[k] else 'no'} |")
nb = [r for r in rows if r["missing data / distribution shift"] + r["healthcare / clinical data"] + r["tabular / tree ensembles"] + r["robustness / generalisation"] >= 3]
nb2 = [r for r in rows if r["missing data / distribution shift"] and (r["tabular / tree ensembles"] or r["healthcare / clinical data"])]
out += ["", f"## Topical neighbours", "", f"Papers whose title/abstract match at least three of the four topic flags (missing data or shift, healthcare, tabular or trees, robustness): **{len(nb)}**; papers on missing data or shift together with tabular/tree models or healthcare data: **{len(nb2)}** ({100*len(nb2)/N:.1f}% of the journal's recent output).", ""]
for r in sorted(nb2, key=lambda r: -(r["missing data / distribution shift"] + r["healthcare / clinical data"] + r["tabular / tree ensembles"] + r["robustness / generalisation"]))[:12]:
    out.append(f"* {r['title']} — doi:{r['doi']} ({r['date']})")
gap = (here / "gap_analysis.md").read_text() if (here / "gap_analysis.md").exists() else "(gap_analysis.md missing)"
out += ["", "## Gap analysis (what a reader of the journal would expect versus what this manuscript delivers)", "", gap.strip()]
(here / "recent_papers_calibration.md").write_text("\n".join(out) + "\n"); print("\n".join(out[:40]))
