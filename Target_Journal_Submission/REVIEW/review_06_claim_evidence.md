# Review round 6 — claim–evidence consistency

**Reviewer persona.** Meticulous methods editor who reads every sentence of Abstract, Results, Discussion and Conclusion and asks "which file produced this number, and does the sentence say no more than the number?".
**Method.** (a) Resolved manuscript read line by line against `results/*.json|csv` (numbers are inserted by placeholders, so the check is about wording); (b) new script `code/scripts/claim_audit.py` tests 28 factual claims against the released result files and writes `REVIEW/claim_evidence_audit.md`.

| # | Finding | Severity | Verdict | Action |
|---|---|---|---|---|
| 6.1 | Results said MTRS "removes" association shifts only because they are "label-informative"; in fact SC3 and SC4 also *reduce* missingness at deployment (target observed more often), which MTRS can never simulate (it only adds missingness). The stated reason for the blindness was incomplete. | Major | **Valid. Wrong explanation.** | **Fixed** in Methods (MTRS "only ever simulates additional missingness"), Results, Discussion, Limitations and abstract ("under rate *increases*"). |
| 6.2 | "The rate component is a minor part of the loss" on N1: the audit shows 32% of the loss in A→B (0.0108 of 0.0340) and 4% in B→A. "Minor" was too strong for A→B. | Moderate | **Valid.** | **Fixed.** The sentence now reports both shares (placeholders) and "in B→A almost all of it" is attributed to something other than rates; the claim-audit threshold encodes the same limits. |
| 6.3 | "In every scenario GB-MCAR is within 0.02 of GB-MRM": true only for scenario means (largest 0.0168); unit differences reach 0.08. | Moderate | **Valid.** | **Fixed**: Discussion now says "in the mean of each of the seven scenarios". |
| 6.4 | A claim that "MCAR-only masking was sufficient in all twelve tasks" had been written and was not supported. | Moderate | **Removed earlier** and replaced by the scenario-level statement. |
| 6.5 | "Significantly better than eight of the nine baselines" is a unit-level result. Under dataset-level resampling it holds for seven (not GB-impute, not GB-MCAR). | Major | **Valid (found jointly with round 2).** | **Fixed**: Results paragraph "Cluster-level sensitivity (post hoc)". |
| 6.6 | The causal sentence "[presence features] loses most of the gain, because the model can again rely on the signal that deployment destroys" was an untested mechanism. | Minor | **Valid.** | **Fixed**: "plausibly … (not tested separately)". |
| 6.7 | Recipe for the scenario sentence "SC2/SC5: no method differs by > 0.01" was too broad. | Minor | **Fixed earlier** (restricted to GB-MRM and GB-MCAR versus GB-native). |
| 6.8 | Sign style (hyphen vs minus), "−0.0070" vs "-0.0070". | Minor | **Fixed**: one typographic minus for every inserted number and every table cell. |
| 6.9 | The abstract states "None of the three pre-registered hypotheses was supported". | — | **Checked**: H1 contradicted on N1/N3 and nominally on C, not supported on N2; H2 and H3 not supported (audit rows H1-N1, H2, H3, N2-no-holm). |

**Machine check.** `python code/scripts/claim_audit.py` → 28/28 claims pass against the final result files (exit code non-zero if any fails). The audit can fail: the first draft of the rate-component claim failed its own threshold once the claim was made precise (finding 6.2).

**Residual risk after round 6.** Wording around hypothesis verdicts is deliberately conservative ("not supported" vs "contradicted"). Hand-written numbers that do not use placeholders remain in a few descriptive sentences (e.g. "eight of the nine" and the counts of variants); the audit covers the ones that matter for conclusions.
