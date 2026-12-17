# Review round 13 — leakage and fairness of ARS and ABM

**Reviewer persona.** A reviewer looking for any way target information or the evaluation labels leak into the new method, or for a handicapped baseline.

| # | Objection | Verdict | Response |
|---|---|---|---|
| 13.1 | "ABM uses labels. Does anything from the target enter?" | **No target information.** | `abm_drop` and `class_rates` take only source arrays (signature checked by the claim audit); rates come from the source *training* table; the early-stopping set is the unmasked source validation split. Unit tests check that equalisation equalises, only removes cells, and uses source rates for another table. |
| 13.2 | "ARS is computed on the validation set that was used for early stopping." | **Not a bias for the diagnostic.** | ARS is the difference of two AUROCs on the same validation rows (before and after equalisation), so a common optimistic bias cancels. It is a property of the frozen model, not an estimate of deployment performance. |
| 13.3 | "Sepsis negatives are sub-sampled; class rates could be distorted." | **Checked by design.** | Sub-sampling negative rows at random, independently of which cells are observed, does not change per-class observation rates; rates are computed on the training rows used. |
| 13.4 | "The baselines are handicapped or favoured by the stacked copies." | **Controlled.** | GB-MCAR uses the same stacking, K, rate range and early stopping as GB-ABM, so GB-ABM − GB-MCAR isolates the equalisation step; the unmasked duplicate control MRM-dup was run in stage 1 and showed that volume alone does not explain the gains. |
| 13.5 | "The negative control uses labels in the generator." | **Not applicable.** | NC3 does not (rows are random members of a sparse or dense group); CV3 uses labels only inside the simulated world to define a score, as any synthetic world must; no method sees them. |
| 13.6 | "A fresh stage-2 fit could silently drift from stage 1." | **Checked.** | Determinism check (round 12.7). |
| 13.7 | "ABM equalises the cells of the more-observed class; with a rare class the rates are noisy." | **Valid; limited.** | Stated in Limitations (noisy for rare classes or variables); the realised gap in the negative control (0.022) shows the size of the chance level. |
| 13.8 | "The leakage checks of stage 1 do not cover stage 2." | **Valid for the permuted-label control.** | The negative control NC3 plays the role of a permutation check for ABM (no gain when presence carries no label information); a formal permuted-label rerun of ABM was not added. Stated here, not claimed in the paper. |

**Net effect of round 13:** signature and no-target-argument check in the claim audit; Limitations sentence on rare classes; no code change.
