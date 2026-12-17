# Review round 8 — writing, presentation and journal fit

**Reviewer persona.** Associate editor of a computer-and-information-sciences journal checking scope, structure, length, figure/table quality and reference hygiene before sending to reviewers.
**Method.** Full read of the resolved text; rendered the DOCX to PDF (LibreOffice) and inspected contact sheets of the pages; reran the citation audit.

| # | Finding | Severity | Verdict | Action |
|---|---|---|---|---|
| 8.1 | **Author guidelines of the target journal could not be read** (login redirect), so required structure, length, reference style, highlights and cover-page items are unverified. | Major | **Cannot be fixed from here.** | The manuscript uses a neutral numbered style, an unstructured abstract of 214 words and eight keywords; the final audit lists "check the journal's current author guidelines" as a mandatory author step. |
| 8.2 | Length: about 8,200 words of body text (tables excluded), 16 tables, 12 figures (39 pages in the DOCX render, line-numbered), 57 references. A journal in this class may expect a shorter paper. | Moderate | **Valid.** | The appendix (Tables 5–16 and Figures 8–12) is separated so the author can move it to the supplementary file; no content was cut. |
| 8.3 | Scope fit. The paper is a machine-learning robustness study on clinical and tabular data. | Minor | **Plausible fit** for a computer-and-information-sciences journal; scope statement of the journal was verified earlier only through mirrors, see `journal_selection/journal_verification.md`. |
| 8.4 | Fig. 9 caption said "seed 11, 23, 37, 41, 59, first seed shown". | Minor | **Fixed** ("first seed, 11, shown"). |
| 8.5 | A sentence began with a lower-case "nine". | Minor | **Fixed.** |
| 8.6 | Mixed minus signs. | Minor | **Fixed** (typographic minus everywhere). |
| 8.7 | Figures: label collisions, unreadable critical-difference diagram, misleading error bars on cross-direction means, ill-chosen x-axes in the robustness figure. | Major (earlier) | **Fixed earlier**; every figure re-inspected after the final regeneration. |
| 8.8 | The title is long (about 30 words). | Minor | **Left as is**: it states the question, the design and the scope; the running title is short. The author may shorten it. |
| 8.9 | References: 57 cited, all verified (DOI or OpenAlex match); two verified but uncited entries remain in the registry (Delong 1988; Niculescu-Mizil 2005). | Minor | **Checked** by `code/scripts/audit_citations.py` (0 problems). |
| 8.10 | Placeholders: author names, affiliations, competing interests, author contributions, funding confirmation. | Major (for submission) | **Intentional.** | Cannot be invented. Listed in the final audit as blocking until the submitting author completes them. |

**Residual risk after round 8.** Journal-specific formatting is the main unverifiable item. Prose is consistent and hedged; the negative framing is explicit in title, abstract and conclusion.
