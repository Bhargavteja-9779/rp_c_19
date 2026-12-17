# Review round 3 — clinical machine learning and external validity

**Reviewer persona.** Clinical-ML researcher (sepsis early-warning, external validation, TRIPOD+AI) who asks "would a hospital change anything because of this paper?".

| # | Finding | Severity | Verdict | Action |
|---|---|---|---|---|
| 3.1 | N1 uses a retrospective, label-informed cohort (rows after onset removed; label shifted six hours before onset), so absolute AUROCs are not live-deployment estimates. | Major | **Valid, disclosed.** | Limitations "Cohort definition" says paired differences are unaffected because all methods see the same rows, and that no utility score, threshold analysis or clinical outcome was evaluated. No change. |
| 3.2 | Only two hospital systems for natural ICU shift; four heart-disease sites of very different size (123–303 patients). Inference to "hospitals in general" is unsupported. | Major | **Valid, disclosed.** | Limitations "Few natural shifts" states the stay-level bootstrap quantifies only target-hospital sampling error. The abstract and Discussion avoid generalisation. |
| 3.3 | "Practical consequences" in the Discussion phrase advice imperatively ("Do not add mechanism-diverse masking to a tree-based clinical pipeline …"), stronger than two hospitals justify. | Moderate | **Valid.** | **Fixed.** Rewritten as conditional, evidence-scoped statements ("In these data …", "we would not …") in `06_discussion.md`. |
| 3.4 | No operating-point, net-benefit or alert-burden analysis; AUROC and AUPRC differences of 0.004–0.013 may be clinically meaningless. | Moderate | **Valid.** | Disclosed in Limitations; the Discussion states the N1 effect sizes are small (differences of the order of 0.01 AUROC) and does not describe any method as clinically better. Not added: the pre-registration fixed AUROC as the primary metric and adding thresholds post hoc would multiply analyses. |
| 3.5 | Calibration across sites is not corrected; Brier/ECE are reported but no recalibration. | Minor | **Valid.** | Calibration is a reported secondary metric (Fig. 10, Table 5); no recalibration is claimed. |
| 3.6 | Presence of measurement can be causally downstream of treatment decisions; the paper treats presence features as legitimate inputs. | Minor | **Valid.** | The Discussion frames presence as "informative" and cites the informative-presence literature; no causal claim is made. |

**Residual risk after round 3.** A clinical reader would learn only that, on these two ICU systems and four sites, a more elaborate masking recipe did not help and that a simple presence-feature check is worth running. That is a modest, honestly bounded message.
