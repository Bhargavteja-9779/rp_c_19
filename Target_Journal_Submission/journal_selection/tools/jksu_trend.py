import sys, json, statistics as st, datetime as dt
sys.path.insert(0, ".")
import measure_acceptance as M
rows, seen = M.crossref("1319-1578")
rows = sorted(rows, key=lambda r: r[2])
json.dump([(d, r.isoformat(), a.isoformat()) for d, r, a in rows], open("../data/jksu_raw_dates.json", "w"))
print("n", len(rows), "of", seen)
def q(label, lo, hi):
    d = [(a - r).days for _, r, a in rows if lo <= a < hi]
    if d:
        d.sort(); print(label, "n=%d median=%.0f p25=%d p75=%d p90=%d <=72d=%.1f%%" % (len(d), st.median(d), d[len(d)//4], d[3*len(d)//4], d[int(.9*len(d))], 100*sum(x<=72 for x in d)/len(d)))
D = dt.date
for lab, lo, hi in [("2025Q3", D(2025,7,1), D(2025,10,1)), ("2025Q4", D(2025,10,1), D(2026,1,1)), ("2026Q1", D(2026,1,1), D(2026,4,1)), ("2026Q2", D(2026,4,1), D(2026,7,1)), ("2026Q3", D(2026,7,1), D(2026,10,1)), ("2026Oct-Nov", D(2026,10,1), D(2026,12,1))]:
    q(lab, lo, hi)
