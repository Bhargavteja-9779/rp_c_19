# Calibration against the journal's recent output (descriptive)

Source: OpenAlex and Crossref records of all 1093 items with publication date ≥ 2026-01-01 in ISSN 1319-1578 (2026-01-03 to 2026-12-01). Flags are keyword rules applied to title + abstract (a crude proxy, see the script `tools/calibrate_level.py`); the share of papers with a flag is a description of what the journal has recently published, **not** a model of what its editors accept, and nothing here predicts the decision on this manuscript.

## Size and format

| Quantity | Journal, 2026 (n = 1093) | This manuscript |
|---|---|---|
| References | median 47 (IQR 38–57; 10th–90th percentile 32–70) | 57 (percentile 76) |
| Abstract words | median 219 (IQR 190–249) | 214 (percentile 46) |
| Authors per paper | median 4 | placeholder (an AI agent cannot be an author) |

## What kind of paper the journal published

| Feature of title + abstract | Share of the journal's papers | This manuscript |
|---|---|---|
| proposes a new method/framework | 90% (986) | no |
| claims superiority (outperform / state-of-the-art / improvement) | 67% (729) | yes |
| reports a percentage in the abstract | 44% (485) | yes |
| survey / review | 3% (35) | no |
| empirical / benchmark / comparative study | 31% (334) | no |
| mentions a negative or null finding | 2% (17) | no |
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

{GAP}
