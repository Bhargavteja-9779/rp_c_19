#!/usr/bin/env python3
"""Measure REAL submission->acceptance intervals from article-level metadata.

Sources (public, no credentials):
  * PubMed E-utilities  : <History> PubMedPubDate received / accepted
  * Crossref REST API   : assertion[name=received|accepted] (Springer Nature, Wiley, T&F, ACM ...)
Only articles whose *accepted* date falls in [WIN_START, WIN_END] are used so that the
statistic reflects current editorial practice. Output: one JSON line per journal.
"""
import sys, json, time, datetime as dt, statistics as st, re
import xml.etree.ElementTree as ET
import requests

WIN_START = dt.date(2025, 7, 1)
WIN_END = dt.date(2026, 11, 30)
S = requests.Session()

def get(url, params, tries=4):
    for k in range(tries):
        try:
            r = S.get(url, params=params, timeout=90)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(2 * (k + 1))
    return None

def pm_date(el):
    try:
        y = int(el.findtext("Year")); m = int(el.findtext("Month") or 1); d = int(el.findtext("Day") or 1)
        return dt.date(y, m, d)
    except Exception:
        return None

BAD_TYPES = {"Comment", "Editorial", "Published Erratum", "Letter", "News", "Retraction of Publication",
             "Retracted Publication", "Review", "Systematic Review", "Meta-Analysis", "Interview", "Biography",
             "Expression of Concern", "Introductory Journal Article", "Congress", "Corrected and Republished Article"}

def pubmed(issn, retmax=700):
    term = f'{issn}[IS] AND ("2025/07/01"[dp] : "2026/12/31"[dp])'
    r = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            {"db": "pubmed", "term": term, "retmax": retmax, "retmode": "json", "sort": "pub_date"})
    if r is None: return None, 0
    ids = r.json()["esearchresult"]["idlist"]
    total = int(r.json()["esearchresult"]["count"])
    out = []
    for i in range(0, len(ids), 150):
        time.sleep(0.4)
        rr = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                 {"db": "pubmed", "id": ",".join(ids[i:i + 150]), "retmode": "xml"})
        if rr is None: continue
        root = ET.fromstring(rr.content)
        for art in root.findall("PubmedArticle"):
            types = {t.text for t in art.findall(".//PublicationType")}
            if types & BAD_TYPES: continue
            h = {e.get("PubStatus"): pm_date(e) for e in art.findall(".//History/PubMedPubDate")}
            rec, acc = h.get("received"), h.get("accepted")
            if rec and acc and WIN_START <= acc <= WIN_END and acc >= rec:
                out.append((art.findtext(".//PMID"), rec, acc))
    return out, total

def parse_any(s):
    s = s.strip()
    for f in ("%Y-%m-%d", "%d %B %Y", "%d %b %Y", "%B %d, %Y"):
        try: return dt.datetime.strptime(s, f).date()
        except Exception: pass
    return None

def crossref(issn, rows=500):
    out = []; cursor = "*"; seen = 0
    while seen < 2000:
        r = get("https://api.crossref.org/works",
                {"filter": f"issn:{issn},from-pub-date:2025-07-01,type:journal-article", "rows": rows,
                 "select": "DOI,assertion,title", "cursor": cursor})
        if r is None: break
        m = r.json()["message"]; items = m["items"]
        if not items: break
        for it in items:
            a = {x.get("name"): x.get("value") for x in it.get("assertion", []) if x.get("name") in ("received", "accepted")}
            rec = parse_any(a.get("received", "")); acc = parse_any(a.get("accepted", ""))
            if rec and acc and WIN_START <= acc <= WIN_END and acc >= rec:
                out.append((it["DOI"], rec, acc))
        seen += len(items); cursor = m.get("next-cursor")
        if not cursor or len(items) < rows: break
    return out, seen

def summarize(name, issn, rows, total):
    if not rows:
        return {"journal": name, "issn": issn, "n": 0, "note": "no usable received/accepted metadata", "total_seen": total}
    d = sorted((a - r).days for _, r, a in rows)
    q = lambda p: d[min(len(d) - 1, int(p * (len(d) - 1) + 0.5))]
    return {"journal": name, "issn": issn, "n": len(d), "median_days": st.median(d), "mean_days": round(st.mean(d), 1),
            "p25": q(.25), "p75": q(.75), "p90": q(.9), "share_le_72d": round(sum(x <= 72 for x in d) / len(d), 3),
            "share_le_60d": round(sum(x <= 60 for x in d) / len(d), 3), "total_seen": total,
            "min": d[0], "max": d[-1]}

if __name__ == "__main__":
    # usage: measure_acceptance.py <pubmed|crossref> "<name>" <issn> [more triples...]
    src = sys.argv[1]; args = sys.argv[2:]
    for i in range(0, len(args), 2):
        name, issn = args[i], args[i + 1]
        rows, total = (pubmed if src == "pubmed" else crossref)(issn)
        res = summarize(name, issn, rows or [], total); res["source"] = src
        print(json.dumps(res), flush=True)
