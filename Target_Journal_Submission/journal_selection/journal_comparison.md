# Journal comparison — measured submission-to-acceptance (article-level metadata)

Method: for every journal, all research articles whose *accepted* date lies in 2025-07-01 … 2026-11-30 and that carry both a *received* and an *accepted* date were taken from PubMed `<History>` (PubMed-indexed journals) or Crossref `assertion` fields (Springer Nature, Wiley, T&F, ACM). Interval = accepted − received (calendar days). `tools/measure_acceptance.py` reproduces every number (`data/accept_*.jsonl` are the raw outputs).
Caveats: (i) includes author revision time; (ii) survivorship — only accepted papers are visible; (iii) 'received' is the original submission date recorded by the publisher; (iv) publishers that do not deposit these dates (Elsevier non-PubMed journals, IEEE, SAGE non-PubMed, IOP, Frontiers via Crossref) could not be measured and were NOT assumed fast or slow; (v) JIF/quartile values are only listed where a source was retrieved — 'n/c' = not collected, not 'unknown to exist'.

| Journal | Publisher | JIF (source) | n | median d | IQR d | share ≤72 d | share ≤60 d |
|---|---|---|---|---|---|---|---|
| Sensors (MDPI reference only) | MDPI (excluded by brief; calibration only) | n/c | 567 | 40 | 31–52 | 94% | 87% |
| Frontiers in Neuroscience | Frontiers | n/c | 475 | 61 | 43–88 | 61% | 48% |
| Frontiers in Public Health | Frontiers | n/c | 553 | 69 | 47–100 | 53% | 40% |
| Frontiers in Genetics | Frontiers | n/c | 536 | 69 | 49–105 | 53% | 40% |
| Frontiers in Medicine | Frontiers | n/c | 496 | 72 | 49–104 | 51% | 39% |
| J King Saud Univ CIS (Springer) | Springer Nature (Crossref: Springer-Verlag) | 6.4 (mirror wos-journal.info; year not shown) | 1348 | 74 | 55–99 | 49% | 32% |
| Frontiers in Neuroinformatics | Frontiers | n/c | 60 | 86 | 64–110 | 35% | 25% |
| J Imaging Inform Med | Springer Nature | n/c | 635 | 95 | 71–122 | 27% | 16% |
| Nucleic Acids Research | Oxford UP | n/c | 656 | 109 | 48–215 | 39% | 33% |
| JAMIA | Oxford UP | 7.1 (2025; AMIA/OUP statement via search snippet) | 301 | 118 | 82–156 | 18% | 14% |
| Eur Heart J Digit Health | Oxford UP | n/c | 196 | 118 | 91–161 | 10% | 4% |
| Advanced Intelligent Systems (Wiley) | (see journal) | n/c | 337 | 120 | 86–160 | 16% | 10% |
| GIScience & Remote Sensing (T&F) | (see journal) | n/c | 340 | 125 | 97–157 | 8% | 2% |
| Bioinformatics Advances | Oxford UP | n/c | 473 | 126 | 94–158 | 14% | 10% |
| Briefings in Bioinformatics | Oxford UP | 7.3 (2025; OUP journal page via search snippet) | 573 | 129 | 93–175 | 11% | 7% |
| BMC Bioinformatics | (see journal) | n/c | 557 | 133 | 97–199 | 11% | 6% |
| Cybersecurity (Springer Open) | (see journal) | n/c | 228 | 134 | 99–183 | 10% | 5% |
| J Cheminformatics | (see journal) | n/c | 284 | 136 | 108–174 | 5% | 2% |
| Journal of Cheminformatics | (see journal) | n/c | 284 | 136 | 108–174 | 5% | 2% |
| Scientific Reports | Springer Nature | n/c | 640 | 138 | 95–199 | 13% | 8% |
| Computers in Biology and Medicine | Elsevier | n/c | 564 | 138 | 84–219 | 17% | 10% |
| Applied Artificial Intelligence (T&F) | (see journal) | n/c | 31 | 140 | 100–207 | 6% | 3% |
| Complex & Intelligent Systems | (see journal) | n/c | 539 | 145 | 101–222 | 8% | 4% |
| Int J Digital Earth (T&F) | (see journal) | n/c | 439 | 146 | 114–187 | 3% | 1% |
| J Med Internet Res | JMIR Publications | n/c | 519 | 146 | 98–202 | 17% | 14% |
| Journal of Biomedical Informatics | Elsevier | n/c | 214 | 148 | 115–187 | 3% | 1% |
| Bioinformatics | Oxford UP | n/c | 593 | 152 | 111–198 | 9% | 8% |
| J Cloud Computing (Springer) | (see journal) | n/c | 256 | 156 | 73–258 | 24% | 19% |
| J Intelligent Manufacturing (Springer) | (see journal) | n/c | 387 | 158 | 121–216 | 6% | 3% |
| Digital Health (SAGE) | SAGE | n/c | 581 | 159 | 123–198 | 3% | 2% |
| Intl J Intelligent Systems (Wiley) | (see journal) | n/c | 149 | 161 | 119–221 | 6% | 3% |
| Expert Systems (Wiley) | (see journal) | n/c | 380 | 163 | 104–257 | 11% | 7% |
| Scientific Data (Nature) | (see journal) | n/c | 1825 | 163 | 124–222 | 4% | 2% |
| Scientific Data | (see journal) | n/c | 1825 | 163 | 124–222 | 4% | 2% |
| npj Digital Medicine | (see journal) | n/c | 1659 | 165 | 115–231 | 9% | 6% |
| BMC Med Inform Decis Mak | (see journal) | n/c | 890 | 166 | 105–295 | 10% | 6% |
| Visual Computing Ind Biomed Art | (see journal) | n/c | 40 | 166 | 119–202 | 2% | 0% |
| Patterns (Cell Press) | Cell Press | n/c | 93 | 167 | 136–209 | 2% | 2% |
| Database (Oxford) | Oxford UP | n/c | 74 | 167 | 130–225 | 1% | 1% |
| Computer Methods and Programs in Biomedicine | Elsevier | n/c | 586 | 174 | 128–234 | 3% | 1% |
| PLOS ONE | PLOS | n/c | 585 | 179 | 120–255 | 7% | 3% |
| JMIR Medical Informatics | JMIR Publications | n/c | 556 | 184 | 135–238 | 8% | 7% |
| GigaScience | Oxford UP | n/c | 109 | 198 | 136–252 | 12% | 9% |
| PLOS Computational Biology | PLOS | n/c | 628 | 198 | 145–278 | 1% | 1% |
| Machine Learning (Springer) | (see journal) | n/c | 354 | 204 | 154–312 | 2% | 1% |
| iScience | Cell Press | n/c | 632 | 206 | 142–273 | 3% | 2% |
| Communications Engineering (Nature) | (see journal) | n/c | 359 | 211 | 159–279 | 3% | 2% |
| Communications Engineering | (see journal) | n/c | 359 | 211 | 159–279 | 3% | 2% |
| Neural Networks | Elsevier | n/c | 645 | 219 | 165–290 | 1% | 0% |
| Brain Communications | Oxford UP | n/c | 623 | 221 | 170–283 | 1% | 1% |
| Geo-spatial Information Science (T&F) | (see journal) | n/c | 337 | 222 | 164–323 | 1% | 1% |
| Int J Production Research | (see journal) | n/c | 698 | 225 | 163–299 | 1% | 1% |
| Communications Biology | (see journal) | n/c | 1840 | 228 | 175–304 | 1% | 1% |
| Medical Image Analysis | Elsevier | n/c | 579 | 236 | 168–324 | 0% | 0% |
| Journal of Big Data | (see journal) | n/c | 353 | 238 | 166–350 | 1% | 1% |
| Applied Intelligence | (see journal) | n/c | 764 | 238 | 170–336 | 2% | 1% |
| WIREs Data Mining Knowl Discov (Wiley) | (see journal) | n/c | 109 | 239 | 138–325 | 6% | 5% |
| Nature Communications | (see journal) | n/c | 744 | 241 | 174–317 | 2% | 2% |
| Artificial Intelligence in Medicine | Elsevier | n/c | 201 | 249 | 150–365 | 0% | 0% |
| Neural Computing and Applications | (see journal) | n/c | 1160 | 252 | 174–362 | 1% | 0% |
| Data Mining and Knowledge Discovery | (see journal) | n/c | 166 | 258 | 155–388 | 5% | 4% |
| Communications Medicine | Springer Nature | n/c | 631 | 263 | 199–359 | 1% | 1% |
| Genome Biology | (see journal) | n/c | 683 | 269 | 196–381 | 1% | 0% |
| Cognitive Computation | (see journal) | n/c | 182 | 271 | 169–418 | 6% | 3% |
| Knowledge and Information Systems | (see journal) | n/c | 393 | 275 | 186–410 | 2% | 1% |
| Computational Intelligence (Wiley) | (see journal) | n/c | 148 | 276 | 185–420 | 3% | 2% |
| Statistics in Medicine (Wiley) | (see journal) | n/c | 620 | 276 | 212–365 | 2% | 2% |
| ACM Trans Intelligent Systems and Technology | (see journal) | n/c | 234 | 296 | 212–395 | 2% | 2% |
| Humanities Soc Sci Commun | (see journal) | n/c | 1666 | 298 | 232–383 | 0% | 0% |
| Journal of Forecasting (Wiley) | (see journal) | n/c | 227 | 327 | 189–458 | 8% | 7% |
| ACM TKDD | (see journal) | n/c | 203 | 332 | 248–431 | 2% | 2% |
| Technometrics (T&F) | (see journal) | n/c | 80 | 335 | 266–460 | 0% | 0% |

Journals with no usable received/accepted metadata (could not be measured): Elsevier non-PubMed journals (e.g., Expert Systems with Applications — Elsevier Journal Insights figure of 147 days submission-to-acceptance reported only via a third-party page, unverified), IEEE JBHI/TNSRE/Access, IOP journals, Frontiers titles via Crossref, J. Computational Design and Engineering (OUP), Artificial Intelligence Review.
