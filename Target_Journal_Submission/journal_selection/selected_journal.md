# Selected target journal

**TARGET JOURNAL:** Journal of King Saud University – Computer and Information Sciences (JKSU-CIS)
**PUBLISHER:** Springer Nature (Crossref journal record: "Springer-Verlag"; DOI prefix 10.1007/s44443-…; journal moved from Elsevier hosting to Springer in 2025 – older web snippets that say "Elsevier" are outdated)
**ISSN / eISSN:** 1319-1578 / 2213-1248 (Crossref)
**JCR STATUS:** Indexed in SCIE (source: wos-journal.info mirror — *not* the Clarivate JCR site, which is paywalled and not reachable here)
**JCR QUARTILE:** Q1 is *inferred*, not read from JCR: the mirror lists category "COMPUTER SCIENCE, INFORMATION SYSTEMS" with a percentile rank of 84.6 % (any percentile ≥ 75 is Q1). **Unverified against Clarivate.**
**JOURNAL IMPACT FACTOR:** 6.4 (mirror, 5-year 6.0; JIF year not stated by the mirror). Other aggregators in the search results disagree (6.1; 8.8; 10.3) — the exact current JIF is therefore **unverified**; every figure found is > 6.
**JCR SUBJECT CATEGORY:** Computer Science, Information Systems (SCIE)
**VERIFIED REVIEW/DECISION TIMELINE:** Publisher-reported "submission to first decision" could **not** be retrieved (Springer journal pages redirect to a login). Not claimed.
**VERIFIED ACCEPTANCE TIMELINE (measured, not publisher-reported):** From Crossref `received`/`accepted` article-history fields (`tools/measure_acceptance.py`, raw data in `data/jksu_raw_dates.json`):

| Accepted window | n | median | IQR | share ≤ 72 d |
|---|---|---|---|---|
| 2025-07 → 2026-11 (all) | 1,348 | 74 d | 55–99 | 48.7 % |
| 2026 Q1 | 256 | 71 d | 52–100 | 53.1 % |
| 2026 Q2 | 293 | 68 d | 53–91 | 57.7 % |
| 2026 Q3 | 398 | 68 d | 53–92 | 55.8 % |
| 2026-01 → 2026-11 | 1,042 | **69 d** | 53–94 (p90 118) | **54.8 %** |
| (earlier) 2025 Q3 / Q4 | 163 / 143 | 88 / 92 d | | 30 % / 25 % |

**What this does and does not show.** The *typical* (median) 2026 submission-to-acceptance time is below the 72-day ceiling you set, but about 45 % of accepted papers took longer (p90 = 118 d), the interval includes the authors' own revision time, rejected papers are invisible, and the 2025 figures were 15–20 days slower — the speed-up is recent and may not persist. **No journal can guarantee ≤ 72 days for a specific submission; this one only gives the best measured odds among Q1-candidate, non-MDPI journals.**
**APC:** €1,790 / US$2,090 / £1,590 (journalsinsights.com mirror; the Springer page was not readable — verify before submission). Fully open access.
**SCOPE FIT:** Journal covers foundations and applications of computing (machine learning, security, healthcare informatics, information systems, tabular/time-series modelling are all represented in the latest Crossref listing: e.g. "BBAQ-MAS … robust tabular ranking", "Duet-Diff … time series imputation", federated learning, intrusion/phishing detection, medical decision support).
**RESEARCH FIT:** A rigorous, reproducible study of robustness of tabular/clinical-risk learners to deployment-site missingness shift (see ../manuscript) is within scope (machine learning + healthcare/IoT information systems).
**KEY AUTHOR GUIDELINES (as far as retrievable):** Springer Nature journal template; numbered sections; structured abstract not mandatory; Springer "Declarations" block (funding, competing interests, ethics, data & code availability, author contributions); Springer Nature reference style (numeric/author-year per journal). The journal's own author-guideline page could not be fetched (login redirect) – **the manuscript follows the generic Springer Nature submission rules and must be re-checked against the live guidelines at submission.**
**KEY REJECTION RISKS:** (1) high submission volume (≈1,400 papers in 17 months) means editors screen for novelty and clear gains over strong baselines; (2) incremental-contribution objection; (3) unverified JIF/quartile; (4) scope drift: purely clinical papers can be redirected to medical journals.

**Why not the alternatives (full table: `journal_comparison.md`).** Measured medians for Oxford journals (Briefings in Bioinformatics 129 d, Bioinformatics 152 d, JAMIA 118 d, Bioinformatics Advances 126 d, Nucleic Acids Research 109 d), Elsevier PubMed-indexed titles (Computers in Biology & Medicine 139 d; JBI 149 d; AIIM 249 d) and other Springer Nature titles (Scientific Reports 138 d; Complex & Intelligent Systems 145 d; Journal of Big Data 238 d) are all above 72 d. Frontiers titles are fast (median 61–72 d) but the ones measured are not high-IF ML venues (their JIFs were not collected here). MDPI journals were excluded by the brief (MDPI *Sensors* was measured once purely as a calibration check of the method: 40 d, as widely reported).

## Calibration against the journal's recent output (added after the second user instruction)

`recent_papers_calibration.md` profiles all 1,093 items the journal published in 2026 (OpenAlex + Crossref): median 47 references (IQR 38–57), median abstract 219 words, median 4 authors; 90 % propose a new method, 67 % claim superiority, 16 % concern healthcare, 3 % missing data or shift, 2 % report a negative finding, 1 % mention pre-registration. The first version of the manuscript (a pre-registered negative-result study) was an outlier on method contribution and on style. The revised, two-stage manuscript adds a method-forward contribution (a source-only stress test and a masking recipe) and trims the abstract and reference list towards the journal's ranges, but remains a niche topic with a conditional result; `gap_analysis.md` lists what still differs. This is a description of what the journal has published, not a model of its editors' decisions, and it does not change the earlier finding that neither acceptance nor the 72-day ceiling can be guaranteed.
