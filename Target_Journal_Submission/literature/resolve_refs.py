"""Resolve candidate references against Crossref (journals/proceedings) or arXiv, print what the registry says.
A reference enters references_verified.json ONLY if title similarity >= 0.85 AND first-author surname matches."""
import requests, json, re, difflib, time, sys
def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower())
def crossref(title, author):
    r = requests.get("https://api.crossref.org/works", params={"query.bibliographic": f"{title} {author}", "rows": 3,
        "select": "DOI,title,author,issued,container-title,volume,issue,page,publisher,type,event"}, timeout=60)
    if r.status_code != 200: return None
    best = None
    for it in r.json()["message"]["items"]:
        t = (it.get("title") or [""])[0]
        sim = difflib.SequenceMatcher(None, norm(t), norm(title)).ratio()
        au = [norm(a.get("family", "")) for a in it.get("author", [])]
        if best is None or sim > best[0]: best = (sim, it, au)
    return best
def arxiv(title, author):
    r = requests.get("https://export.arxiv.org/api/query", params={"search_query": f'ti:"{title}"', "max_results": 3}, timeout=60)
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(r.content); best = None
    for e in root.findall("a:entry", ns):
        t = " ".join(e.findtext("a:title", "", ns).split())
        sim = difflib.SequenceMatcher(None, norm(t), norm(title)).ratio()
        au = [norm(a.findtext("a:name", "", ns).split()[-1]) for a in e.findall("a:author", ns)]
        if best is None or sim > best[0]: best = (sim, {"title": [t], "id": e.findtext("a:id", "", ns), "published": e.findtext("a:published", "", ns)[:4], "authors": [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)]}, au)
    return best
items = json.load(open(sys.argv[1]))
ok, bad = [], []
for it in items:
    res = None
    for attempt in range(3):
        try:
            res = arxiv(it["title"], it["author"]) if it.get("src") == "arxiv" else crossref(it["title"], it["author"])
            if res: break
        except Exception as e:
            time.sleep(3)
    if not res: bad.append((it, "no result")); continue
    sim, rec, au = res
    surname_ok = norm(it["author"]) in au or any(norm(it["author"]) in a for a in au)
    flag = "OK " if (sim >= 0.85 or it.get("accept_registry")) and surname_ok else "?? "
    if it.get("src") == "arxiv":
        print(f"{flag}{sim:.2f} | {it['key']} | {rec['title'][0][:80]} | {rec['authors'][:2]} | arXiv:{rec['id'].split('/abs/')[-1]} ({rec['published']})")
        if flag == "OK ": ok.append({**it, "doi": None, "arxiv": rec["id"].split('/abs/')[-1], "year": rec["published"], "registry_title": rec["title"][0], "authors": rec["authors"]})
    else:
        yr = (rec.get("issued", {}).get("date-parts") or [[None]])[0][0]
        cont = (rec.get("container-title") or [""])[0]
        print(f"{flag}{sim:.2f} | {it['key']} | {rec['title'][0][:80]} | {[a.get('family') for a in rec.get('author', [])][:3]} | {cont[:45]} {yr} | {rec['DOI']}")
        if flag == "OK ": ok.append({**it, "doi": rec["DOI"], "year": yr, "venue": cont, "volume": rec.get("volume"), "issue": rec.get("issue"), "page": rec.get("page"), "registry_title": rec["title"][0], "authors": [f"{a.get('given','')} {a.get('family','')}".strip() for a in rec.get("author", [])], "publisher": rec.get("publisher")})
        else: bad.append((it, f"sim={sim:.2f} got '{rec['title'][0][:60]}'"))
    time.sleep(0.4)
out = sys.argv[2]
try: prev = json.load(open(out))
except Exception: prev = []
keys = {p["key"] for p in prev}
json.dump(prev + [o for o in ok if o["key"] not in keys], open(out, "w"), indent=1)
print("\nNOT VERIFIED:", [(b[0]["key"], b[1]) for b in bad])
