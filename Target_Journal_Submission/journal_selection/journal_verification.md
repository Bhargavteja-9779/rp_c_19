# Journal verification log (what was verified, how, and what is still unverified)

| Item | Status | Evidence / reason |
|---|---|---|
| Publisher = Springer Nature | **Verified** | Crossref journal record `GET /journals/1319-1578` → publisher "Springer-Verlag"; DOIs 10.1007/s44443-… ; 3,447 DOIs total, 1,592 current |
| ISSN / eISSN | **Verified** | Crossref |
| SCIE indexing | Partly verified | wos-journal.info mirror only ("SCIE – Science Citation Index Expanded"; status "Active"); another aggregator listed only Scopus/DOAJ in the portion read |
| JCR quartile (Q1) | **Unverified** (inferred) | Clarivate JCR is paywalled; mirror gives category percentile rank 84.6 % ⇒ Q1 by definition, if the mirror is correct |
| Journal Impact Factor | **Unverified** | mirror: 6.4; other aggregators 6.1 / 8.84 / 10.26; no JCR access |
| JCR category | Mirror only | Computer Science, Information Systems |
| Publisher-reported first-decision / acceptance time | **Unverified** | Springer pages redirect to login (HTTP 303 → idp.springer.com); ScienceDirect Journal-Insights pages return HTTP 403 |
| Measured submission-to-acceptance | **Verified (own measurement)** | 1,348 papers, see selected_journal.md; reproducible with `tools/measure_acceptance.py` |
| APC | Unverified | single mirror (journalsinsights.com) |
| Integrity concerns | No evidence found | Web search found no retractions/delisting specific to this journal (2024–2025); Springer retractions found were for *other* journals' guest-edited issues. Absence of evidence ≠ clean record — check Retraction Watch/Crossref retractions before submission. |
| Author guidelines | **Not retrievable** | login redirect; generic Springer Nature rules used |
| Acceptance *rate* | **Not available** | not claimed anywhere in this package |

Method note: the measurement approach was sanity-checked on a journal with a well-known fast pipeline (MDPI *Sensors*, median 40 d, calibration only) and on Elsevier-indexed journals whose publisher-reported numbers are public in third-party mirrors (Expert Systems with Applications: 147 d reported; our PubMed-based numbers for comparable Elsevier titles are 139–249 d, i.e. the same range).
