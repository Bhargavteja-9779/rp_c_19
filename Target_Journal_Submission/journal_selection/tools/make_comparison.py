import json, glob
pub = {  # publisher / family (from DOI prefix or publisher site); JIF only where a source was actually retrieved
 "Briefings in Bioinformatics":("Oxford UP","7.3 (2025; OUP journal page via search snippet)"),
 "Bioinformatics":("Oxford UP","n/c"),"JAMIA":("Oxford UP","7.1 (2025; AMIA/OUP statement via search snippet)"),
 "GigaScience":("Oxford UP","n/c"),"Bioinformatics Advances":("Oxford UP","n/c"),"Database (Oxford)":("Oxford UP","n/c"),
 "Nucleic Acids Research":("Oxford UP","n/c"),"Brain Communications":("Oxford UP","n/c"),"Eur Heart J Digit Health":("Oxford UP","n/c"),
 "Computers in Biology and Medicine":("Elsevier","n/c"),"Journal of Biomedical Informatics":("Elsevier","n/c"),
 "Artificial Intelligence in Medicine":("Elsevier","n/c"),"Computer Methods and Programs in Biomedicine":("Elsevier","n/c"),
 "Neural Networks":("Elsevier","n/c"),"Medical Image Analysis":("Elsevier","n/c"),"Patterns (Cell Press)":("Cell Press","n/c"),
 "iScience":("Cell Press","n/c"),"Heliyon":("Cell Press/Elsevier","n/c"),"Scientific Reports":("Springer Nature","n/c"),
 "Communications Medicine":("Springer Nature","n/c"),"JMIR Medical Informatics":("JMIR Publications","n/c"),"J Med Internet Res":("JMIR Publications","n/c"),
 "PLOS ONE":("PLOS","n/c"),"PLOS Computational Biology":("PLOS","n/c"),"Digital Health (SAGE)":("SAGE","n/c"),"J Imaging Inform Med":("Springer Nature","n/c"),
 "Frontiers in Neuroscience":("Frontiers","n/c"),"Frontiers in Public Health":("Frontiers","n/c"),"Frontiers in Medicine":("Frontiers","n/c"),
 "Frontiers in Genetics":("Frontiers","n/c"),"Frontiers in Neuroinformatics":("Frontiers","n/c"),
 "Sensors (MDPI reference only)":("MDPI (excluded by brief; calibration only)","n/c"),
 "J King Saud Univ CIS (Springer)":("Springer Nature (Crossref: Springer-Verlag)","6.4 (mirror wos-journal.info; year not shown)"),
}
rows = []
for f in sorted(glob.glob("data/accept_*.jsonl")):
    for l in open(f):
        d = json.loads(l)
        if d.get("n", 0) >= 30: rows.append(d)
seen = {}
for d in rows: seen[d["journal"]] = d
rows = sorted(seen.values(), key=lambda d: d["median_days"])
out = ["# Journal comparison — measured submission-to-acceptance (article-level metadata)\n",
 "Method: for every journal, all research articles whose *accepted* date lies in 2025-07-01 … 2026-11-30 and that carry both a *received* and an *accepted* date were taken from PubMed `<History>` (PubMed-indexed journals) or Crossref `assertion` fields (Springer Nature, Wiley, T&F, ACM). Interval = accepted − received (calendar days). `tools/measure_acceptance.py` reproduces every number (`data/accept_*.jsonl` are the raw outputs).",
 "Caveats: (i) includes author revision time; (ii) survivorship — only accepted papers are visible; (iii) 'received' is the original submission date recorded by the publisher; (iv) publishers that do not deposit these dates (Elsevier non-PubMed journals, IEEE, SAGE non-PubMed, IOP, Frontiers via Crossref) could not be measured and were NOT assumed fast or slow; (v) JIF/quartile values are only listed where a source was retrieved — 'n/c' = not collected, not 'unknown to exist'.\n",
 "| Journal | Publisher | JIF (source) | n | median d | IQR d | share ≤72 d | share ≤60 d |", "|---|---|---|---|---|---|---|---|"]
for d in rows:
    p, jif = pub.get(d["journal"], ("(see journal)", "n/c"))
    out.append(f"| {d['journal']} | {p} | {jif} | {d['n']} | {d['median_days']:.0f} | {d['p25']}–{d['p75']} | {100*d['share_le_72d']:.0f}% | {100*d['share_le_60d']:.0f}% |")
out += ["\nJournals with no usable received/accepted metadata (could not be measured): Elsevier non-PubMed journals (e.g., Expert Systems with Applications — Elsevier Journal Insights figure of 147 days submission-to-acceptance reported only via a third-party page, unverified), IEEE JBHI/TNSRE/Access, IOP journals, Frontiers titles via Crossref, J. Computational Design and Engineering (OUP), Artificial Intelligence Review.\n"]
open("journal_comparison.md", "w").write("\n".join(out))
print("\n".join(out[:12]))
print(len(rows), "journals tabulated")
