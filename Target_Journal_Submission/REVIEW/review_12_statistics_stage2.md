# Review round 12 — statistics of stage 2

**Reviewer persona.** A biostatistician reading H4–H6 and the sweep.

| # | Objection | Verdict | Response |
|---|---|---|---|
| 12.1 | "H4 is a conjunction whose second part fails by 0.002; you could have chosen otherwise." | **Valid; reported both ways.** | The pre-registered verdict is "not supported" and stays. A post hoc analysis that resamples whole clusters (N2 source sites, N3 source stations, C datasets; 28 clusters) gives pooled ρ(E) = 0.49 [0.30, 0.70] and, for SC3 + SC4 with 12 dataset clusters, 0.42 [0.21, 0.55]. The second interval excludes zero but is narrower because the cluster bootstrap keeps each dataset's SC3 and SC4 units together (a stratified resample), whereas a unit bootstrap can draw samples dominated by one scenario. Text and Limitations say so; the verdict is not changed. |
| 12.2 | "The 228 units are not independent (site pairs share sites; scenarios share datasets)." | **Valid.** | Cluster-level resampling above; cluster-level analyses for H6 and the secondaries; Limitations. |
| 12.3 | "H6(b) rests on four clusters." | **Valid.** | The interval is too wide to establish non-inferiority and the text says exactly that; no claim of equivalence or of benefit on N2 beyond "the gain over native is also delivered by plain masking". |
| 12.4 | "The sweep expectation (|gain| ≤ 0.005 at g ≤ 0.1) failed at g = 0.1." | **Valid; reported.** | +0.0060, just outside the band, is in the Results text, the sweep table and the claim audit. |
| 12.5 | "Spearman ρ between g and the gain over 60 dataset × g units treats units as independent." | **Valid.** | Labelled descriptive; the over-g-means correlation (5 points) is not used for inference. |
| 12.6 | "Multiplicity: a dozen secondary analyses." | **Valid.** | Only H4–H6 are pre-registered verdicts (H5 Holm over two scenarios); everything else is labelled descriptive or post hoc in text and Limitations. |
| 12.7 | "Determinism check at exactly zero is suspicious." | **Checked.** | The stage-1 and stage-2 rows of the shared methods have a maximum absolute deviation of 0.0 in cross-site AUROC, in-site AUROC, MTRS and degradation (40 + 240 + 2,640 + 1,680 rows); the analysis rerun after A13 reproduced every earlier key of `statistics_followup.json` identically. Same seeds and thread counts on the same machine; cross-machine bit-exactness is not claimed. |
| 12.8 | "Non-inferiority margin 0.005 is arbitrary." | **Partly valid.** | Fixed before the run in A11; the intervals are reported, so readers can apply another margin. |

**Net effect of round 12:** one post hoc robustness analysis (cluster-level H4), wording on a narrower-but-not-conservative cluster interval, no verdict changed.
