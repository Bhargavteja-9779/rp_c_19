# Calibration against the journal's recent output (descriptive)

Source: OpenAlex and Crossref records of all 1093 items with publication date ≥ 2026-01-01 in ISSN 1319-1578 (2026-01-03 to 2026-12-01). Flags are keyword rules applied to title + abstract (a crude proxy, see the script `tools/calibrate_level.py`); the share of papers with a flag is a description of what the journal has recently published, **not** a model of what its editors accept, and nothing here predicts the decision on this manuscript.

## Size and format

| Quantity | Journal, 2026 (n = 1093) | This manuscript |
|---|---|---|
| References | median 47 (IQR 38–57; 10th–90th percentile 32–70) | 58 (percentile 77) |
| Abstract words | median 219 (IQR 190–249) | 234 (percentile 63) |
| Authors per paper | median 4 | placeholder (an AI agent cannot be an author) |

## What kind of paper the journal published

| Feature of title + abstract | Share of the journal's papers | This manuscript |
|---|---|---|
| proposes a new method/framework | 90% (986) | no |
| claims superiority (outperform / state-of-the-art / improvement) | 67% (729) | yes |
| reports a percentage in the abstract | 44% (485) | no |
| survey / review | 3% (35) | no |
| empirical / benchmark / comparative study | 31% (334) | no |
| mentions a negative or null finding | 2% (17) | yes |
| pre-registration / hypotheses stated in advance | 1% (6) | yes |
| healthcare / clinical data | 16% (180) | yes |
| missing data / distribution shift | 3% (36) | no |
| tabular / tree ensembles | 4% (39) | no |
| robustness / generalisation | 44% (485) | no |
| LLM / transformer / large model | 26% (287) | no |
| deep learning (any) | 42% (454) | no |
| federated / privacy / security | 20% (217) | no |

## Topical neighbours

Papers whose title/abstract match at least three of the four topic flags (missing data or shift, healthcare, tabular or trees, robustness): **9**; papers on missing data or shift together with tabular/tree models or healthcare data: **6** (0.5% of the journal's recent output).

* M2FNet: A multimodal fusion network for HAS-negative large vessel occlusion in acute ischemic stroke — doi:10.1007/s44443-026-00709-3 (2026-04-08)
* SIGMA: spectral-implicit guidance for Multi-Teacher adaptation in unsupervised cross-modality 3D medical image segmentation — doi:10.1007/s44443-026-01125-3 (2026-08-25)
* Dual-channel learning framework for microbe-disease association prediction via subgraph enhanced dynamic weight–calibrated graph convolutional and cross-pooling attention networks — doi:10.1007/s44443-026-01026-5 (2026-08-01)
* ADAWU-IDS: a dynamic adaptive weight update mechanism for concept drift-aware network intrusion detection systems — doi:10.1007/s44443-026-00964-4 (2026-06-23)
* PA-SACC: pathology-anchored semantic alignment and cross-scale collaboration for cross-modality skin lesion segmentation — doi:10.1007/s44443-026-00777-5 (2026-05-13)
* UniRiskP: Multimodal fusion-based in-hospital mortality prediction and phenotyping — doi:10.1007/s44443-026-00776-6 (2026-04-27)

## Gap analysis (what a reader of the journal would expect versus what this manuscript delivers)

Written after stage 2 (ARS, ABM, A11–A13) and stage 3 (permutation null, held-out replication, ARS^val; A14–A16) were added and the manuscript rewritten; the profile above is of the journal's 2026 output, not of its acceptance decisions.

**Where the revised manuscript now matches the journal's usual profile**

* *It proposes a method.* 90% of the journal's 2026 papers propose a new method or framework; stage 1 alone (a negative-result evaluation) did not. Stage 2 contributes a diagnostic (ARS) and a training recipe (ABM), each a single, inexpensive step, with a pre-registered evaluation; stage 3 adds a held-out replication on nine never-fitted tasks and a repaired, source-only version of the diagnostic (ARS^val) with a fixed flagging rule.
* *Size and format.* Abstract length and reference count are within or close to the journal's interquartile ranges (see the table above); the manuscript uses a structured sections layout of the journal's kind (Introduction, Related work, Methods, Experimental setup, Results, Discussion, Limitations, Declarations), not an IEEE layout.
* *Reproducibility.* Code, configuration, tests, raw results and a one-command pipeline are released; every number in the text is generated from result files and checked by 64 machine-checked claims.

**Where it still differs from the journal's usual profile (risks that remain)**

1. *Claims of superiority.* About two thirds of the journal's papers claim to outperform something. This manuscript does not: ABM wins on injected association shift (partly by construction), is neutral to slightly costly on natural shift, and H4, H6 and H8 were not supported (H7, H9 and H10 were). Reviewers used to positive headline results may read the paper as weak; the paper's position is a conditional claim with documented limits, and we did not change it to look stronger.
2. *Scope.* Papers on missing data or distribution shift with tabular or clinical models are about 0.5% of the journal's 2026 output (the topical neighbours listed above), healthcare about 16%. The editor may regard the topic as peripheral; the cover letter argues relevance to clinical decision support and ML robustness. No evidence in hand shows how the editors weigh this.
3. *Negative and pre-registered studies* are 2% and 1% of the journal's output. Stage 1 is a pre-registered negative result, stage 2 is exploratory relative to it, and stage 3 is partly post hoc (A16); all three are stated plainly. The journal's reviewers may be unfamiliar with, or unsympathetic to, that format.
4. *Model class.* 42% of the journal's papers use deep learning and 26% use large language models; this manuscript uses gradient-boosted trees and, as a deliberate scope choice, no neural or invariance-learning comparator for the association-shift remedy. A reviewer may ask for one.
5. *Natural-shift evidence.* It rests on two hospital systems, four heart-disease sites and twelve air-quality stations; the benefit of ABM was shown on injected shift only. The nine held-out tasks replicate the injected-shift findings across datasets only; none has a natural presence–label association. No real deployment, prospective or multi-hospital validation was available with the public data used.
6. *Team and authorship.* The journal's median is four authors; the manuscript was produced by an AI agent under a human's instruction. The human author must take responsibility, complete the declarations, and name the tool in the form the journal requires; the journal's AI policy was not readable (login redirect) and must be checked.
7. *Length.* The manuscript, with its appendix, is long (about 60 pages in the review layout, with line numbers; 53 before stage 3); an editor may ask for the appendix to move to supplementary files.

**Assessment.** Stage 3 strengthens the evidence that the injected-shift result generalises across datasets and exposes, and partly repairs, a weakness of the stress test, at the price of a longer and more complex paper and of a pre-registered hypothesis (H8) that failed. Compared with the stage-1 paper, the revision is closer to the journal's profile on method contribution and format, and it addresses the concern that a purely negative study would be out of scope. It remains a paper with an honest, conditional result in a niche the journal rarely publishes. We cannot say how editors and reviewers will judge it; rejection remains a real possibility, and neither acceptance nor the 72-day target is guaranteed.
