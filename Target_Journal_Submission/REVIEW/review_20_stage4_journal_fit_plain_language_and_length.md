# Review round 20 — journal fit, plain-language framing and length

**Reviewer persona.** The associate editor of a computer-and-information-sciences journal who must decide quickly whether this is a readable paper or an archive of an audit.

| # | Objection | Verdict | Response and fix |
|---|---|---|---|
| 20.1 | "Four stages and nineteen amendments; I cannot follow the story." | **Restructured.** | Introduction, Methods and Results are now organised by three questions that a hospital data team would ask (will it break; one hospital; several hospitals). Stage 1 (mechanism-randomised masking, mask-transplant stress test, H1–H3) moved with its methods and results to Appendix A7; the long criteria paragraph for H1–H10 moved to Appendix A8; the stage-1 workflow figure moved with it. |
| 20.2 | "The title." | **Replaced.** | "Habit or medicine? Which test-ordering clues should a hospital risk model trust?" The earlier title named two acronyms. The new one is a plain question; it does not claim superiority. The abstract defines both words in two sentences. |
| 20.3 | "Real-world problem?" | **Reframed.** | The paper opens with an alert trained at hospital A and moved to hospital B, the diastolic-pressure example from the sepsis data (52% against 86% of ICU-hours) and a practical-consequences paragraph in six steps; the abstract is written in the same order. |
| 20.4 | "Abstract length." | **Trimmed.** | 249 words by the builder's count, about 30 above the median of recent JKSU-CIS papers (219); it must carry three questions and their results, and nothing was dropped that a verdict depends on. |
| 20.5 | "Length." | **Partly addressed.** | See the PDF page count in the final audit. The main text lost the stage-1 sections and the criteria paragraph and gained one section; the appendix gained A7–A9. The longest remaining items are the stage-2 dose–response and shape paragraphs, kept because they carry the by-construction objection. |
| 20.6 | "The words 'clue', 'habit' and 'medicine' are metaphors in a scientific paper." | **Accepted with a definition.** | Each is defined at first use (Introduction; Problem setting) in terms of the presence gap g_j, and the Methods use the symbol from then on. |
| 20.7 | "Journal scope." | **Unchanged assessment.** | Clinical tabular ML robustness remains at the edge of the journal's recent topics; the cover letter says so and does not claim a fit that the corpus calibration does not show. |
| 20.8 | "Claims versus evidence." | **Audited.** | `claim_audit.py`: 81 machine-checked claims (17 new for stage 4); all pass. Citation audit: 0 problems (one reference added: Benjamini–Hochberg). Unit tests: 38 pass. |

**Net effect of round 20:** new title, restructured sections, appendix placement; the abstract word count stays above the journal median and is listed as a residual weakness.
