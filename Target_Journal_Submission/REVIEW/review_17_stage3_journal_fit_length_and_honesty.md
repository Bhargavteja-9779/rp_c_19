# Review round 17 — journal fit, length and honesty of the three-stage story

**Reviewer persona.** The associate editor again, now looking at a three-stage paper with sixteen amendments.

| # | Objection | Verdict | Response |
|---|---|---|---|
| 17.1 | "Three stages and sixteen amendments read as a search for a positive result." | **Partly accepted.** | The paper states for each stage what was known when, which hypotheses failed (H1–H3, H4, H6, H8) and which expectations were missed (A13 NC3 ARS, A14 (i), A16 (ii)). The failed H8 and the failed permutation calibration are in the abstract. What the reader cannot check without the code is that the amendments were committed in time; the commit hashes of A11, A13, A14 and A16 are in the package history, and the pre-registration is not deposited with an independent registry (Limitations). |
| 17.2 | "The abstract is crowded." | **Trimmed to the essentials.** | 238 words; held-out result, failed calibration, floor diagnosis, natural-shift negative result and the scope limit are the only items. The journal median is 219 words. |
| 17.3 | "Too long." | **Partly addressed.** | Stage-3 detail (per-scenario held-out table, detection table, natural-shift table, policy table, threshold sensitivity) is in the appendix; the main text adds one section, two tables and one figure. Page limits are unknown; the appendix can move to supplementary files. |
| 17.4 | "Does the title still fit?" | **Checked.** | The title names the diagnostic and the recipe, not a claim of superiority; unchanged. |
| 17.5 | "Claims versus evidence." | **Audited.** | `claim_audit.py` now has 64 machine-checked claims (15 new for stage 3, including the failed-expectation and not-supported verdicts). All pass. |
| 17.6 | "No natural presence–label association is tested; the title promises more than the data show." | **Accepted.** | The abstract and Discussion say that natural associations were weak, that ABM did not help on natural shift and that ARS and ABM address association shift only. |
| 17.7 | "Citations." | **Re-run.** | Citation audit repeated after the text change (no new references were added in stage 3). |

**Net effect of round 17:** appendix placement, abstract trimming and the cover-letter update.
