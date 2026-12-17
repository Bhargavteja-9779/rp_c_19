import requests, sys, textwrap, time
def abstract(w):
    inv = w.get("abstract_inverted_index")
    if not inv: return ""
    pos = {}
    for k, v in inv.items():
        for p in v: pos[p] = k
    return " ".join(pos[i] for i in sorted(pos))
def search(q, n=6, since="2019-01-01", full=True):
    r = requests.get("https://api.openalex.org/works", params={"search": q, "filter": f"from_publication_date:{since}", "per-page": n,
        "select": "title,publication_year,cited_by_count,doi,primary_location,abstract_inverted_index"}, timeout=60)
    j = r.json()
    print(f"\n#### {q}  [hits {j['meta']['count']}]")
    for w in j["results"]:
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        print(f"- {w['publication_year']} | cit {w['cited_by_count']} | {w['title'][:120]} | {str(src)[:35]} | {w.get('doi')}")
        if full:
            a = abstract(w)
            print(textwrap.fill(a[:520], 150, initial_indent="    ", subsequent_indent="    "))
    time.sleep(0.3)
for q in sys.argv[1:]:
    search(q)
