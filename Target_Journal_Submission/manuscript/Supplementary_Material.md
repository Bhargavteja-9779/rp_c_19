# Supplementary material: Habit or medicine? Which test-ordering clues should a hospital risk model trust?

[Author names, affiliations and corresponding-author e-mail: to be completed by the submitting author]

# About this document

This document accompanies the manuscript "Habit or medicine? Which test-ordering clues should a hospital risk model trust?". It holds the results and details that the main text summarises: the full results of stages 1 to 3 (Sections S1, S2 and S4 to S11), the recorded expectations of stages 4 and 5 (S3), the analysis of how many rows the habit screen needs (S12), the complete testbed definitions and list of deviations from the pre-registered protocol (S13), the extended discussion (S14) and the limitations in full (S15) and the stage-5 ICU testbed in detail (S16). Hypotheses are numbered as in the main text (H1 to H16); amendments of the pre-registration are numbered A1 to A21 and are in PREREGISTRATION.md of the code package. Tables and figures of this document are numbered S1, S2, ...; "Table 3" and "Fig. 2" refer to the main manuscript. All numbers are generated from the result files by the code in the package.

## S1. Question 1 in detail: the stress tests (H4, H8, H10)

### The rate-matched test is blind to association shift; ARS is not (H4)

Table S10 lists the two stress tests next to the realised loss. For GB-native the association-removal test is large exactly where the rate-matched transplant is zero: in SC3 and SC4 the mean ARS is 0.278 and 0.278 (MTRS 0.000 and 0.000) against realised losses of 0.243 and 0.782. Pooled over the 228 units of N2, N3 and C, the Spearman correlation between the combined exposure E = max(MTRS, ARS) and the realised loss is ρ = 0.49 (95% CI 0.35 to 0.61), compared with ρ = 0.05 (95% CI −0.10 to 0.21) for MTRS alone (Fig. S1; paired bootstrap difference +0.44, 95% CI +0.28 to +0.62). The pooled criterion of H4 (lower limit above 0.2) is met. The second criterion, ρ(E) within SC3 and SC4 only, has a point estimate of 0.42 (95% CI −0.00 to 0.76) but its lower limit is −0.002, narrowly below the required zero. Because H4 was pre-registered as the conjunction of the two criteria, **H4 is not supported**.

Three qualifications limit what this shows. First, the gain is confined to the scenarios in which the association shifts: without SC3 and SC4, ρ(E) = 0.29 (95% CI 0.14 to 0.43) and ρ(MTRS) = 0.26 (95% CI 0.09 to 0.41), i.e. ARS adds nothing where MTRS was already informative. Second, SC3 and SC4 are injected scenarios built around exactly the pattern that ARS removes, so the improvement is partly true by construction. Third, on the natural shifts the stress tests are small compared with the realised loss and the sample is too small to judge them: on the twelve N2 pairs ρ(E) = 0.15 (95% CI −0.61 to 0.82), and on N1 the mean ARS of GB-native is 0.0048 (A→B) and 0.0122 (B→A), against realised losses of 0.0340 and 0.0857. Most of the loss between the two hospital systems is neither a change of measurement rates (MTRS) nor a model's reliance on a presence–outcome association (ARS). *Post hoc*, resampling clusters (N2 source site, N3 source station, C dataset; 28 clusters) instead of units gives a pooled ρ(E) of 0.49 (95% CI 0.30 to 0.70) and, for SC3 and SC4 with the twelve datasets as clusters, 0.42 (0.21 to 0.55). The second interval excludes zero, unlike the pre-registered unit-level one. The difference arises because resampling datasets keeps each dataset's SC3 and SC4 units together, whereas resampling units can draw samples dominated by one scenario, in which the correlation is weak. We report it as a sensitivity analysis only: it was not the pre-registered one, and the verdict on H4 stands as stated.

![Fig. S1](../figures/fig13_stage2_exposure.png)

**Fig. S1** Rate-matched transplant (MTRS, **a**) and the combined exposure E = max(MTRS, ARS) (**b**) against the realised cross-site AUROC loss of GB-native, one point per unit (N2 site pairs, N3 station pairs, C dataset × scenario). The points at MTRS ≈ 0 with a large loss are SC3 and SC4, where the target is observed *more* often than the source and the presence–outcome association changes.

**Table S1** Stage 2 (H4): Spearman correlation between stress-test exposure and realised loss; 95% percentile-bootstrap intervals over units.

| Model | Unit set | n | ρ(MTRS) | ρ(ARS) | ρ(E) |
|---|---|---|---|---|---|
| GB-native | N2 + N3 + C (all units) | 228 | +0.05 [−0.10, +0.21] | +0.44 [+0.30, +0.57] | +0.49 [+0.35, +0.61] |
| GB-native | C, SC3 and SC4 only | 24 | +0.14 [−0.24, +0.51] | +0.42 [−0.00, +0.76] | +0.42 [−0.00, +0.76] |
| GB-native | N2 only (natural shift) | 12 | +0.39 [−0.17, +0.67] | −0.24 [−0.74, +0.47] | +0.15 [−0.61, +0.82] |
| GB-native | N2 + N3 + C without SC3 and SC4 | 204 | +0.26 [+0.09, +0.41] |  | +0.29 [+0.14, +0.43] |
| GB-presence | N2 + N3 + C (all units) | 228 | +0.05 [−0.11, +0.21] | +0.29 [+0.14, +0.43] | +0.40 [+0.25, +0.53] |
| GB-presence | C, SC3 and SC4 only | 24 | −0.19 [−0.55, +0.26] | −0.01 [−0.46, +0.48] | −0.01 [−0.46, +0.48] |
| GB-presence | N2 only (natural shift) | 12 | +0.34 [−0.33, +0.80] | −0.39 [−0.85, +0.27] | −0.07 [−0.78, +0.64] |
| GB-presence | N2 + N3 + C without SC3 and SC4 | 204 | +0.26 [+0.09, +0.41] |  | +0.18 [+0.02, +0.33] |
| GB-ABM | N2 + N3 + C (all units) | 228 | +0.11 [−0.04, +0.26] | +0.14 [−0.01, +0.28] | +0.30 [+0.13, +0.43] |
| GB-ABM | C, SC3 and SC4 only | 24 | +0.17 [−0.33, +0.51] | +0.84 [+0.60, +0.94] | +0.84 [+0.60, +0.94] |
| GB-ABM | N2 only (natural shift) | 12 | +0.31 [−0.36, +0.77] | −0.22 [−0.73, +0.45] | −0.06 [−0.49, +0.48] |
| GB-ABM | N2 + N3 + C without SC3 and SC4 | 204 | +0.19 [+0.04, +0.34] |  | +0.05 [−0.11, +0.20] |

### The stress test has a floor, and a repaired score (H8, H10)

**The stress test has a floor, and the permutation null does not remove it (H8).** On the held-out tasks the detection AUROC of ARS excess is 0.997 (95% CI 0.989 to 1.000), against 0.273 (95% CI 0.230 to 0.317) for MTRS (which is *larger* in the rate-shift scenarios that carry no association), so criteria (a) and (b) of H8 are met (improvement over MTRS +0.72 (95% CI +0.68 to +0.77)). Criterion (c) is not: the permutation test rejects in 0.60 (95% CI 0.42 to 0.77) of the association-free fits, against a nominal 0.05, so H8 is not supported. The reason is in Table S2 and Fig. 3. In the six association-free scenarios the raw ARS of GB-native averages 0.0105 on the development tasks and 0.0019 on the held-out tasks, whereas the mean of the permutation null is 0.0016 and 0.0004. The pre-registered expectation that the excess would lie within ±0.005 of zero was met on the held-out tasks (+0.0016) but not on the development tasks (+0.0090), where the false-positive rate was 0.60 (95% CI 0.45 to 0.75) as well.

**Where the floor comes from (post hoc, A16).** The floor falls with the size of the training table: across the 21 tasks the Spearman correlation between the number of training rows and the raw ARS in the association-free scenarios is −0.72 (p = 0.0002), with a mean of 0.017 in the 7 tasks with fewer than 2,000 training rows and 0.0019 in the 13 with at least 4,000. The number of variables does not explain it (partial rank correlation of the floor with the number of rows given the number of variables −0.71, with the number of variables given the number of rows +0.08). The reversed-direction variant ARS~rev~ is negative where there is no association (−0.0059 on average on the development tasks, as recorded in advance), so equalising the other class *improves* the model. Both observations fit one reading: the fitted model leans on a chance gap between the class-wise observation rates of its own training sample; equalising the validation table with the training probabilities removes that gap in the wrong place and hurts exactly this model. A permutation null that does not refit the model cannot contain this reliance. Computing the class-wise rates from the validation table instead (ARS^val^) avoids it: the mean over the association-free scenarios is +0.0034 on the development and +0.0007 on the held-out tasks, with five of the six development scenario means within ±0.005 of zero (the negative control NC3 is at +0.0054, narrowly outside; a recorded expectation that was missed) and values of 0.269 in SC3 and 0.084 in SW1.

**ARS^val^ on the held-out tasks (H10).** ARS^val^ separated every unit with an injected association from every unit without one (detection AUROC 1.000, with every bootstrap resample separating them as well, so the interval has no width; improvement over MTRS +0.73 (95% CI +0.68 to +0.77)), and the fixed rule ARS^val^ > 0.02 flagged 0.00 (95% CI 0.00 to 0.00) of the association-free units, so H10 holds. The rule has limited power for weak patterns: it flagged all units in SC3, SC4, SW1, SW2, SW4 and SP3 but none in the covariate-driven pattern CV3 (power 0.86 over all present units), whose ARS^val^ is 0.010, below the threshold but above every association-free unit. The threshold is conservative: lowering it to 0.01 would have flagged 0.06 of the association-free development units and 0.00 of the held-out ones, at a power of 0.95 and 0.94, whereas 0.005 flags 0.26 of the development units (Table S13); the smallest injected gap we examined is 0.1, so sensitivity to weaker patterns is untested. The held-out tasks are large, so the floor is small there and the raw ARS does almost as well (detection AUROC 0.997 (95% CI 0.991 to 1.000); ARS^val^ minus ARS +0.003 (95% CI +0.000 to +0.009)). The advantage of ARS^val^ over the raw ARS therefore rests on the development tasks, which include the small ones, and is post hoc there: the fixed rule flags 0.19 (95% CI 0.04 to 0.38) of the association-free development units with the raw ARS and 0.01 (95% CI 0.00 to 0.04) with ARS^val^, at similar power (0.94 and 0.92), and its detection AUROC is 0.986 (95% CI 0.975 to 0.996) against 0.973 (95% CI 0.964 to 0.989) (difference +0.014 (95% CI +0.001 to +0.021)).

**Table S2** Stage 3: stress-test values of GB-native by scenario on the development and held-out tasks. ARS^val^ is the variant that uses the class-wise rates of the validation table; ARS~rev~ equalises the other class.

| Scenario | ARS (raw) | Null mean (A14) | ARS_rev | ARS^val | MTRS | Loss | ARS (held-out) | ARS^val (held-out) |
|---|---|---|---|---|---|---|---|---|
| SC0 no shift | 0.012 | 0.002 | −0.007 | 0.003 | 0.002 | 0.001 | 0.002 | 0.001 |
| SC1a rate 10→40% | 0.009 | 0.001 | −0.005 | 0.002 | 0.047 | 0.041 | 0.002 | 0.000 |
| SC1b rate 10→70% | 0.008 | 0.001 | −0.005 | 0.003 | 0.128 | 0.128 | 0.002 | 0.001 |
| SC2 mechanism | 0.012 | 0.002 | −0.007 | 0.003 | 0.001 | −0.004 | 0.002 | 0.001 |
| SC5 block outage | 0.009 | 0.002 | −0.005 | 0.003 | 0.022 | 0.008 | 0.002 | 0.001 |
| NC3 label-free control | 0.013 | 0.002 | −0.006 | 0.005 | 0.001 | −0.004 | 0.002 | 0.001 |
| SW1 gap 0.1 | 0.091 | 0.003 | −0.044 | 0.084 | 0.001 | 0.072 | 0.121 | 0.119 |
| SW2 gap 0.2 | 0.208 | 0.003 | −0.033 | 0.198 | 0.000 | 0.183 | 0.255 | 0.253 |
| SC3 gap 0.3 | 0.278 | 0.002 | −0.012 | 0.269 | 0.000 | 0.243 | 0.325 | 0.321 |
| SW4 gap 0.4 | 0.312 | 0.001 | −0.003 | 0.309 | 0.000 | 0.284 | 0.354 | 0.351 |
| SP3 25% of variables | 0.196 | 0.004 | −0.036 | 0.190 | 0.001 | 0.177 | 0.226 | 0.226 |
| CV3 covariate-driven | 0.028 | 0.002 | −0.011 | 0.018 | 0.002 | 0.007 | 0.011 | 0.010 |
| SC4 gap 0.3, reversed | 0.278 | 0.002 | −0.011 | 0.269 | 0.000 | 0.782 | 0.325 | 0.323 |

**Natural shift, and two exploratory analyses.** On the natural testbeds ARS^val^ is 0.009 on average in N1 (0.007 for A→B and 0.011 for B→A), 0.0003 in N3 and 0.107 in N2 (Table S14), as predicted: N1 and N3 lie below the flagging threshold and N2 far above it. In N2 the two stress tests together (MTRS 0.066, ARS^val^ 0.107) exceed the realised loss of 0.056, and the validation tables of its sites hold about 12–30 rows, so that value is noisy. In N1 the realised loss is 0.060, of which the two stress tests together account for little (MTRS 0.007, ARS^val^ 0.009). Recomputing the H4 statistics on exactly the units of A11 with the combined exposure max(MTRS, ARS^val^) gives a pooled Spearman correlation of 0.61 (95% CI 0.49 to 0.71) (0.49 (95% CI 0.35 to 0.61) for max(MTRS, ARS)) and 0.42 (95% CI 0.02 to 0.74) within SC3 and SC4, whose lower limit is just above zero: the conjunction of H4 would hold with this score, but this is a post hoc recomputation after the verdict was known, the margin is slim, and the H4 verdict of stage 2 stands. Finally, a diagnose-then-treat policy that uses GB-ABM only when max(MTRS, ARS^val^) exceeds 0.02 reached a mean cross-site AUROC of 0.794 on the held-out units, against 0.794 for always using GB-ABM and 0.721 for GB-native; on the natural testbeds it chose GB-native for N1 and N3 and GB-ABM for all N2 pairs (Table S15). Because the injected scenarios reward masked training under rate shifts too, the policy cannot beat always-ABM there, and its only possible benefit is the small cost that ABM has on N1 and N3, which is exploratory.

## S2. Question 2 in detail: association-breaking masking (H5, H6, H7, H9)

### Injected association shift: replication, dose–response and shape (H5)

Table S4 and Fig. S2 give the mean cross-site AUROC per scenario. In the five scenarios without an informative-presence pattern (SC0, SC1a, SC1b, SC2, SC5) the six methods are close, with GB-ABM never clearly behind (GB-ABM − GB-MCAR: +0.0016 [95% CI −0.0013, +0.0049] over datasets). In the two informative-presence scenarios the methods separate. When the pattern is lost at deployment (SC3), GB-ABM reaches 0.820, against 0.790 for MCAR-only masking, 0.787 for GB-MRM, 0.740 for GB-native and 0.612 for GB-presence. When the association is reversed (SC4), GB-native and GB-presence fall far below chance (0.204 and 0.061), MCAR-only masking and GB-MRM stay below chance (0.466 and 0.450), and GB-ABM reaches 0.678. The pre-registered contrast GB-ABM − GB-MCAR is +0.0299 [95% CI +0.0193, +0.0401] in SC3 (Holm p = 0.002) and +0.2114 [95% CI +0.1588, +0.2633] in SC4 (Holm p = 0.002), in all twelve datasets in both scenarios, so **H5 is supported**. Because the two scenarios are built around the pattern that ABM removes, this is a mechanism check that the equalisation step does what it is designed to do, not evidence that it generalises.

The training copies that contain *only* equalised rows (GB-ABM-pure) show where the remaining loss comes from: in SC4 they reach 0.799, +0.1209 [95% CI +0.0676, +0.1871] above GB-ABM, because GB-ABM still contains the original, unequalised rows and so still learns part of the reversed association. The price is in-site accuracy: the mean in-site AUROC of GB-ABM-pure is 0.838 in C and 0.709 in N2, compared with 0.878 and 0.757 for GB-native (GB-ABM: 0.866 and 0.740).

**Dose–response (A12).** To see how strong the pattern must be before any of this matters, the same series was repeated with the gap g between the class-wise missing probabilities set to 0, 0.1, 0.2, 0.3 (SC3) and 0.4 (Table S5, Fig. 4). The AUROC lost by GB-native grows from 0.001 to 0.072, 0.183, 0.243 and 0.284, and ARS follows it (0.012, 0.091, 0.208, 0.278, 0.312) while MTRS stays at zero. The gain of GB-ABM over MCAR-only masking is +0.0025, +0.0060, +0.0115, +0.0299 and +0.0433 (Spearman correlation of g with the gain over the 60 dataset × g units: 0.70), and over native handling +0.0038 to +0.1006. We had recorded the expectation that the gain at g ≤ 0.1 would be within ±0.005; it was +0.0060 at g = 0.1, just outside that band. ARS of the GB-ABM models is lower than that of GB-native at every g (0.126 against 0.278 at g = 0.3), as intended, but not zero, again because the original rows are kept.

**Non-uniform patterns and a negative control (A13).** The objection that H5 holds partly by construction was put to the data with three further scenarios, defined and committed before they were run (Table S3). When the same class-conditional pattern sits on only a quarter of the variables (SP3; realised mean gap 0.100, because most of the variables carry none), GB-native still loses 0.177 AUROC, its ARS is 0.196, and GB-ABM is ahead of MCAR-only masking by +0.0205 [95% CI +0.0109, +0.0294] (11 of 12 datasets). When presence depends on a covariate score and not directly on the label (CV3; realised mean gap 0.080), the loss of GB-native is small (0.007), its ARS is 0.028 and GB-ABM is ahead of MCAR-only masking by +0.0061 [95% CI +0.0009, +0.0118] (7 of 12 datasets): a real but small gain. In the label-free negative control (NC3), GB-ABM and MCAR-only masking are not distinguishable (+0.0024 [95% CI −0.0003, +0.0054]). The first recorded expectation, that the gain would be positive but smaller than in SC3 in SP3 and CV3 and smaller in CV3 than in SP3, held. The second held in part: the difference between GB-ABM and MCAR-only masking in NC3 is within ±0.005, but the ARS of GB-native in NC3 is 0.013, above the recorded bound of 0.010. It is close to the 0.012 of SC0, where no pattern exists, so ARS has a floor of about 0.012 on these data (it removes cells even when class-wise rates differ only by chance), and the 0.028 of CV3 is only about 0.016 above it. GB-ABM is also slightly ahead of native handling when no pattern exists (NC3 +0.0050 [95% CI +0.0013, +0.0088], SC0 +0.0038 [95% CI −0.0006, +0.0085]), in line with H6(c). The gain of ABM thus follows the size of the realised class gap and its concentration (SP3 has a smaller mean gap than SC3 but the same gap on the variables it affects) and is close to zero where the gap is at chance level.

**Table S3** Stage 2 (A13): non-uniform presence patterns and a label-free negative control; test mechanism MCAR 25%. Realised class gap: mean over variables of the absolute difference between the observation rates of the two classes in the injected training table (seed 11). The interval resamples the 12 datasets and refers to ABM − MCAR.

| Scenario | Class gap | GB-native | GB-MCAR | GB-ABM | ABM − MCAR | 95% CI | ABM − native | ARS (native) | Loss (native) | ARS (ABM) |
|---|---|---|---|---|---|---|---|---|---|---|
| SC0 none (g = 0) | 0.023 | 0.8244 | 0.8257 | 0.8282 | +0.0025 | [−0.0018, +0.0080] | +0.0038 | 0.012 | 0.001 | 0.003 |
| NC3 label-free control | 0.022 | 0.8250 | 0.8276 | 0.8300 | +0.0024 | [−0.0003, +0.0054] | +0.0050 | 0.013 | −0.004 | 0.004 |
| CV3 covariate-driven | 0.080 | 0.8264 | 0.8297 | 0.8358 | +0.0061 | [+0.0009, +0.0118] | +0.0093 | 0.028 | 0.007 | 0.000 |
| SP3 25% of variables | 0.100 | 0.7617 | 0.8057 | 0.8262 | +0.0205 | [+0.0109, +0.0294] | +0.0645 | 0.196 | 0.177 | 0.065 |
| SC3 uniform (g = 0.3) | 0.299 | 0.7397 | 0.7898 | 0.8197 | +0.0299 | [+0.0188, +0.0407] | +0.0801 | 0.278 | 0.243 | 0.126 |

![Fig. S2](../figures/fig14_stage2_scenarios.png)

**Fig. S2** Mean cross-site AUROC per scenario of the C series (12 datasets, five seeds). The shaded rows are the informative-presence scenarios SC3 and SC4. Open circles: GB-ABM-pure.

**Table S4** Stage 2: C series, mean cross-site AUROC per injected scenario for the six re-fitted methods.

| Scenario | GB-native | GB-presence | GB-MCAR | GB-MRM | GB-ABM | GB-ABM-pure |
|---|---|---|---|---|---|---|
| SC0 | 0.8244 | 0.8252 | 0.8257 | 0.8266 | 0.8282 | 0.8273 |
| SC1a | 0.7999 | 0.7984 | 0.8138 | 0.8117 | 0.8129 | 0.8126 |
| SC1b | 0.7146 | 0.7131 | 0.7474 | 0.7463 | 0.7503 | 0.7504 |
| SC2 | 0.8287 | 0.8251 | 0.8307 | 0.8246 | 0.8312 | 0.8259 |
| SC3 | 0.7397 | 0.6122 | 0.7898 | 0.7867 | 0.8197 | 0.8214 |
| SC4 | 0.2036 | 0.0613 | 0.4664 | 0.4496 | 0.6778 | 0.7986 |
| SC5 | 0.8370 | 0.8380 | 0.8405 | 0.8413 | 0.8433 | 0.8363 |

**Table S5** Stage 2 (A12): dose–response table underlying Fig. 4.

| Gap g | GB-native | GB-presence | GB-MCAR | GB-ABM | ABM − MCAR | ABM − native | ARS (native) | MTRS (native) | Loss (native) | ARS (ABM) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.8244 | 0.8252 | 0.8257 | 0.8282 | +0.0025 | +0.0038 | 0.012 | 0.002 | 0.001 | 0.003 |
| 0.1 | 0.8120 | 0.7827 | 0.8248 | 0.8308 | +0.0060 | +0.0188 | 0.091 | 0.001 | 0.072 | 0.028 |
| 0.2 | 0.7690 | 0.6804 | 0.8121 | 0.8235 | +0.0115 | +0.0546 | 0.208 | 0.000 | 0.183 | 0.078 |
| 0.3 | 0.7397 | 0.6122 | 0.7898 | 0.8197 | +0.0299 | +0.0801 | 0.278 | 0.000 | 0.243 | 0.126 |
| 0.4 | 0.7112 | 0.5643 | 0.7685 | 0.8119 | +0.0433 | +0.1006 | 0.312 | 0.000 | 0.284 | 0.166 |

### What association-breaking masking costs when the shift is not an association shift (H6)

H6 asked whether ABM stays within 0.005 AUROC of native handling when the shift is not an association shift. Table S6 gives the mean cross-site and in-site AUROC of the six re-fitted methods on every testbed. H6 does not hold in all three families (Fig. S3, Table 3), and we had recorded in advance that H6(a) would fail. (a) On N1 GB-ABM is −0.0045 [95% CI −0.0073, −0.0019] relative to GB-native in A→B, whose lower limit is below the margin, and +0.0010 [95% CI −0.0009, +0.0029] in B→A, which satisfies it: the cross-site AUROC is 0.771 and 0.755 for GB-ABM, 0.775 and 0.755 for GB-native, and 0.781 and 0.757 for GB-presence, which is again the best method. Against MCAR-only masking GB-ABM is slightly ahead (A→B +0.0008 [95% CI −0.0015, +0.0032]; B→A +0.0020 [95% CI +0.0001, +0.0041]). (b) On N2 the mean difference to GB-native is +0.0351 [95% CI −0.0197, +0.1065]; with four source-site clusters the interval is too wide to establish non-inferiority, and against MCAR-only masking the difference is −0.0062 [95% CI −0.0268, +0.0099]. GB-ABM is ahead of GB-MRM in all four clusters (+0.0170 [95% CI +0.0083, +0.0255]). (c) In the five C scenarios without informative presence, GB-ABM is not worse than GB-native but better, by +0.0123 [95% CI +0.0079, +0.0166] (all twelve datasets), as masked training helps under rate shifts; relative to MCAR-only masking the difference is +0.0016 [95% CI −0.0013, +0.0049]. **H6 is therefore not supported** (a and b fail, c holds).

The low-shift control shows a small but consistent cost: on N3 GB-ABM is −0.0011 [95% CI −0.0016, −0.0007] relative to GB-native (ahead in only 1 of 12 source stations). The in-site AUROC of GB-ABM relative to GB-native is −0.0012 on N1, −0.0176 on N2 (a larger cost, in sites of 123–303 patients), −0.0009 on N3 and −0.0123 on C (median +0.0001).

**Table S6** Stage 2: mean cross-site and in-site AUROC of the six re-fitted methods per testbed (N1 by direction; N2, N3 and C averaged over units, C over its 84 dataset × scenario units).

| Testbed / scenario | AUROC | GB-native | GB-presence | GB-MCAR | GB-MRM | GB-ABM | GB-ABM-pure |
|---|---|---|---|---|---|---|---|
| N1 A→B | cross-site | 0.7751 | 0.7812 | 0.7699 | 0.7681 | 0.7706 | 0.7659 |
| N1 A→B | in-site | 0.8091 | 0.8167 | 0.8138 | 0.8124 | 0.8121 | 0.8112 |
| N1 B→A | cross-site | 0.7545 | 0.7573 | 0.7535 | 0.7504 | 0.7555 | 0.7526 |
| N1 B→A | in-site | 0.8402 | 0.8508 | 0.8396 | 0.8393 | 0.8349 | 0.8279 |
| N2 (12 site pairs) | cross-site | 0.7014 | 0.7120 | 0.7427 | 0.7194 | 0.7365 | 0.7304 |
| N2 (12 site pairs) | in-site | 0.7574 | 0.7580 | 0.7421 | 0.7094 | 0.7398 | 0.7093 |
| N3 (132 station pairs) | cross-site | 0.8972 | 0.8970 | 0.8964 | 0.8966 | 0.8960 | 0.8956 |
| N3 (132 station pairs) | in-site | 0.9050 | 0.9050 | 0.9043 | 0.9049 | 0.9041 | 0.9037 |
| C, scenarios without informative presence (60 units) | cross-site | 0.8009 | 0.8000 | 0.8116 | 0.8101 | 0.8132 | 0.8105 |
| C, scenarios without informative presence (60 units) | in-site | 0.8358 | 0.8346 | 0.8375 | 0.8373 | 0.8398 | 0.8360 |
| C, SC3 (informative → MCAR) | cross-site | 0.7397 | 0.6122 | 0.7898 | 0.7867 | 0.8197 | 0.8214 |
| C, SC3 (informative → MCAR) | in-site | 0.9831 | 0.9869 | 0.9679 | 0.9699 | 0.9312 | 0.8390 |
| C, SC4 (informative → reversed) | cross-site | 0.2036 | 0.0613 | 0.4664 | 0.4496 | 0.6778 | 0.7986 |
| C, SC4 (informative → reversed) | in-site | 0.9857 | 0.9884 | 0.9707 | 0.9725 | 0.9314 | 0.8459 |

![Fig. S3](../figures/fig15_stage2_forest.png)

**Fig. S3** Paired difference of cross-site AUROC, GB-ABM − GB-native and GB-ABM − GB-MCAR, with 95% intervals; N1 by stay-level bootstrap, N2, N3 and C by resampling clusters (source sites, source stations, datasets), SC3 and SC4 by resampling datasets. Symmetric-log axis; the dotted line is the −0.005 margin of H6.

### How strong are presence–outcome associations in the natural data?

The injected scenarios use a gap of 0.3 (SC3) and 0.1–0.4 (sweep) between the class-wise observation rates. The descriptive audit of the natural pairs (Table S7) puts the real data far below that range. In N1 the mean absolute gap between the observation rates of positive and negative ICU-hours is 0.014 in hospital A and 0.035 in hospital B; in N3 it is 0.003, and in N2 0.052 on average (up to 0.085 in one site). The change of the gap between source and target (the association shift) is 0.027 for N1 and 0.098 on average for N2. Natural data therefore lie at or below the lowest point of the dose–response curve, where ABM gains +0.0060 over MCAR-only masking at g = 0.1 and +0.0025 at g = 0, which is compatible with its being neutral on N1. The audit does not show that a larger association shift lowers the benefit of presence features: on the twelve N2 pairs the correlation between association shift and presence gain is ρ = +0.67 (p = 0.017; pairs share source sites and are not independent), and on the 132 N3 pairs it is −0.01. The audit uses target labels; it explains, but cannot be used to diagnose, the shifts.

**Table S7** Descriptive association-shift audit of the natural source → target pairs: mean absolute change of the per-variable observation rate (rate shift), mean absolute gap between the observation rates of the two classes in the source (source association), mean absolute change of that gap between source and target (association shift), and realised outcomes of GB-native and GB-presence (stage-1 rows).

| Testbed | Pairs | Mean rate shift | Mean source association | Mean association shift | Mean GB-native degradation | Mean presence gain (GB-presence − GB-native) |
|---|---|---|---|---|---|---|
| N1 | 2 | 0.049 | 0.024 | 0.027 | 0.060 | 0.0044 |
| N2 | 12 | 0.215 | 0.052 | 0.098 | 0.056 | 0.0106 |
| N3 | 132 | 0.011 | 0.003 | 0.005 | 0.008 | −0.0001 |

### Replication on nine tasks that were never fitted (H7, H9)

GB-ABM exceeded GB-MCAR by +0.0543 in SC3 and +0.2282 in SC4, in all nine tasks (exact p = 0.0039, the smallest two-sided value an exact test over nine tasks allows; Holm p = 0.008 for both), so H7 holds. The gain again grows with the strength of the pattern (SW1 +0.0112, SW2 +0.0357, SC3 +0.0543, SW4 +0.0783; Table S11), is small for the covariate-driven pattern CV3 (+0.0008), and is at most about 0.001 in the six scenarios without an association, among them the label-free negative control NC3 (+0.0011). These are the same patterns as on the development tasks. Against native handling, GB-ABM was ahead by +0.0059 (95% CI +0.0052 to +0.0067) averaged over the six scenarios without an association, so H9 holds; this margin is carried by the two rate-shift scenarios (SC1a +0.0089, SC1b +0.0225), where masked training helps in general, and not by the equalisation (GB-ABM − GB-MCAR in those scenarios is below 0.001). The held-out result therefore replicates the *direction and size* of the stage-2 findings across datasets, but SC3 and SC4 still contain the pattern that ABM removes, and nothing in it speaks to natural shift.

## S3. Question 3: the recorded expectations of stages 4 and 5 in full

**Recorded expectations.** Twelve expectations, (i) to (xii), were written down in A17–A19. On the held-out tasks eight held. (ii) CPM's point estimate exceeds native handling in MH2 and MH3, exceeds site-wise ABM in MH3 and equals the oracle in MH2. (iv) The screen flags more than half of the true habit variables in the weak-habit scenario MH5 (sensitivity 1.00). (v) Fewer than a quarter of the variables are flagged on N2 and N3, and CPM is within the margin of native handling on N3. (vii) CPM exceeds native handling and site-wise ABM in MH6. (viii) CPM exceeds native handling in MH4 but stays below site-wise ABM. (ix) CPM-pure is within 0.005 of native handling in MH0 and MH1. (x) CPM-pure is within 0.02 of native handling in MH4, and site-wise ABM without the MCAR step exceeds it by more than 0.1. (xi) CPM-pure exceeds native handling and site-wise ABM without the MCAR step in MH6, and exceeds the latter in MH3. Four failed. (i) ABM and site-wise ABM were expected to be more than 0.005 below native handling in MH1, which they are (−0.029 and −0.029), while CPM was expected to be within 0.005 of it, and it is −0.0090 below it. (iii) CPM was expected to stay within 0.005 of native handling in MH4 (described above). (vi) CPM was expected not to exceed native handling in MH3, and its point estimate is +0.010 above it (H11 still failed, because the interval includes zero). (xii) CPM-pure was expected to be within 0.005 of native handling on N2 and N3; on N3 it is −0.0002, on N2 −0.011 with a very wide interval. In the development data the same four failed together with (x), which then did not hold (CPM-pure was +0.053 above native handling in MH4) and held in the held-out tasks (+0.001).

**Stage 5 (A21, N4).** Six expectations were written before the N4 run. (i) The screen flags between 10% and 50% of the variables: held (42%). (ii) CPM-pure stays within ±0.01 of native handling in every target and H16b is not supported: the second part held, the first failed (−0.0146 in coronary care, −0.0119 in surgical, −0.0058 in medical and −0.0027 in cardiac-surgery recovery). (iii) Site-wise ABM without random drops is below native handling on average: held (−0.0178). (iv) CPM-pure is above site-wise ABM without random drops on average: held (+0.0090). (v) In-site AUROC of CPM-pure within 0.005 of native handling: held narrowly (0.8467 against 0.8516). (vi) Pooled ABM and MCAR-only masking are not above native handling on average: pooled ABM held (−0.0095); MCAR-only masking is +0.0002 above it, so the expectation failed by that margin. Four held and two failed.

## S4. Stage 1: mechanism-randomised masking and the mask-transplant stress test (H1–H3)

Stage 1 tested the two proposals that preceded the present work. Both are described in the Methods of the code package and below; neither was supported. All numbers are generated from the result files of the full runs.

**Table S8** Stage 1: pre-registered hypotheses H1–H3 and their machine-evaluated verdicts. "Contradicted" means that GB-MRM was significantly *worse* than at least one baseline; "not supported" that the criterion was not met without such a contradiction.

| Hypothesis | Pre-registered criterion | Result | Verdict |
|---|---|---|---|
| H1 natural shift, N1 A→B | CI of paired AUROC difference > 0 vs every baseline (9) | better than 3/9; interval includes 0 for 2; worse than 4 | contradicted |
| H1 natural shift, N1 B→A | CI of paired AUROC difference > 0 vs every baseline (9) | better than 3/9; interval includes 0 for 0; worse than 6 | contradicted |
| H1 natural shift, N2 | Holm p < 0.05 and Δ > 0 vs every baseline (9) | better than 0/9, worse than 0; without GB-IW: better than 0/8 | not supported |
| H1 controlled shift, C (all scenarios pooled) | Holm p < 0.05 and Δ > 0 vs every baseline (9) | better than 8/9, worse than 1; without GB-IW: better than 7/8 | contradicted |
| Control, N3 (no harm expected) | Holm p < 0.05 and Δ > 0 vs every baseline (9) | better than 2/9, worse than 5; without GB-IW: better than 2/8 | contradicted |
| H1 in-site cost, N1 | median in-site AUROC change vs GB-native ≥ −0.005 | +0.0012 | met |
| H1 in-site cost, N2 | median in-site AUROC change vs GB-native ≥ −0.005 | −0.0211 | not met |
| H1 in-site cost, C | median in-site AUROC change vs GB-native ≥ −0.005 | −0.0012 | met |
| H1 in-site cost, N3 | median in-site AUROC change vs GB-native ≥ −0.005 | −0.0006 | met |
| H2 diagnostic (pooled N2+N3+C, GB-native) | lower 95% CI of Spearman ρ > 0.2 | ρ = 0.05 [−0.10, 0.21], n = 228 | not supported |
| H3 MRM vs MCAR-only masking, SC3 | Δ > 0 and Holm p < 0.05 | Δ = −0.0031, Holm p 0.176 | not supported |
| H3 MRM vs MCAR-only masking, SC4 | Δ > 0 and Holm p < 0.05 | Δ = −0.0168, Holm p 0.532 | not supported |

### Stage-1 methods

MRM augments training data *before* features are built. For each of K = 3 copies it draws one mechanism from a fixed mixture (MCAR 40%, MAR 20%, MNAR-self 20%, block outage 20%) and an overall drop rate ρ drawn uniformly from [0, 0.5], then removes observed raw measurement events of the training stays accordingly:

- *MCAR*: each observed cell is dropped independently with a per-variable rate ρ~j~ = ρ · U(0.5, 1.5) (clipped to ≤ 0.95).
- *MAR*: drop probability follows a logistic function of a randomly chosen, well-observed driver variable (chosen among the ⌈d/8⌉ most-observed variables, at least three), with a random sign and slope per target variable; per-variable intercepts are calibrated by bisection so that the expected rate equals ρ~j~.
- *MNAR (self-masking)*: the drop probability of a cell depends on its own standardised value, with the same slope construction and calibration.
- *Block outage*: a random subset of ⌈U(0.1, 0.35) · d⌉ variables is removed for a random fraction U(0.3, 1.0) of the stays (a test that is not available for part of the population).

Features are then rebuilt from the masked events (so last-value carry-forward, time-since-measured and counts remain mutually consistent), the sampling weights of the original rows are retained, and the model is trained on the original rows and the K masked copies stacked. Early stopping uses the unmasked source validation split. None of the mechanisms receives the label. Variants that restrict the mixture (MCAR only: GB-MCAR; remove one family; K, ρ~max~ and weight ablations; masking derived features instead of raw events; adding presence features) are used for the ablation study.

### Mask-transplant stress test (MTRS)

Given a trained model, labelled source validation data and the per-variable observation rates of the target r~T,j~ (unlabelled data are not needed beyond these rates), let r~S,j~ be the source training rates. Each observed source validation cell of variable j is dropped independently with probability q~j~ = max(0, 1 − r~T,j~ / r~S,j~), features are rebuilt, and the frozen model is re-scored. MTRS is AUROC on the untouched validation data minus AUROC on the transplanted data (mean of 3 draws). It measures how much a model *relies on measurements that the target records less often*. It only ever simulates *additional* missingness (q~j~ = 0 wherever the target is observed at least as often as the source), so it captures increases in missingness but neither decreases nor differences in the dependence structure of missingness or in its association with the outcome; we therefore test it against realised degradation in settings where both exist (RQ2).

![Fig. S4](../figures/fig01_workflow.png)

**Fig. S4** Workflow of the study. **a** Mechanism-randomised masking (MRM): raw measurement events of the source site are masked by randomly drawn mechanisms and features are rebuilt before one tree ensemble is trained on the stacked copies. **b** Mask-transplant stress test (MTRS): source validation cells are dropped so that per-variable observation rates match the unlabelled target, and the frozen model is re-scored.

### natural between-hospital shift in sepsis prediction (N1)

Averaged over five seeds, the cross-site AUROC of GB-MRM is 0.768 (A→B) and 0.750 (B→A). Gradient-boosted trees with native handling or with the presence block score higher (GB-native 0.775 and 0.755; GB-presence 0.781 and 0.757), whereas logistic regression (0.700 and 0.711) and the MLP (0.644 and 0.707) are clearly lower (Fig. S5a–c; Table S16). The paired stay-level bootstrap (Table S18) puts GB-MRM significantly below GB-native by −0.0070 [95% CI −0.0103, −0.0043] in A→B and −0.0041 [95% CI −0.0059, −0.0024] in B→A, and below the presence variant in both directions (A→B −0.0132 [95% CI −0.0163, −0.0099]; B→A −0.0068 [95% CI −0.0092, −0.0045]). Against MCAR-only masking the difference is −0.0017 [95% CI −0.0039, +0.0004] in A→B (bootstrap p = 0.112) and −0.0031 [95% CI −0.0049, −0.0013] in B→A (p = 0.004). GB-MRM is significantly better than the two non-tree models, than importance weighting with unlabelled target data (GB-IW) in A→B and than median imputation (GB-impute) in B→A; it is statistically indistinguishable from GB-impute in A→B. The in-site cost of masking is negligible (+0.0012 AUROC versus GB-native). H1 is therefore contradicted on N1 in both directions. In both directions the presence variant scores highest, the native-handling variants come next and the two masked variants (GB-MCAR, GB-MRM) score below them, so the natural shift did not reward robustness-oriented training. These N1 intervals condition on the two hospital systems: they quantify sampling variability of the stays within the target hospital, not variability across hospital systems (see Limitations).

### heart disease (N2) and the low-shift control (N3)

On the twelve ordered site pairs of N2 no paired comparison survives Holm correction; the smallest adjusted p is 0.062 (MLP-imp, which GB-MRM beats by +0.138 AUROC; Fig. S5d). Mean cross-site AUROC is 0.719 for GB-MRM, 0.743 for MCAR-only masking, 0.746 for CatBoost and 0.701 for GB-native. The sites have 123–303 patients and the unit-level SDs are about 0.1, so twelve units give little power. The in-site cost of masking is not negligible: the median in-site AUROC change versus GB-native is −0.0211, which violates the pre-registered limit of −0.005. H1 is not supported on N2.

N3 behaves as the control it was designed to be: observation rates differ by at most a few percentage points between stations, so there is almost no measurement shift to defend against (mean observation rate 96.6–99.1%). The tree-based methods lie within about 0.002 AUROC of each other (GB-native 0.897, GB-MRM 0.897; Table S16). GB-MRM is nominally below GB-native by −0.0006 [95% CI −0.0007, −0.0004] (Holm p <0.001), which is detectable with 132 units but of no practical size. Masking neither helps nor meaningfully harms when there is no shift to defend against.

### injected shift in twelve public tasks (C)

When missingness shift is injected into fully observed tables, training on masked copies matters. Averaged over the 84 dataset × scenario units, GB-MRM reaches a cross-site AUROC of 0.755 versus 0.707 for GB-native (+0.0484 [95% CI +0.0295, +0.0703]; GB-MRM is better in 83% of the units; Holm p <0.001), and it is significantly better than eight of the nine baselines (Fig. S5f). The exception is MCAR-only masking, which is nominally better than GB-MRM (−0.0039 [95% CI −0.0082, +0.0002] for GB-MRM − GB-MCAR; the interval of the mean difference includes zero, the Wilcoxon test gives Holm p 0.024), so H1 is contradicted on C by a very small margin. A post hoc split by duplicate-heavy datasets (Section S7) shows that the nominal disadvantage against MCAR-only masking is carried by the five datasets in which at least 5% of the test rows have an exact duplicate in the training split. The gain is concentrated in particular scenarios (Table S19, Fig. S8d). Under a large rate increase (SC1b, 10% → 70% MCAR) GB-MRM scores 0.746 against 0.715 for GB-native; when label-informative presence is lost at deployment (SC3) it scores 0.787 against 0.740; and when the association between presence and outcome is reversed (SC4) GB-native falls to 0.204, far below chance, while GB-MRM reaches 0.450 (GB-presence: 0.061). Where the deployment shift is a switch from MCAR to MAR (SC2) or a block outage of a fifth of the columns (SC5), GB-MRM and GB-MCAR differ from GB-native by less than 0.01 AUROC. In every scenario GB-MCAR is within 0.02 AUROC of GB-MRM or better: SC3 −0.0031, SC4 −0.0168 (GB-MRM − GB-MCAR). H3, which required MRM to beat MCAR-only masking on SC3 and SC4, is therefore not supported (Δ = −0.0031 and −0.0168; Holm p = 0.18 and 0.53; twelve datasets per scenario). The in-site cost of masking in C is negligible (median −0.0012).

A post hoc cluster-level re-analysis (Section S7) shows that the advantage over GB-native holds in every dataset (12 of 12), whereas the advantages over GB-impute and GB-MCAR are not distinguishable from zero at the dataset level, so "better than eight of nine baselines" is a statement about units, not about datasets.

![Fig. S5](../figures/fig03_main_results.png)

**Fig. S5** Cross-site AUROC under natural and injected shift. **a**, **b** N1 sepsis, mean (large symbol) and individual seeds (small symbols) per method; one common order in both panels. **c** Paired stay-level bootstrap difference GB-MRM − baseline (95% interval; seeds averaged). **d–f** Paired differences GB-MRM − baseline (mean over units with 95% percentile-bootstrap interval; Holm-adjusted Wilcoxon p in the labels) on N2 (12 pairs), N3 (132 pairs) and C (84 dataset × scenario units). Positive values favour GB-MRM.

### does MTRS predict the realised loss? (H2)

Pooled over N2, N3 and C, the Spearman correlation between a model's MTRS and its realised cross-site AUROC loss is ρ = 0.05 (95% CI −0.10 to 0.21, n = 228) for GB-native, far from the pre-registered requirement of a lower limit above 0.2; H2 is not supported. The scatter plot (Fig. S1a) shows why. Where the injected shift is a change of observation *rates* the diagnostic is accurate: in SC1b the mean MTRS (0.128) equals the mean realised loss (0.128) and ρ = 0.85 (95% CI 0.36 to 1.00). In the two label-informative scenarios the target is observed *more* often than the source (less missingness at deployment) while the association between presence and outcome is lost (SC3) or reversed (SC4). MTRS only simulates additional missingness, so it removes nothing, and it is essentially zero (SC3 0.000, SC4 0.000) although the realised loss is large (SC3 0.243, SC4 0.782). A rate-matched transplant cannot see an association shift, or a target that is observed more often than the source, by construction. *Post hoc*, leaving out these two scenarios raises the pooled correlation to ρ = 0.26 (95% CI 0.09 to 0.41, n = 204): positive and distinguishable from zero, but still weak and below the pre-registered bar.

On the natural shift of N1 the rate component explains only part of the loss (Section S7): 32% in A→B and 4% in B→A for GB-native. For GB-native the transplant reproduces 0.0108 of a realised loss of 0.0340 AUROC in A→B and 0.0035 of 0.0857 in B→A. Most of the loss between the two hospital systems therefore comes from something other than the marginal change of measurement rates (in B→A almost all of it); case mix, the timing of measurements or the clinical processes behind them are candidates that we did not test. Masked training lowers the rate component slightly in A→B (MTRS 0.0080 for GB-MRM, 0.0073 for GB-MCAR versus 0.0108 for GB-native), but this does not translate into a better cross-site AUROC.

## S5. What drives the stage-1 gain under injected shift? Ablations (RQ4)

The ablation variants (Table S27, Fig. S6) separate three possible explanations for the gain of GB-MRM over GB-native in C. *Data volume* is not the explanation: stacking three unmasked copies (MRM-dup) gives 0.7100 against 0.7068 for GB-native and 0.7552 for GB-MRM. *Mechanism diversity* is not the explanation either: removing the block-outage mechanism improves the full recipe (MRM-noBlock +0.0050 relative to GB-MRM, Holm p 0.016), removing MAR or MNAR changes it by −0.0053 and −0.0016, and MCAR-only masking is at least as good (GB-MCAR 0.7592). What does matter is the *amount* of masking: relative to GB-MRM, the mean AUROC changes by −0.0266 with one copy instead of three (Holm p <0.001), by +0.0112 with six copies (<0.001), by +0.0098 when the maximum masking rate is raised from 0.5 to 0.75 (<0.001) and by −0.0209 when it is lowered to 0.25 (<0.001). Masking the derived features instead of the raw events (MRM-featlevel) is no different from the full recipe (−0.0035), and adding the presence block (MRM-presence) loses most of the gain (0.7124), plausibly because the model can again rely on the signal that the deployment shift destroys (not tested separately). On N1 no variant exceeds GB-native (0.7648); the unmasked duplicate control alone already lowers the N1 AUROC to 0.7607 (GB-MRM 0.7593, GB-native 0.7648), so most of the N1 gap between GB-MRM and GB-native is attributable to stacking copies (which changes how early stopping and the regularisation of the trees behave) rather than to the masking itself. N1 has only two units, so these N1 comparisons are descriptive.

The pre-registered recipe draws the mechanism of each of the three copies independently, so a single model often sees few mechanisms. Replaying the random stream (Supplementary, `mrm_mechanism_coverage_N1.csv`), a GB-MRM model on N1 contains on average 2.5 distinct mechanisms among its three masked copies; MAR was drawn in 40% of the ten (direction, seed) models, MNAR in 70% and block outage in 60%. The leave-one-mechanism-out ablations are therefore partly confounded by which mechanisms happened to be realised (in the first N1 seed the MRM-noMAR and MRM-noMNAR models were identical because both drew three block outages), and they should be read as a sensitivity analysis of the recipe, not as a clean attribution.

**Early stopping on masked validation data (post hoc, A10).** A reviewer objection to the recipe is that early stopping on the *unmasked* validation split selects a model that is too reliant on the signals masking tries to remove. For the i.i.d. tabular testbeds we therefore reran GB-MRM and GB-MCAR with an early-stopping set made of the unmasked validation rows plus three copies masked with the same mixture (MRM-mval, MCAR-mval; Table S25). In C this helps both recipes slightly (MRM-mval versus GB-MRM +0.0032, Wilcoxon p < 0.001, ahead in 10 of 12 datasets; MCAR-mval versus GB-MCAR +0.0028, p < 0.001), but it does not change the ranking: MRM-mval remains below MCAR-mval (−0.0036, p = 0.002, ahead in only 2 of 12 datasets) and both remain far above GB-native (0.758 and 0.762 versus 0.707). In N2, MRM-mval raises the mean cross-site AUROC from 0.719 to 0.731 (p = 0.110) and the in-site AUROC from 0.709 to 0.740, against 0.757 for GB-native, so part of the in-site cost in small sites is an early-stopping effect; MCAR-mval is unchanged (+0.0014). The N1 features are derived from event sequences and this variant is not defined there. None of these comparisons is part of the pre-registered hypotheses, none is corrected for multiplicity, and none changes a verdict on H1–H3.

![Fig. S6](../figures/fig07_ablation.png)

**Fig. S6** Ablations of the MRM design. Difference in mean cross-site AUROC to the full GB-MRM (positive = better than full GB-MRM); blue: MRM variants, orange: GB-native and GB-MCAR. N2 and C show the mean paired difference over units with a 95% percentile-bootstrap interval; N1 has two units and shows point differences only. MRM-dup: three unmasked copies (volume control); MRM-strat: post hoc variant with mechanisms drawn without replacement.

## S6. Robustness, training size and tuning (RQ5)

Adding random missingness to the target hospital (Fig. S7a, Table S22) reproduces the premise of the study for the presence variant. Relative to GB-native, GB-presence is +0.0044 AUROC without extra missingness, −0.0082 with 50% and −0.0144 with 70% extra missingness (paired over the ten direction × seed cells; at 70% it is lower in every cell). Masked training does not overtake native handling at any level: GB-MRM is −0.0056, −0.0041 and −0.0043 at 0%, 30% and 70% extra missingness, and GB-MCAR −0.0031, −0.0017 and −0.0013. Full outage of the laboratory feed changes all methods by less than 0.002 AUROC relative to GB-native (GB-MRM −0.0017), and under measurement noise the presence variant gains (+0.0085 at 0.3 SD) while GB-MRM loses (−0.0065). With ten paired cells per level these sweeps are descriptive; no formal test was planned for them.

Reducing the number of source training stays (Fig. S7d, Table S23) did not reveal a small-sample regime in which masking helps: GB-MRM relative to GB-native is −0.0088 with 5% of the training stays, −0.0016 with 10%, −0.0001 with 25% and −0.0089 with 50%.

The tuned-baseline check (Table S26) selected one of twelve LightGBM configurations per method by source-validation AUROC on N2, four N3 stations and four C tasks. It does not change the conclusions: on C the tuned GB-MRM exceeds the tuned GB-native by +0.0473 AUROC but not the tuned MCAR-only model (0.7891 versus 0.7841), and the N2 and N3 differences to GB-native are small (+0.0114 and −0.0007).

*Post hoc*, to test whether the instability of independent mechanism draws explains the weak performance of the recipe, MRM-strat draws the three mechanisms without replacement (every model then sees three different families). It did not help: its mean cross-site AUROC is 0.7566 on N1 (GB-MRM 0.7593), 0.7162 on N2 (0.7194) and 0.7488 on C (0.7552; Holm p 0.170 against GB-MRM). The instability is a property of the recipe that should be understood by users, but it does not account for the negative result.

![Fig. S7](../figures/fig08_robustness.png)

**Fig. S7** Robustness of the N1 result, paired with GB-native over the ten direction × seed cells (mean and t-based 95% interval). **a** Extra random missingness added to the target hospital. **b** Fraction of target stays with a complete laboratory-feed outage. **c** Gaussian measurement noise (in units of each variable's SD). **d** Training-set size (share of source training stays); **e** GB-native cross-site AUROC by training-set size and direction.

![Fig. S8](../figures/fig12_error_analysis.png)

**Fig. S8** Error analysis. **a** N1 A→B AUROC by hours since ICU admission. **b** N1 A→B AUROC by tercile of stay-level laboratory measurement density in the target hospital. **c** C series: per-unit AUROC difference GB-MRM − GB-native, sorted. **d** C series: mean AUROC difference to GB-native per scenario for GB-MRM and GB-MCAR.

## S7. Cluster-level and duplicate-row sensitivity, and the N1 loss decomposition (stage 1, post hoc)

**Cluster-level sensitivity (post hoc).** The units of N2, N3 and C are not independent: pairs share a source site or station, and the seven scenarios of C share a dataset. When the dataset (C), the source station (N3) or the source site (N2) is resampled as a cluster instead (Table S24), GB-MRM remains ahead of GB-native in C in 12 of 12 datasets (+0.0484 [95% CI +0.0361, +0.0599]). It is, however, no longer distinguishable from GB-impute (+0.0107 [95% CI −0.0001, +0.0213]) or GB-MCAR (−0.0039 [95% CI −0.0078, +0.0003]), so the statement that GB-MRM beats eight of nine baselines holds for the unit-level tests but not for the dataset-level analysis. In N3, GB-MRM is below GB-native in all but 1 of 12 source-station clusters (−0.0006 [95% CI −0.0008, −0.0004]). With four source sites the N2 intervals are wide (GB-MRM − GB-MCAR: −0.0233 [95% CI −0.0534, +0.0003]) and we draw no conclusion from them.

![Fig. S9](../figures/fig11_mtrs_vs_degradation.png)

**Fig. S9** MTRS against realised cross-site AUROC loss for GB-native (**a**) and GB-MRM (**b**); one point per unit (N2 site pairs, N3 station pairs, C dataset × scenario) and the two N1 directions. The points at MTRS ≈ 0 with a large realised loss are the label-informative scenarios of C, where the target is observed more often than the source and the association between presence and outcome changes; a rate-matched transplant cannot reproduce such a shift.

**Table S9** Natural shift in N1: realised cross-site AUROC loss and the part reproduced by the rate-matched mask transplant (MTRS), mean over five seeds.

| Direction | Method | Realised AUROC loss | MTRS (rate component) | MTRS / loss |
|---|---|---|---|---|
| A→B | GB-IW | 0.0384 | 0.0177 | 46% |
| A→B | GB-MCAR | 0.0440 | 0.0073 | 17% |
| A→B | GB-MRM | 0.0443 | 0.0080 | 18% |
| A→B | GB-native | 0.0340 | 0.0108 | 32% |
| A→B | GB-presence | 0.0354 | 0.0234 | 66% |
| B→A | GB-IW | 0.0836 | 0.0062 | 7% |
| B→A | GB-MCAR | 0.0861 | 0.0030 | 4% |
| B→A | GB-MRM | 0.0889 | 0.0034 | 4% |
| B→A | GB-native | 0.0857 | 0.0035 | 4% |
| B→A | GB-presence | 0.0935 | 0.0038 | 4% |

## S8. Stage-2 stress-test values

**Table S10** Stage 2: mean MTRS (rate-matched transplant, label-free), ARS (association removal, source labels) and realised cross-site degradation per method, for the natural testbeds and for C with and without the informative-presence scenarios. ABM lowers ARS by design.

| Testbed / scenario | Quantity | GB-native | GB-presence | GB-MCAR | GB-MRM | GB-ABM | GB-ABM-pure |
|---|---|---|---|---|---|---|---|
| N1 A→B | MTRS | 0.0108 | 0.0234 | 0.0073 | 0.0080 | 0.0084 | 0.0085 |
| N1 A→B | ARS | 0.0048 | 0.0201 | 0.0042 | 0.0041 | 0.0024 | 0.0022 |
| N1 A→B | realised degradation | 0.0340 | 0.0354 | 0.0440 | 0.0443 | 0.0415 | 0.0453 |
| N1 B→A | MTRS | 0.0035 | 0.0038 | 0.0030 | 0.0034 | 0.0048 | 0.0021 |
| N1 B→A | ARS | 0.0122 | 0.0235 | 0.0108 | 0.0121 | 0.0021 | −0.0025 |
| N1 B→A | realised degradation | 0.0857 | 0.0935 | 0.0861 | 0.0889 | 0.0794 | 0.0752 |
| N2 | MTRS | 0.0656 | 0.0817 | 0.0235 | 0.0405 | 0.0386 | 0.0320 |
| N2 | ARS | 0.0862 | 0.1205 | 0.0226 | 0.0284 | 0.0110 | −0.0059 |
| N2 | realised degradation | 0.0560 | 0.0460 | −0.0006 | −0.0100 | 0.0033 | −0.0211 |
| C, SC3 and SC4 | MTRS | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0005 | 0.0002 |
| C, SC3 and SC4 | ARS | 0.2782 | 0.3363 | 0.2088 | 0.2136 | 0.1261 | 0.0360 |
| C, SC3 and SC4 | realised degradation | 0.5128 | 0.6508 | 0.3412 | 0.3530 | 0.1825 | 0.0324 |
| C, other scenarios | MTRS | 0.0399 | 0.0412 | 0.0328 | 0.0324 | 0.0304 | 0.0303 |
| C, other scenarios | ARS | 0.0101 | 0.0101 | 0.0059 | 0.0066 | 0.0023 | 0.0010 |
| C, other scenarios | realised degradation | 0.0349 | 0.0346 | 0.0259 | 0.0272 | 0.0266 | 0.0255 |

## S9. Stage-3 details

**Table S11** Stage 3 (A15): held-out replication on nine OpenML tasks, mean cross-site AUROC of GB-native and the paired differences GB-ABM − GB-MCAR and GB-ABM − GB-native per scenario (percentile bootstrap over the datasets; ARS of GB-native for reference).

| Scenario | GB-native | ARS (native) | ABM − MCAR | 95% CI | datasets favouring ABM | ABM − native | 95% CI  |
|---|---|---|---|---|---|---|---|
| SC0 no shift | 0.8275 | 0.002 | +0.0003 | [−0.0006, +0.0012] | 6/9 | +0.0002 | [−0.0005, +0.0009] |
| SC1a rate 10→40% | 0.8040 | 0.002 | +0.0003 | [−0.0010, +0.0016] | 4/9 | +0.0089 | [+0.0073, +0.0107] |
| SC1b rate 10→70% | 0.7249 | 0.002 | +0.0004 | [−0.0016, +0.0025] | 6/9 | +0.0225 | [+0.0190, +0.0260] |
| SC2 mechanism | 0.8272 | 0.002 | −0.0000 | [−0.0007, +0.0007] | 4/9 | +0.0006 | [+0.0000, +0.0012] |
| SC5 block outage | 0.8364 | 0.002 | +0.0008 | [−0.0004, +0.0022] | 5/9 | +0.0026 | [+0.0011, +0.0040] |
| NC3 label-free control | 0.8266 | 0.002 | +0.0011 | [−0.0003, +0.0035] | 6/9 | +0.0008 | [−0.0004, +0.0028] |
| SW1 gap 0.1 | 0.7813 | 0.121 | +0.0112 | [+0.0052, +0.0181] | 9/9 | +0.0444 | [+0.0263, +0.0622] |
| SW2 gap 0.2 | 0.7246 | 0.255 | +0.0357 | [+0.0195, +0.0531] | 9/9 | +0.0928 | [+0.0682, +0.1168] |
| SC3 gap 0.3 | 0.6815 | 0.325 | +0.0543 | [+0.0364, +0.0721] | 9/9 | +0.1259 | [+0.1052, +0.1469] |
| SW4 gap 0.4 | 0.6518 | 0.354 | +0.0783 | [+0.0588, +0.0988] | 9/9 | +0.1475 | [+0.1212, +0.1682] |
| SP3 25% of variables | 0.7316 | 0.226 | +0.0428 | [+0.0254, +0.0598] | 9/9 | +0.0794 | [+0.0561, +0.1031] |
| CV3 covariate-driven | 0.8251 | 0.011 | +0.0008 | [+0.0001, +0.0014] | 6/9 | +0.0019 | [+0.0007, +0.0032] |
| SC4 gap 0.3, reversed | 0.1330 | 0.325 | +0.2282 | [+0.1748, +0.2917] | 9/9 | +0.4217 | [+0.2915, +0.5587] |

**Table S12** Stage 3: how well each source-only score separates units with an injected presence–label association from units without one (detection AUROC, intervals resample datasets), and the share of units flagged by the fixed rule score > 0.02.

| Score | Detection AUROC (development) | Detection AUROC (held-out) | Absent units flagged (> 0.02), development | Absent units flagged (> 0.02), held-out | Present units flagged, development / held-out |
|---|---|---|---|---|---|
| MTRS (rate-matched transplant) | 0.147 [0.093, 0.224] | 0.273 [0.228, 0.319] | 0.42 [0.33, 0.49] | 0.41 [0.33, 0.48] | 0.00 / 0.00 |
| ARS (raw, A11) | 0.973 [0.964, 0.989] | 0.997 [0.991, 1.000] | 0.19 [0.04, 0.38] | 0.00 [0.00, 0.00] | 0.94 / 0.86 |
| ARS excess (permutation null, A14) | 0.976 [0.966, 0.991] | 0.997 [0.989, 1.000] |  |  |  |
| ARS^val (validation table, A16) | 0.986 [0.975, 0.996] | 1.000 [1.000, 1.000] | 0.01 [0.00, 0.04] | 0.00 [0.00, 0.00] | 0.92 / 0.86 |
| E = max(MTRS, ARS) | 0.892 [0.869, 0.917] | 0.903 [0.869, 0.935] | 0.57 [0.42, 0.72] | 0.41 [0.33, 0.48] | 0.94 / 0.86 |
| max(MTRS, ARS excess) | 0.891 [0.866, 0.917] | 0.902 [0.867, 0.934] |  |  |  |
| max(MTRS, ARS^val) | 0.889 [0.866, 0.909] | 0.903 [0.867, 0.933] | 0.43 [0.35, 0.50] | 0.41 [0.33, 0.48] | 0.92 / 0.86 |

**Table S13** Stage 3 (descriptive): sensitivity of the flagging rule "score > threshold" to the threshold; units are dataset × scenario; intervals resample datasets.

| Threshold | Score | Absent flagged, development | Present flagged, development | Absent flagged, held-out | Present flagged, held-out |
|---|---|---|---|---|---|
| 0.005 | ARS (raw) | 0.62 [0.38, 0.88] | 1.00 | 0.11 [0.00, 0.33] | 1.00 |
| 0.005 | ARS^val | 0.26 [0.12, 0.42] | 0.98 | 0.00 [0.00, 0.00] | 0.98 |
| 0.01 | ARS (raw) | 0.44 [0.22, 0.67] | 0.96 | 0.00 [0.00, 0.00] | 0.97 |
| 0.01 | ARS^val | 0.06 [0.00, 0.14] | 0.95 | 0.00 [0.00, 0.00] | 0.94 |
| 0.02 | ARS (raw) | 0.19 [0.04, 0.38] | 0.94 | 0.00 [0.00, 0.00] | 0.86 |
| 0.02 | ARS^val | 0.01 [0.00, 0.04] | 0.92 | 0.00 [0.00, 0.00] | 0.86 |
| 0.03 | ARS (raw) | 0.06 [0.00, 0.17] | 0.90 | 0.00 [0.00, 0.00] | 0.86 |
| 0.03 | ARS^val | 0.00 [0.00, 0.00] | 0.86 | 0.00 [0.00, 0.00] | 0.86 |
| 0.05 | ARS (raw) | 0.00 [0.00, 0.00] | 0.86 | 0.00 [0.00, 0.00] | 0.81 |
| 0.05 | ARS^val | 0.00 [0.00, 0.00] | 0.83 | 0.00 [0.00, 0.00] | 0.81 |

**Table S14** Stage 3: association exposure of GB-native on the natural testbeds; the permutation test of A14 treats rows as independent, which they are not in N1 and N3.

| Testbed | Loss | MTRS | ARS (raw) | Null mean (A14) | ARS excess (A14) | ARS_rev | ARS^val | Fits with p < 0.05 |
|---|---|---|---|---|---|---|---|---|
| N1 sepsis A↔B (2 directions) | 0.060 | 0.007 | 0.008 | 0.000 | 0.008 | −0.004 | 0.009 | 1.00 |
| N2 heart disease (12 pairs) | 0.056 | 0.066 | 0.086 | 0.011 | 0.075 | −0.015 | 0.107 | 0.55 |
| N3 air quality (132 pairs) | 0.008 | 0.000 | 0.000 | 0.000 | 0.000 | −0.000 | 0.000 | 0.35 |

**Table S15** Stage 3 (exploratory): diagnose-then-treat policy, GB-ABM only when the gate exceeds 0.02, mean cross-site AUROC over units.

| Gate | Testbed | Units | Share ABM | Always native | Always ABM | Policy | Best of the two |
|---|---|---|---|---|---|---|---|
| max(MTRS, ARS excess) | development N1 | 2 | 0.00 | 0.7648 | 0.7630 | 0.7648 | 0.7653 |
| max(MTRS, ARS excess) | development N2 | 12 | 1.00 | 0.7014 | 0.7365 | 0.7365 | 0.7505 |
| max(MTRS, ARS excess) | development N3 | 132 | 0.00 | 0.8972 | 0.8960 | 0.8972 | 0.8973 |
| max(MTRS, ARS excess) | development C | 156 | 0.76 | 0.7425 | 0.8094 | 0.8086 | 0.8101 |
| max(MTRS, ARS excess) | held-out C | 117 | 0.65 | 0.7212 | 0.7942 | 0.7939 | 0.7943 |
| max(MTRS, ARS^val) | development N1 | 2 | 0.00 | 0.7648 | 0.7630 | 0.7648 | 0.7653 |
| max(MTRS, ARS^val) | development N2 | 12 | 1.00 | 0.7014 | 0.7365 | 0.7365 | 0.7505 |
| max(MTRS, ARS^val) | development N3 | 132 | 0.00 | 0.8972 | 0.8960 | 0.8972 | 0.8973 |
| max(MTRS, ARS^val) | development C | 156 | 0.69 | 0.7425 | 0.8094 | 0.8081 | 0.8101 |
| max(MTRS, ARS^val) | held-out C | 117 | 0.65 | 0.7212 | 0.7942 | 0.7939 | 0.7943 |

## S10. Further tables and figures

**Table S16** Main results for every method and testbed: mean ± SD over units of the seed-averaged metric (units: N1 = 2 directions, N2 = 12 site pairs, N3 = 132 station pairs, C = dataset × scenario).

| Testbed | Method | Cross-site AUROC | In-site AUROC | AUROC loss | AUPRC (cross) | Brier (cross) | ECE (cross) | Units |
|---|---|---|---|---|---|---|---|---|
| N1 sepsis | LR-imp | 0.705 ± 0.008 | 0.791 ± 0.006 | 0.086 ± 0.002 | 0.042 ± 0.006 | 0.0139 ± 0.0041 | 0.0085 ± 0.0038 | 2 |
| N1 sepsis | MLP-imp | 0.675 ± 0.045 | 0.795 ± 0.012 | 0.120 ± 0.032 | 0.035 ± 0.012 | 0.0130 ± 0.0037 | 0.0057 ± 0.0006 | 2 |
| N1 sepsis | XGB-native | 0.766 ± 0.016 | 0.827 ± 0.022 | 0.061 ± 0.037 | 0.053 ± 0.008 | 0.0135 ± 0.0039 | 0.0066 ± 0.0007 | 2 |
| N1 sepsis | CatBoost-native | 0.765 ± 0.017 | 0.828 ± 0.021 | 0.063 ± 0.037 | 0.053 ± 0.008 | 0.0135 ± 0.0039 | 0.0063 ± 0.0007 | 2 |
| N1 sepsis | GB-native | 0.765 ± 0.015 | 0.825 ± 0.022 | 0.060 ± 0.037 | 0.052 ± 0.007 | 0.0131 ± 0.0041 | 0.0056 ± 0.0009 | 2 |
| N1 sepsis | GB-presence | 0.769 ± 0.017 | 0.834 ± 0.024 | 0.064 ± 0.041 | 0.051 ± 0.008 | 0.0136 ± 0.0036 | 0.0063 ± 0.0007 | 2 |
| N1 sepsis | GB-impute | 0.758 ± 0.016 | 0.821 ± 0.019 | 0.063 ± 0.035 | 0.050 ± 0.003 | 0.0133 ± 0.0042 | 0.0054 ± 0.0027 | 2 |
| N1 sepsis | GB-MCAR | 0.762 ± 0.012 | 0.827 ± 0.018 | 0.065 ± 0.030 | 0.050 ± 0.007 | 0.0136 ± 0.0043 | 0.0066 ± 0.0028 | 2 |
| N1 sepsis | GB-IW | 0.755 ± 0.001 | 0.816 ± 0.031 | 0.061 ± 0.032 | 0.049 ± 0.011 | 0.0133 ± 0.0041 | 0.0061 ± 0.0024 | 2 |
| N1 sepsis | GB-MRM | 0.759 ± 0.013 | 0.826 ± 0.019 | 0.067 ± 0.031 | 0.049 ± 0.005 | 0.0137 ± 0.0042 | 0.0067 ± 0.0027 | 2 |
| N2 heart | LR-imp | 0.693 ± 0.137 | 0.725 ± 0.209 | 0.032 ± 0.197 | 0.798 ± 0.152 | 0.2786 ± 0.1213 | 0.2840 ± 0.1318 | 12 |
| N2 heart | MLP-imp | 0.582 ± 0.154 | 0.680 ± 0.201 | 0.098 ± 0.107 | 0.706 ± 0.228 | 0.2833 ± 0.0572 | 0.3096 ± 0.1313 | 12 |
| N2 heart | XGB-native | 0.698 ± 0.133 | 0.744 ± 0.171 | 0.046 ± 0.116 | 0.771 ± 0.190 | 0.2919 ± 0.1267 | 0.3406 ± 0.1461 | 12 |
| N2 heart | CatBoost-native | 0.746 ± 0.096 | 0.795 ± 0.105 | 0.049 ± 0.104 | 0.821 ± 0.120 | 0.2251 ± 0.0358 | 0.2638 ± 0.0894 | 12 |
| N2 heart | GB-native | 0.701 ± 0.110 | 0.757 ± 0.147 | 0.056 ± 0.140 | 0.786 ± 0.158 | 0.2881 ± 0.1232 | 0.3349 ± 0.1351 | 12 |
| N2 heart | GB-presence | 0.712 ± 0.104 | 0.758 ± 0.148 | 0.046 ± 0.133 | 0.794 ± 0.142 | 0.2820 ± 0.1221 | 0.3263 ± 0.1343 | 12 |
| N2 heart | GB-impute | 0.737 ± 0.097 | 0.734 ± 0.192 | −0.003 ± 0.148 | 0.808 ± 0.140 | 0.2838 ± 0.1219 | 0.3295 ± 0.1393 | 12 |
| N2 heart | GB-MCAR | 0.743 ± 0.078 | 0.742 ± 0.157 | −0.001 ± 0.162 | 0.816 ± 0.108 | 0.2637 ± 0.1209 | 0.2964 ± 0.1340 | 12 |
| N2 heart | GB-IW | 0.716 ± 0.108 | 0.770 ± 0.127 | 0.054 ± 0.144 | 0.787 ± 0.152 | 0.2943 ± 0.1308 | 0.3317 ± 0.1344 | 12 |
| N2 heart | GB-MRM | 0.719 ± 0.072 | 0.709 ± 0.191 | −0.010 ± 0.174 | 0.791 ± 0.132 | 0.2724 ± 0.1285 | 0.2983 ± 0.1398 | 12 |
| N3 air (control) | LR-imp | 0.881 ± 0.009 | 0.888 ± 0.010 | 0.006 ± 0.014 | 0.793 ± 0.021 | 0.1373 ± 0.0083 | 0.0493 ± 0.0126 | 132 |
| N3 air (control) | MLP-imp | 0.890 ± 0.012 | 0.899 ± 0.008 | 0.010 ± 0.014 | 0.807 ± 0.026 | 0.1314 ± 0.0094 | 0.0420 ± 0.0131 | 132 |
| N3 air (control) | XGB-native | 0.897 ± 0.009 | 0.905 ± 0.009 | 0.008 ± 0.015 | 0.813 ± 0.019 | 0.1263 ± 0.0087 | 0.0322 ± 0.0137 | 132 |
| N3 air (control) | CatBoost-native | 0.898 ± 0.009 | 0.905 ± 0.008 | 0.007 ± 0.014 | 0.818 ± 0.018 | 0.1261 ± 0.0101 | 0.0325 ± 0.0210 | 132 |
| N3 air (control) | GB-native | 0.897 ± 0.009 | 0.905 ± 0.010 | 0.008 ± 0.015 | 0.813 ± 0.020 | 0.1257 ± 0.0084 | 0.0301 ± 0.0094 | 132 |
| N3 air (control) | GB-presence | 0.897 ± 0.009 | 0.905 ± 0.010 | 0.008 ± 0.015 | 0.813 ± 0.019 | 0.1273 ± 0.0091 | 0.0354 ± 0.0173 | 132 |
| N3 air (control) | GB-impute | 0.897 ± 0.009 | 0.905 ± 0.010 | 0.008 ± 0.015 | 0.812 ± 0.020 | 0.1265 ± 0.0087 | 0.0323 ± 0.0130 | 132 |
| N3 air (control) | GB-MCAR | 0.896 ± 0.008 | 0.904 ± 0.010 | 0.008 ± 0.015 | 0.813 ± 0.019 | 0.1269 ± 0.0085 | 0.0324 ± 0.0133 | 132 |
| N3 air (control) | GB-IW | 0.897 ± 0.009 | 0.905 ± 0.010 | 0.008 ± 0.015 | 0.812 ± 0.020 | 0.1268 ± 0.0089 | 0.0330 ± 0.0141 | 132 |
| N3 air (control) | GB-MRM | 0.897 ± 0.009 | 0.905 ± 0.010 | 0.008 ± 0.015 | 0.813 ± 0.020 | 0.1261 ± 0.0084 | 0.0291 ± 0.0096 | 132 |
| C injected | LR-imp | 0.619 ± 0.263 | 0.838 ± 0.140 | 0.219 ± 0.324 | 0.457 ± 0.257 | 0.2582 ± 0.2284 | 0.2047 ± 0.2550 | 84 |
| C injected | MLP-imp | 0.628 ± 0.260 | 0.838 ± 0.148 | 0.210 ± 0.317 | 0.463 ± 0.269 | 0.2220 ± 0.1672 | 0.1861 ± 0.2010 | 84 |
| C injected | XGB-native | 0.705 ± 0.241 | 0.877 ± 0.124 | 0.173 ± 0.273 | 0.521 ± 0.275 | 0.1818 ± 0.1501 | 0.1262 ± 0.1677 | 84 |
| C injected | CatBoost-native | 0.698 ± 0.251 | 0.877 ± 0.124 | 0.179 ± 0.287 | 0.523 ± 0.268 | 0.1885 ± 0.1509 | 0.1407 ± 0.1759 | 84 |
| C injected | GB-native | 0.707 ± 0.239 | 0.878 ± 0.123 | 0.171 ± 0.271 | 0.523 ± 0.274 | 0.1834 ± 0.1521 | 0.1263 ± 0.1692 | 84 |
| C injected | GB-presence | 0.668 ± 0.280 | 0.878 ± 0.125 | 0.211 ± 0.323 | 0.506 ± 0.279 | 0.1930 ± 0.1666 | 0.1480 ± 0.2025 | 84 |
| C injected | GB-impute | 0.744 ± 0.197 | 0.875 ± 0.119 | 0.131 ± 0.212 | 0.549 ± 0.274 | 0.1598 ± 0.1205 | 0.1001 ± 0.1280 | 84 |
| C injected | GB-MCAR | 0.759 ± 0.182 | 0.875 ± 0.120 | 0.116 ± 0.193 | 0.556 ± 0.265 | 0.1599 ± 0.1067 | 0.1030 ± 0.1168 | 84 |
| C injected | GB-IW | 0.705 ± 0.235 | 0.875 ± 0.124 | 0.170 ± 0.264 | 0.520 ± 0.271 | 0.1966 ± 0.1637 | 0.1465 ± 0.1805 | 84 |
| C injected | GB-MRM | 0.755 ± 0.183 | 0.876 ± 0.121 | 0.120 ± 0.196 | 0.552 ± 0.266 | 0.1599 ± 0.1076 | 0.1008 ± 0.1168 | 84 |

**Table S17** Paired comparisons of GB-MRM with each baseline (mean difference of cross-site AUROC over units, bootstrap interval, two-sided Wilcoxon p with Holm adjustment over nine baselines, rank-biserial correlation and win rate).

| Family | Baseline | Units | Mean Δ AUROC [95% CI] | Median Δ | Win rate | Rank-biserial r | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|---|
| N2 | LR-imp | 12 | +0.0266 [−0.0233, +0.0848] | +0.0016 | 50% | +0.15 | 0.677 | 1.000 |
| N2 | MLP-imp | 12 | +0.1375 [+0.0656, +0.2122] | +0.1187 | 83% | +0.85 | 0.007 | 0.062 |
| N2 | XGB-native | 12 | +0.0215 [−0.0255, +0.0780] | −0.0041 | 42% | +0.00 | 1.000 | 1.000 |
| N2 | CatBoost-native | 12 | −0.0264 [−0.0513, +0.0070] | −0.0354 | 17% | −0.64 | 0.052 | 0.366 |
| N2 | GB-native | 12 | +0.0180 [−0.0162, +0.0598] | +0.0085 | 58% | +0.05 | 0.910 | 1.000 |
| N2 | GB-presence | 12 | +0.0075 [−0.0209, +0.0434] | −0.0029 | 50% | +0.03 | 0.970 | 1.000 |
| N2 | GB-impute | 12 | −0.0172 [−0.0471, +0.0175] | −0.0276 | 33% | −0.41 | 0.233 | 1.000 |
| N2 | GB-MCAR | 12 | −0.0233 [−0.0412, −0.0060] | −0.0218 | 25% | −0.67 | 0.042 | 0.340 |
| N2 | GB-IW | 12 | +0.0032 [−0.0266, +0.0398] | −0.0181 | 33% | −0.21 | 0.569 | 1.000 |
| N3 | LR-imp | 132 | +0.0154 [+0.0143, +0.0164] | +0.0153 | 100% | +1.00 | <0.001 | <0.001 |
| N3 | MLP-imp | 132 | +0.0068 [+0.0055, +0.0083] | +0.0043 | 89% | +0.91 | <0.001 | <0.001 |
| N3 | XGB-native | 132 | −0.0005 [−0.0008, −0.0003] | −0.0004 | 37% | −0.42 | <0.001 | <0.001 |
| N3 | CatBoost-native | 132 | −0.0017 [−0.0021, −0.0014] | −0.0019 | 15% | −0.76 | <0.001 | <0.001 |
| N3 | GB-native | 132 | −0.0006 [−0.0007, −0.0004] | −0.0007 | 26% | −0.63 | <0.001 | <0.001 |
| N3 | GB-presence | 132 | −0.0005 [−0.0006, −0.0003] | −0.0006 | 29% | −0.55 | <0.001 | <0.001 |
| N3 | GB-impute | 132 | −0.0002 [−0.0003, −0.0000] | −0.0002 | 36% | −0.26 | 0.009 | 0.026 |
| N3 | GB-MCAR | 132 | +0.0002 [−0.0000, +0.0004] | +0.0003 | 58% | +0.16 | 0.103 | 0.207 |
| N3 | GB-IW | 132 | −0.0000 [−0.0002, +0.0002] | −0.0001 | 49% | −0.06 | 0.564 | 0.564 |
| C | LR-imp | 84 | +0.1360 [+0.1076, +0.1682] | +0.0868 | 90% | +0.98 | <0.001 | <0.001 |
| C | MLP-imp | 84 | +0.1273 [+0.0988, +0.1599] | +0.0950 | 93% | +0.98 | <0.001 | <0.001 |
| C | XGB-native | 84 | +0.0505 [+0.0305, +0.0742] | +0.0118 | 80% | +0.78 | <0.001 | <0.001 |
| C | CatBoost-native | 84 | +0.0574 [+0.0335, +0.0877] | +0.0097 | 80% | +0.72 | <0.001 | <0.001 |
| C | GB-native | 84 | +0.0484 [+0.0295, +0.0703] | +0.0093 | 83% | +0.76 | <0.001 | <0.001 |
| C | GB-presence | 84 | +0.0876 [+0.0545, +0.1231] | +0.0101 | 81% | +0.79 | <0.001 | <0.001 |
| C | GB-impute | 84 | +0.0107 [+0.0025, +0.0190] | +0.0040 | 71% | +0.45 | <0.001 | <0.001 |
| C | GB-MCAR | 84 | −0.0039 [−0.0082, +0.0002] | −0.0012 | 36% | −0.28 | 0.024 | 0.024 |
| C | GB-IW | 84 | +0.0500 [+0.0317, +0.0714] | +0.0171 | 89% | +0.90 | <0.001 | <0.001 |
| C:SC0 | LR-imp | 12 | +0.0657 [+0.0395, +0.0935] | +0.0642 | 92% | +0.97 | <0.001 | 0.009 |
| C:SC0 | MLP-imp | 12 | +0.0586 [+0.0329, +0.0923] | +0.0404 | 92% | +0.97 | <0.001 | 0.009 |
| C:SC0 | XGB-native | 12 | +0.0052 [−0.0013, +0.0123] | +0.0015 | 67% | +0.41 | 0.233 | 1.000 |
| C:SC0 | CatBoost-native | 12 | +0.0055 [−0.0003, +0.0127] | +0.0020 | 67% | +0.44 | 0.204 | 1.000 |
| C:SC0 | GB-native | 12 | +0.0023 [−0.0023, +0.0068] | +0.0015 | 75% | +0.36 | 0.301 | 1.000 |
| C:SC0 | GB-presence | 12 | +0.0014 [−0.0028, +0.0056] | +0.0001 | 50% | +0.15 | 0.677 | 1.000 |
| C:SC0 | GB-impute | 12 | +0.0031 [−0.0012, +0.0076] | +0.0019 | 75% | +0.49 | 0.151 | 1.000 |
| C:SC0 | GB-MCAR | 12 | +0.0010 [−0.0033, +0.0063] | −0.0003 | 42% | −0.15 | 0.677 | 1.000 |
| C:SC0 | GB-IW | 12 | +0.0038 [−0.0018, +0.0113] | +0.0008 | 58% | +0.28 | 0.424 | 1.000 |
| C:SC1a | LR-imp | 12 | +0.0996 [+0.0673, +0.1269] | +0.1094 | 92% | +0.97 | <0.001 | 0.006 |
| C:SC1a | MLP-imp | 12 | +0.1032 [+0.0714, +0.1373] | +0.0957 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC1a | XGB-native | 12 | +0.0101 [+0.0033, +0.0165] | +0.0118 | 83% | +0.74 | 0.021 | 0.063 |
| C:SC1a | CatBoost-native | 12 | +0.0074 [+0.0033, +0.0118] | +0.0076 | 92% | +0.87 | 0.005 | 0.020 |
| C:SC1a | GB-native | 12 | +0.0118 [+0.0062, +0.0177] | +0.0093 | 92% | +0.95 | 0.001 | 0.007 |
| C:SC1a | GB-presence | 12 | +0.0133 [+0.0076, +0.0204] | +0.0091 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC1a | GB-impute | 12 | +0.0023 [−0.0044, +0.0086] | +0.0036 | 75% | +0.28 | 0.424 | 0.467 |
| C:SC1a | GB-MCAR | 12 | −0.0021 [−0.0050, +0.0006] | −0.0013 | 33% | −0.41 | 0.233 | 0.467 |
| C:SC1a | GB-IW | 12 | +0.0209 [+0.0151, +0.0269] | +0.0193 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC1b | LR-imp | 12 | +0.1103 [+0.0775, +0.1412] | +0.1067 | 92% | +0.97 | <0.001 | 0.008 |
| C:SC1b | MLP-imp | 12 | +0.1222 [+0.0870, +0.1558] | +0.1291 | 92% | +0.97 | <0.001 | 0.008 |
| C:SC1b | XGB-native | 12 | +0.0289 [+0.0169, +0.0404] | +0.0288 | 92% | +0.97 | <0.001 | 0.008 |
| C:SC1b | CatBoost-native | 12 | +0.0199 [+0.0036, +0.0354] | +0.0198 | 75% | +0.64 | 0.052 | 0.104 |
| C:SC1b | GB-native | 12 | +0.0317 [+0.0191, +0.0440] | +0.0334 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC1b | GB-presence | 12 | +0.0332 [+0.0170, +0.0515] | +0.0266 | 83% | +0.92 | 0.002 | 0.010 |
| C:SC1b | GB-impute | 12 | +0.0230 [+0.0084, +0.0377] | +0.0294 | 83% | +0.82 | 0.009 | 0.028 |
| C:SC1b | GB-MCAR | 12 | −0.0011 [−0.0068, +0.0042] | −0.0012 | 33% | −0.18 | 0.622 | 0.622 |
| C:SC1b | GB-IW | 12 | +0.0408 [+0.0269, +0.0555] | +0.0428 | 92% | +0.97 | <0.001 | 0.008 |
| C:SC2 | LR-imp | 12 | +0.0550 [+0.0316, +0.0795] | +0.0510 | 83% | +0.92 | 0.002 | 0.020 |
| C:SC2 | MLP-imp | 12 | +0.0499 [+0.0275, +0.0779] | +0.0330 | 92% | +0.97 | <0.001 | 0.009 |
| C:SC2 | XGB-native | 12 | +0.0003 [−0.0018, +0.0024] | +0.0006 | 58% | +0.05 | 0.910 | 1.000 |
| C:SC2 | CatBoost-native | 12 | +0.0033 [−0.0085, +0.0153] | +0.0027 | 75% | +0.38 | 0.266 | 1.000 |
| C:SC2 | GB-native | 12 | −0.0041 [−0.0111, +0.0013] | −0.0018 | 50% | −0.33 | 0.339 | 1.000 |
| C:SC2 | GB-presence | 12 | −0.0005 [−0.0087, +0.0064] | +0.0004 | 67% | +0.26 | 0.470 | 1.000 |
| C:SC2 | GB-impute | 12 | −0.0037 [−0.0125, +0.0027] | +0.0015 | 58% | −0.03 | 0.970 | 1.000 |
| C:SC2 | GB-MCAR | 12 | −0.0062 [−0.0131, −0.0011] | −0.0041 | 17% | −0.69 | 0.034 | 0.239 |
| C:SC2 | GB-IW | 12 | +0.0023 [−0.0015, +0.0059] | +0.0024 | 83% | +0.56 | 0.092 | 0.554 |
| C:SC3 | LR-imp | 12 | +0.1700 [+0.1268, +0.2112] | +0.1825 | 92% | +0.97 | <0.001 | 0.005 |
| C:SC3 | MLP-imp | 12 | +0.1406 [+0.1030, +0.1760] | +0.1306 | 92% | +0.97 | <0.001 | 0.005 |
| C:SC3 | XGB-native | 12 | +0.0531 [+0.0339, +0.0706] | +0.0492 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC3 | CatBoost-native | 12 | +0.0759 [+0.0455, +0.1091] | +0.0688 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC3 | GB-native | 12 | +0.0471 [+0.0321, +0.0624] | +0.0433 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC3 | GB-presence | 12 | +0.1745 [+0.1209, +0.2285] | +0.1710 | 92% | +0.97 | <0.001 | 0.005 |
| C:SC3 | GB-impute | 12 | +0.0148 [+0.0047, +0.0254] | +0.0125 | 83% | +0.79 | 0.012 | 0.024 |
| C:SC3 | GB-MCAR | 12 | −0.0031 [−0.0070, +0.0011] | −0.0040 | 33% | −0.46 | 0.176 | 0.176 |
| C:SC3 | GB-IW | 12 | +0.0331 [+0.0196, +0.0466] | +0.0331 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | LR-imp | 12 | +0.4018 [+0.2880, +0.5191] | +0.3283 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | MLP-imp | 12 | +0.3815 [+0.2719, +0.4848] | +0.3241 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | XGB-native | 12 | +0.2512 [+0.1755, +0.3339] | +0.2175 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | CatBoost-native | 12 | +0.2877 [+0.1814, +0.4023] | +0.2266 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | GB-native | 12 | +0.2460 [+0.1760, +0.3174] | +0.2203 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | GB-presence | 12 | +0.3882 [+0.2777, +0.5004] | +0.3307 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC4 | GB-impute | 12 | +0.0319 [−0.0224, +0.0832] | +0.0450 | 67% | +0.33 | 0.339 | 0.532 |
| C:SC4 | GB-MCAR | 12 | −0.0168 [−0.0403, +0.0076] | −0.0095 | 42% | −0.38 | 0.266 | 0.532 |
| C:SC4 | GB-IW | 12 | +0.2323 [+0.1576, +0.3108] | +0.2163 | 100% | +1.00 | <0.001 | 0.004 |
| C:SC5 | LR-imp | 12 | +0.0496 [+0.0241, +0.0810] | +0.0449 | 83% | +0.92 | 0.002 | 0.022 |
| C:SC5 | MLP-imp | 12 | +0.0352 [+0.0100, +0.0686] | +0.0233 | 83% | +0.77 | 0.016 | 0.113 |
| C:SC5 | XGB-native | 12 | +0.0050 [−0.0020, +0.0128] | +0.0023 | 58% | +0.36 | 0.301 | 1.000 |
| C:SC5 | CatBoost-native | 12 | +0.0023 [−0.0062, +0.0102] | +0.0006 | 50% | +0.18 | 0.622 | 1.000 |
| C:SC5 | GB-native | 12 | +0.0043 [−0.0037, +0.0131] | +0.0032 | 67% | +0.38 | 0.266 | 1.000 |
| C:SC5 | GB-presence | 12 | +0.0032 [−0.0027, +0.0085] | +0.0022 | 75% | +0.38 | 0.266 | 1.000 |
| C:SC5 | GB-impute | 12 | +0.0038 [−0.0024, +0.0114] | +0.0008 | 58% | +0.15 | 0.677 | 1.000 |
| C:SC5 | GB-MCAR | 12 | +0.0008 [−0.0047, +0.0060] | −0.0000 | 50% | +0.03 | 0.970 | 1.000 |
| C:SC5 | GB-IW | 12 | +0.0166 [+0.0062, +0.0288] | +0.0087 | 92% | +0.85 | 0.007 | 0.055 |

**Table S18** N1: paired stay-level cluster bootstrap of the cross-site AUROC difference GB-MRM − baseline (resampling the stays of the target hospital; mean over five seeds; 500 resamples per seed).

| Direction | Baseline | Δ AUROC [95% CI] | p (bootstrap) | n_seeds | B |
|---|---|---|---|---|---|
| A->B | LR-imp | +0.0682 [+0.0629, +0.0738] | <0.001 | 5 | 500 |
| A->B | MLP-imp | +0.1238 [+0.1168, +0.1305] | <0.001 | 5 | 500 |
| A->B | XGB-native | −0.0086 [−0.0109, −0.0062] | <0.001 | 5 | 500 |
| A->B | CatBoost-native | −0.0087 [−0.0119, −0.0055] | <0.001 | 5 | 500 |
| A->B | GB-native | −0.0070 [−0.0103, −0.0043] | <0.001 | 5 | 500 |
| A->B | GB-presence | −0.0132 [−0.0163, −0.0099] | <0.001 | 5 | 500 |
| A->B | GB-impute | −0.0008 [−0.0036, +0.0022] | 0.632 | 5 | 500 |
| A->B | GB-MCAR | −0.0017 [−0.0039, +0.0004] | 0.112 | 5 | 500 |
| A->B | GB-IW | +0.0123 [+0.0083, +0.0158] | <0.001 | 5 | 500 |
| B->A | LR-imp | +0.0391 [+0.0347, +0.0431] | <0.001 | 5 | 500 |
| B->A | MLP-imp | +0.0433 [+0.0384, +0.0482] | <0.001 | 5 | 500 |
| B->A | XGB-native | −0.0041 [−0.0059, −0.0022] | <0.001 | 5 | 500 |
| B->A | CatBoost-native | −0.0030 [−0.0054, −0.0008] | 0.012 | 5 | 500 |
| B->A | GB-native | −0.0041 [−0.0059, −0.0024] | <0.001 | 5 | 500 |
| B->A | GB-presence | −0.0068 [−0.0092, −0.0045] | <0.001 | 5 | 500 |
| B->A | GB-impute | +0.0038 [+0.0020, +0.0057] | <0.001 | 5 | 500 |
| B->A | GB-MCAR | −0.0031 [−0.0049, −0.0013] | 0.004 | 5 | 500 |
| B->A | GB-IW | −0.0035 [−0.0055, −0.0011] | 0.008 | 5 | 500 |

**Table S19** C series: mean cross-site AUROC per injected scenario (mean over the 12 datasets and seeds). SC0 = no shift; SC1a/SC1b = missing-rate increase (10% to 40% / 70%); SC2 = MCAR to MAR; SC3 = label-informative presence lost at deployment; SC4 = association between presence and label reversed; SC5 = block outage.

| Scenario | LR-imp | MLP-imp | XGB-native | CatBoost-native | GB-native | GB-presence | GB-impute | GB-MCAR | GB-IW | GB-MRM |
|---|---|---|---|---|---|---|---|---|---|---|
| SC0 | 0.7609 | 0.7680 | 0.8214 | 0.8211 | 0.8244 | 0.8252 | 0.8235 | 0.8257 | 0.8228 | 0.8266 |
| SC1a | 0.7121 | 0.7085 | 0.8016 | 0.8042 | 0.7999 | 0.7984 | 0.8094 | 0.8138 | 0.7907 | 0.8117 |
| SC1b | 0.6359 | 0.6240 | 0.7173 | 0.7263 | 0.7146 | 0.7131 | 0.7232 | 0.7474 | 0.7055 | 0.7463 |
| SC2 | 0.7696 | 0.7747 | 0.8243 | 0.8213 | 0.8287 | 0.8251 | 0.8283 | 0.8307 | 0.8223 | 0.8246 |
| SC3 | 0.6167 | 0.6461 | 0.7336 | 0.7108 | 0.7397 | 0.6122 | 0.7719 | 0.7898 | 0.7536 | 0.7867 |
| SC4 | 0.0478 | 0.0680 | 0.1984 | 0.1619 | 0.2036 | 0.0613 | 0.4177 | 0.4664 | 0.2172 | 0.4496 |
| SC5 | 0.7916 | 0.8061 | 0.8362 | 0.8390 | 0.8370 | 0.8380 | 0.8375 | 0.8405 | 0.8246 | 0.8413 |

![Fig. S10](../figures/fig04_degradation.png)

**Fig. S10** Realised AUROC loss (in-site minus cross-site; mean ± SD over units) per testbed and method.

![Fig. S11](../figures/fig05_n1_roc_pr.png)

**Fig. S11** ROC and precision–recall curves of the focal methods on N1 (first seed, 11, shown).

![Fig. S12](../figures/fig06_n1_calibration.png)

**Fig. S12** Calibration on N1 (reliability curves of the focal methods).

![Fig. S13](../figures/fig10_critical_difference.png)

**Fig. S13** Mean ranks of the ten methods over units with the Nemenyi critical difference (lower rank = better).

![Fig. S14](../figures/fig09_efficiency.png)

**Fig. S14** Training time and inference latency per method (N1, mean over runs; log scale).

**Table S20** Training time, inference latency and model size.

| Method | Training rows (mean) | Fit time (s) | Latency (ms / 1,000 rows) | Trees | Parameters |
|---|---|---|---|---|---|
| LR-imp | 193,798 | 3.3 | 2.17 |  | 181 |
| MLP-imp | 193,798 | 10.3 | 2.38 |  | 39,809 |
| XGB-native | 193,798 | 2.7 | 0.61 | 92 |  |
| CatBoost-native | 193,798 | 6.0 | 0.38 | 264 |  |
| GB-native | 193,798 | 1.5 | 1.82 | 68 |  |
| GB-presence | 193,798 | 2.7 | 3.16 | 99 |  |
| GB-impute | 193,798 | 2.1 | 3.22 | 119 |  |
| GB-MCAR | 775,002 | 10.8 | 3.20 | 124 |  |
| GB-IW | 193,798 | 4.5 | 3.55 | 123 |  |
| GB-MRM | 775,198 | 14.7 | 3.09 | 123 |  |

**Table S21** MTRS versus realised cross-site AUROC loss (Spearman correlation across units, percentile-bootstrap interval). C:SCx rows are the secondary per-scenario analyses; "pooled-without-SC3-SC4" is post hoc.

| Subset | Model | n | Spearman ρ | 95% CI | p |
|---|---|---|---|---|---|
| C | GB-native | 84 | −0.16 | [−0.37, 0.10] | 0.134 |
| C | GB-presence | 84 | −0.23 | [−0.46, 0.06] | 0.039 |
| C | GB-MRM | 84 | −0.13 | [−0.35, 0.12] | 0.245 |
| N2 | GB-native | 12 | 0.39 | [−0.17, 0.67] | 0.208 |
| N2 | GB-presence | 12 | 0.34 | [−0.33, 0.80] | 0.275 |
| N2 | GB-MRM | 12 | 0.59 | [−0.01, 0.89] | 0.045 |
| N3 | GB-native | 132 | −0.03 | [−0.22, 0.17] | 0.732 |
| N3 | GB-presence | 132 | −0.06 | [−0.25, 0.12] | 0.471 |
| N3 | GB-MRM | 132 | 0.01 | [−0.18, 0.19] | 0.878 |
| pooled(N2+N3+C) | GB-native | 228 | 0.05 | [−0.10, 0.21] | 0.456 |
| pooled(N2+N3+C) | GB-presence | 228 | 0.05 | [−0.11, 0.21] | 0.464 |
| pooled(N2+N3+C) | GB-MRM | 228 | 0.12 | [−0.03, 0.27] | 0.074 |
| pooled-without-SC3-SC4(N2+N3+C) | GB-native | 204 | 0.26 | [0.09, 0.41] | <0.001 |
| pooled-without-SC3-SC4(N2+N3+C) | GB-presence | 204 | 0.26 | [0.09, 0.41] | <0.001 |
| pooled-without-SC3-SC4(N2+N3+C) | GB-MRM | 204 | 0.25 | [0.09, 0.39] | <0.001 |
| C:SC0 | GB-native | 12 | −0.48 | [−0.91, 0.37] | 0.118 |
| C:SC1a | GB-native | 12 | 0.61 | [−0.05, 0.96] | 0.036 |
| C:SC1b | GB-native | 12 | 0.85 | [0.36, 1.00] | <0.001 |
| C:SC2 | GB-native | 12 | −0.24 | [−0.81, 0.40] | 0.443 |
| C:SC3 | GB-native | 12 | 0.38 | [−0.23, 0.81] | 0.226 |
| C:SC4 | GB-native | 12 | 0.23 | [−0.45, 0.75] | 0.464 |
| C:SC5 | GB-native | 12 | 0.56 | [−0.01, 0.94] | 0.059 |

**Table S22** N1 robustness: cross-site AUROC (mean over seeds and both directions) under additional deployment-time perturbation of the target hospital.

| Perturbation | Level | GB-MCAR | GB-MRM | GB-native | GB-presence |
|---|---|---|---|---|---|
| lab_outage | 0.5 | 0.7420 | 0.7392 | 0.7409 | 0.7440 |
| lab_outage | 1.0 | 0.7298 | 0.7285 | 0.7302 | 0.7300 |
| mcar | 0.0 | 0.7617 | 0.7593 | 0.7648 | 0.7693 |
| mcar | 0.1 | 0.7598 | 0.7564 | 0.7626 | 0.7649 |
| mcar | 0.3 | 0.7527 | 0.7503 | 0.7544 | 0.7523 |
| mcar | 0.5 | 0.7436 | 0.7401 | 0.7450 | 0.7368 |
| mcar | 0.7 | 0.7308 | 0.7278 | 0.7321 | 0.7177 |
| noise | 0.1 | 0.7576 | 0.7552 | 0.7618 | 0.7680 |
| noise | 0.3 | 0.7521 | 0.7494 | 0.7559 | 0.7644 |

**Table S23** N1: cross-site AUROC versus fraction of source training stays (mean over seeds and both directions).

| train_fraction | GB-MCAR | GB-MRM | GB-native | GB-presence |
|---|---|---|---|---|
| 0.05 | 0.7140 | 0.7112 | 0.7200 | 0.7173 |
| 0.1 | 0.7298 | 0.7256 | 0.7272 | 0.7341 |
| 0.25 | 0.7502 | 0.7500 | 0.7500 | 0.7565 |
| 0.5 | 0.7559 | 0.7471 | 0.7560 | 0.7614 |

**Table S24** Cluster-level sensitivity analysis (post hoc): resampling unit = source site (N2), source station (N3) or dataset (C). The Holm-adjusted p value is from a Wilcoxon test on the cluster means (not computed with fewer than eight clusters).

| Testbed (clusters) | Baseline | Mean Δ (GB-MRM − baseline) | 95% cluster-bootstrap CI | Clusters favouring GB-MRM | Holm p (Wilcoxon on cluster means) |
|---|---|---|---|---|---|
| N2 heart (4 source sites) | LR-imp | 0.0266 | [−0.0189, +0.0761] | 3/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | MLP-imp | 0.1375 | [+0.0328, +0.2422] | 4/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | XGB-native | 0.0215 | [−0.0451, +0.1143] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | CatBoost-native | −0.0264 | [−0.0438, −0.0052] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-native | 0.0180 | [−0.0283, +0.0822] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-presence | 0.0075 | [−0.0358, +0.0602] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-impute | −0.0172 | [−0.0631, +0.0372] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-MCAR | −0.0233 | [−0.0534, +0.0003] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-IW | 0.0032 | [−0.0304, +0.0564] | 1/4 | n/a (<8 clusters) |
| N3 air (12 source stations) | LR-imp | 0.0154 | [+0.0127, +0.0180] | 12/12 | 0.004 |
| N3 air (12 source stations) | MLP-imp | 0.0068 | [+0.0040, +0.0109] | 12/12 | 0.004 |
| N3 air (12 source stations) | XGB-native | −0.0005 | [−0.0010, −0.0000] | 5/12 | 0.518 |
| N3 air (12 source stations) | CatBoost-native | −0.0017 | [−0.0024, −0.0010] | 2/12 | 0.015 |
| N3 air (12 source stations) | GB-native | −0.0006 | [−0.0008, −0.0004] | 1/12 | 0.007 |
| N3 air (12 source stations) | GB-presence | −0.0005 | [−0.0007, −0.0002] | 3/12 | 0.105 |
| N3 air (12 source stations) | GB-impute | −0.0002 | [−0.0005, +0.0001] | 5/12 | 1.000 |
| N3 air (12 source stations) | GB-MCAR | 0.0002 | [−0.0004, +0.0007] | 8/12 | 1.000 |
| N3 air (12 source stations) | GB-IW | −0.0000 | [−0.0003, +0.0003] | 6/12 | 1.000 |
| C injected (12 datasets) | LR-imp | 0.1360 | [+0.1042, +0.1648] | 12/12 | 0.004 |
| C injected (12 datasets) | MLP-imp | 0.1273 | [+0.0940, +0.1600] | 12/12 | 0.004 |
| C injected (12 datasets) | XGB-native | 0.0505 | [+0.0364, +0.0655] | 12/12 | 0.004 |
| C injected (12 datasets) | CatBoost-native | 0.0574 | [+0.0366, +0.0778] | 11/12 | 0.004 |
| C injected (12 datasets) | GB-native | 0.0484 | [+0.0361, +0.0599] | 12/12 | 0.004 |
| C injected (12 datasets) | GB-presence | 0.0876 | [+0.0619, +0.1118] | 11/12 | 0.004 |
| C injected (12 datasets) | GB-impute | 0.0107 | [−0.0001, +0.0213] | 8/12 | 0.185 |
| C injected (12 datasets) | GB-MCAR | −0.0039 | [−0.0078, +0.0003] | 3/12 | 0.185 |
| C injected (12 datasets) | GB-IW | 0.0500 | [+0.0375, +0.0616] | 12/12 | 0.004 |

**Table S25** Post hoc (A10): early stopping on a masked validation set for the i.i.d. tabular testbeds. Δ is the paired difference to the same recipe with early stopping on the unmasked validation split (mean over units); p values are unadjusted Wilcoxon tests and exploratory.

| Testbed | Variant | Early stopping on | Mean cross AUROC | Mean in-site AUROC | Δ vs same recipe, unmasked validation | Wilcoxon p (unadjusted) |
|---|---|---|---|---|---|---|
| N2 heart (12 pairs) | GB-native | unmasked validation | 0.7014 | 0.7574 |  |  |
| N2 heart (12 pairs) | GB-MCAR | unmasked validation | 0.7427 | 0.7421 |  |  |
| N2 heart (12 pairs) | MCAR-mval | masked validation | 0.7441 | 0.7212 | +0.0014 | 0.677 |
| N2 heart (12 pairs) | GB-MRM | unmasked validation | 0.7194 | 0.7094 |  |  |
| N2 heart (12 pairs) | MRM-mval | masked validation | 0.7313 | 0.7402 | +0.0118 | 0.110 |
| C injected (84 units) | GB-native | unmasked validation | 0.7068 | 0.8782 |  |  |
| C injected (84 units) | GB-MCAR | unmasked validation | 0.7592 | 0.8752 |  |  |
| C injected (84 units) | MCAR-mval | masked validation | 0.7620 | 0.8766 | +0.0028 | <0.001 |
| C injected (84 units) | GB-MRM | unmasked validation | 0.7552 | 0.8756 |  |  |
| C injected (84 units) | MRM-mval | masked validation | 0.7585 | 0.8759 | +0.0032 | <0.001 |

**Table S26** Tuned-baseline check: 12-configuration random search per method, configuration chosen on source-validation AUROC only.

| Testbed | Units | GB-native (tuned) | GB-MCAR (tuned) | GB-MRM (tuned) | Δ MRM − native | Wilcoxon p |
|---|---|---|---|---|---|---|
| C | 28 | 0.7368 | 0.7891 | 0.7841 | +0.0473 | <0.001 |
| N2 | 12 | 0.7125 | 0.7315 | 0.7239 | +0.0114 | 0.339 |
| N3 | 12 | 0.8990 | 0.8984 | 0.8983 | −0.0007 | 0.016 |

**Table S27** Ablations of the MRM design (mean cross-site AUROC over units; Holm-adjusted Wilcoxon p versus full GB-MRM; N1 has two units so no test is reported).

| Testbed | Variant | Mean cross AUROC | Δ vs full GB-MRM | Holm p (paired) |
|---|---|---|---|---|
| N1 | GB-native | 0.7648 | +0.0056 |  |
| N1 | MRM-featlevel | 0.7635 | +0.0042 |  |
| N1 | MRM-presence | 0.7624 | +0.0031 |  |
| N1 | MRM-K1 | 0.7621 | +0.0029 |  |
| N1 | GB-MCAR | 0.7617 | +0.0024 |  |
| N1 | MRM-noMNAR | 0.7612 | +0.0020 |  |
| N1 | MRM-noMAR | 0.7610 | +0.0017 |  |
| N1 | MRM-noBlock | 0.7609 | +0.0017 |  |
| N1 | MRM-dup | 0.7607 | +0.0014 |  |
| N1 | MRM-rho75 | 0.7604 | +0.0011 |  |
| N1 | MRM-K6 | 0.7603 | +0.0010 |  |
| N1 | GB-MRM | 0.7593 | +0.0000 |  |
| N1 | MRM-wAug0.5 | 0.7575 | −0.0017 |  |
| N1 | MRM-rho25 | 0.7573 | −0.0019 |  |
| N1 | MRM-strat | 0.7566 | −0.0027 |  |
| N2 | GB-MCAR | 0.7427 | +0.0233 | 0.552 |
| N2 | MRM-rho25 | 0.7358 | +0.0163 | 0.627 |
| N2 | MRM-noMNAR | 0.7313 | +0.0119 | 1.000 |
| N2 | MRM-noBlock | 0.7276 | +0.0081 | 1.000 |
| N2 | MRM-K6 | 0.7274 | +0.0080 | 1.000 |
| N2 | MRM-dup | 0.7212 | +0.0018 | 1.000 |
| N2 | MRM-wAug0.5 | 0.7212 | +0.0017 | 1.000 |
| N2 | GB-MRM | 0.7194 | +0.0000 |  |
| N2 | MRM-K1 | 0.7188 | −0.0007 | 1.000 |
| N2 | MRM-featlevel | 0.7182 | −0.0013 | 1.000 |
| N2 | MRM-strat | 0.7162 | −0.0033 | 1.000 |
| N2 | MRM-noMAR | 0.7114 | −0.0080 | 1.000 |
| N2 | MRM-presence | 0.7078 | −0.0116 | 1.000 |
| N2 | GB-native | 0.7014 | −0.0180 | 1.000 |
| N2 | MRM-rho75 | 0.7007 | −0.0188 | 0.007 |
| C | MRM-K6 | 0.7665 | +0.0112 | <0.001 |
| C | MRM-rho75 | 0.7650 | +0.0098 | <0.001 |
| C | MRM-noBlock | 0.7603 | +0.0050 | 0.016 |
| C | GB-MCAR | 0.7592 | +0.0039 | 0.119 |
| C | GB-MRM | 0.7552 | +0.0000 |  |
| C | MRM-noMNAR | 0.7536 | −0.0016 | 1.000 |
| C | MRM-wAug0.5 | 0.7525 | −0.0027 | 0.665 |
| C | MRM-featlevel | 0.7517 | −0.0035 | 1.000 |
| C | MRM-noMAR | 0.7500 | −0.0053 | 0.065 |
| C | MRM-strat | 0.7488 | −0.0065 | 0.170 |
| C | MRM-rho25 | 0.7343 | −0.0209 | <0.001 |
| C | MRM-K1 | 0.7287 | −0.0266 | <0.001 |
| C | MRM-presence | 0.7124 | −0.0429 | <0.001 |
| C | MRM-dup | 0.7100 | −0.0453 | <0.001 |
| C | GB-native | 0.7068 | −0.0484 | <0.001 |

## S11. Statistical analysis and pre-registered criteria of stages 1 to 3 (H1–H10)

The analysis was specified before any result was seen (Supplementary, PREREGISTRATION.md); the dated amendments are listed there and summarised under Deviations, and those that post-date some results are flagged as such (A5, A8, A9, A10, A11, A12, A13, A14, A15, A16). The unit of inference for cross-method tests is a site pair (N2, N3) or a dataset × scenario (C), averaged over the 5 seeds (11, 23, 37, 41, 59). For each baseline we compute the paired difference in cross-site AUROC (GB-MRM minus baseline), a two-sided Wilcoxon signed-rank test [1], Holm correction over the nine baselines [2], the rank-biserial correlation, and a percentile-bootstrap CI of the mean difference (2,000 resamples of units). Friedman tests with Nemenyi critical differences summarise average ranks [3]. N1 has two units, so the comparison there is a paired stay-level cluster bootstrap of the AUROC difference on the target hospital (500 resamples, cluster = ICU stay, averaged over seeds), complemented by seed-level spread. RQ2 uses the Spearman correlation between MTRS and the realised AUROC loss with a percentile-bootstrap CI. Three post hoc sensitivity analyses, added after the main results were known (Supplementary, PREREGISTRATION.md A9–A10), are labelled as such wherever they appear: a cluster-level re-analysis in which the source site, source station or dataset replaces the pair or dataset × scenario unit as the resampling unit; a split of C by the fraction of test rows that have an exact duplicate in the training split; and early stopping on a masked validation set. The pre-registered success criteria were: **H1**, GB-MRM beats every baseline with Holm-adjusted p < 0.05 and a median in-site loss versus GB-native ≤ 0.005 AUROC; **H2**, the lower bound of the 95% CI of the Spearman correlation exceeds 0.2; **H3**, GB-MRM exceeds GB-MCAR on the label-informative scenarios SC3 and SC4. Stage 2 was specified after all stage-1 verdicts were known (A11). Its three criteria were: **H4**, the Spearman correlation between the combined exposure E = max(MTRS, ARS) and the realised AUROC loss of GB-native has a lower 95% CI bound above 0.2 on the pooled units *and* above 0 within the label-informative scenarios SC3 and SC4 (units from N2, N3 and C; percentile bootstrap, 2,000 resamples); **H5**, GB-ABM exceeds GB-MCAR on SC3 and on SC4 (paired Wilcoxon signed-rank test over the 12 datasets, Holm over the two scenarios); **H6**, GB-ABM is non-inferior to GB-native with margin 0.005 AUROC, in three families that must all hold: N1 (stay-level cluster bootstrap, each direction), N2 (resampling the source sites) and the five C scenarios without an informative-presence shift (resampling the datasets). The dose–response sweep (A12) and the shape scenarios with a negative control (A13) are descriptive and have no verdict; a cluster-level re-analysis of H4 (resampling N2 source sites, N3 source stations and C datasets) was added after the H4 result was known and is labelled post hoc. Stage 3 was specified after every stage-2 result was known and was evaluated on nine held-out tasks (117 seed-averaged dataset × scenario units, of which 63 carry an injected presence–label association: SC3, SC4, SW1, SW2, SW4, SP3, CV3, and 54 do not: SC0, SC1a, SC1b, SC2, SC5, NC3). The detection AUROC of a score is the AUROC with which it separates the two kinds of unit; intervals resample the nine datasets as clusters (2,000 resamples). **H7** replicates H5 on the held-out tasks (GB-ABM − GB-MCAR on SC3 and SC4, exact paired Wilcoxon test, Holm over two). **H8**: the detection AUROC of ARS excess has a lower 95% bound above 0.8, its paired improvement over MTRS has a lower bound above 0, *and* the share of association-free GB-native fits for which the permutation test rejects (p < 0.05) has an upper bound of at most 0.15. **H9**: GB-ABM is non-inferior to GB-native (margin 0.005 AUROC, lower bound of the mean over the six association-free scenarios, datasets as clusters). **H10** (written after the development results of A14 were known, before the held-out ARS^val^ values were computed): the detection AUROC of ARS^val^ has a lower bound above 0.8, its improvement over MTRS a lower bound above 0, and the fixed rule ARS^val^ > 0.02 flags at most 15% of the association-free units (upper bound). The follow-up methods were re-fitted rather than reused, and the stage-1 numbers of the shared methods were reproduced exactly (maximum absolute deviation 0 for cross-site AUROC, in-site AUROC, MTRS and degradation on all four testbeds), which is the determinism check of A11.

## S12. How many rows does the habit screen need? (post hoc, review round 18)

The held-out sensitivity of the screen (1.000) comes from large injected gaps (0.3; 0.15 in the weak scenario) and tables of thousands of rows. To show what the screen needs, we simulated the screen alone, without any model (`code/experiments/screen_power.py`): three source sites, 20 variables, half with a stable gap of 0.3 at every site and half habits with the stated gap and both signs among the sites, 100 replications per cell (Table S28). With a positive share of 30% the screen finds habits of gap 0.15 from about 400 rows per site and of gap 0.10 from about 1,000; with a positive share of 5% the same detection needs about 1,000 and 3,000 rows per site. Habits of gap 0.05 are found reliably only with 3,000 rows per site and a positive share of 30%. When there is no habit, 0.2–0.5% of the variables are flagged. Among the stable variables the false-flag share is about 1–3% in cells where habits are detectable. A screen that flags nothing is therefore not evidence of absence in small or rare-outcome source data; this matters for N2, whose source sites have 123–303 patients and few positives per class, and it is one reason why the natural N2 result is inconclusive.

**Table S28** Power of the habit screen by simulation (sensitivity: share of habit variables flagged; no model is fitted). Three source sites, 20 variables, half stable at gap 0.3 and half habits with the stated gap; 100 replications per cell; the last column is the share of variables flagged when no habit exists.

| positive share | rows per site | habit gap 0.05 | habit gap 0.10 | habit gap 0.15 | habit gap 0.20 | habit gap 0.30 | share flagged, no habit |
|---|---|---|---|---|---|---|---|
| 0.05 | 150 | 0.0 | 0.0 | 0.02 | 0.06 | 0.09 | 0.0 |
| 0.05 | 400 | 0.02 | 0.13 | 0.41 | 0.76 | 0.99 | 0.004 |
| 0.05 | 1000 | 0.05 | 0.47 | 0.92 | 1.0 | 1.0 | 0.005 |
| 0.05 | 3000 | 0.28 | 0.97 | 1.0 | 1.0 | 1.0 | 0.002 |
| 0.3 | 150 | 0.02 | 0.24 | 0.72 | 0.96 | 1.0 | 0.002 |
| 0.3 | 400 | 0.11 | 0.81 | 0.99 | 1.0 | 1.0 | 0.002 |
| 0.3 | 1000 | 0.5 | 1.0 | 1.0 | 1.0 | 1.0 | 0.003 |
| 0.3 | 3000 | 0.98 | 1.0 | 1.0 | 1.0 | 1.0 | 0.002 |

## S13. Testbeds and deviations from the pre-registered protocol in full

### The N1 measurement shift

![Fig. S15](../figures/fig02_n1_measurement_shift.png)

**Fig. S15** Measurement shift between the two hospital systems of the N1 testbed. **a** Fraction of ICU-hours in which each variable is measured, hospital A versus hospital B (variables sorted by the difference). **b** Positive-hour rate and number of stays.

### Controlled injection (C) in full

**C, controlled injection.** 12 binary classification tasks from OpenML [4, 5] (selected by a fixed metadata rule; Supplementary) are fully observed, so missingness can be injected under our control after splitting 60/20/20 (rows are capped at 20,000 (seeded stratified sub-sample)). Seven scenarios change the mechanism between training and deployment: SC0 no shift (MCAR 25% → 25%); SC1a/SC1b rate shift (MCAR 10% → 40% / 70%); SC2 mechanism shift (MCAR 25% → MAR 25%); SC3 label-informative presence in training (P(missing | y = 1) = 0.10, P(missing | y = 0) = 0.40) becoming uninformative (MCAR 25%); SC4 the informative pattern reversed at deployment; SC5 block outage (MCAR 10% → 20% of the variables missing entirely). SC1, SC2 and SC5 lie inside the MRM mixture's family of mechanisms; SC3 and SC4 do not, because MRM never sees the label. The C-series is simulated and probes mechanisms, not real deployment. A dose–response sweep (stage 2, A12) adds three scenarios with the same informative-presence pattern as SC3 but a different strength: P(missing | y = 1) = 0.25 − g/2 and P(missing | y = 0) = 0.25 + g/2 for the gap g = 0.1, 0.2 and 0.4 (SW1, SW2, SW4), tested under MCAR 25%; SC0 is g = 0 and SC3 is g = 0.3. Three further scenarios (A13) test whether the benefit survives less convenient patterns, each trained under the pattern and tested under MCAR 25%: SP3 puts the SC3 gap on a fixed random quarter of the variables; CV3 makes presence depend on a covariate score (the standardised variables weighted by the sign of their correlation with the label, rank-transformed) so that the class gap arises only through the covariates; NC3 is a negative control in which half of the rows are "sparse records" (drop probability 0.40) and half "dense records" (0.10), at random and independently of the label, so that presence is informative about nothing.

### Further protocol details

Each (source, seed) pair trains every method once on identical training rows (the same row sub-sample and sampling weights), early-stops on the source validation split, and is evaluated on the in-site test set and on every target. Five seeds (11, 23, 37, 41, 59) control splits, injected masks, augmentation draws and model initialisation. Metrics are AUROC (primary), AUPRC, Brier score and the equal-mass expected calibration error [6]. Training time, inference latency and model size are recorded. A tuned-baseline check selects one of 12 LightGBM configurations (the default plus 11 random) by *source validation* AUROC only, for GB-native, GB-MCAR and GB-MRM, on N2, four N3 stations and four C tasks. Robustness experiments on N1 apply additional random missingness, laboratory-feed outages and measurement noise to the target hospital, and vary the training-set size. Everything ran on four CPU cores without a GPU, with scikit-learn [7] (logistic regression, utilities), PyTorch [8] (MLP) and SciPy [9] (statistics); exact versions are pinned in the code package.

### Deviations from the pre-registered protocol in full

All deviations and additions are listed with reasons in PREREGISTRATION.md (A1–A19): the sub-sampling rate of negative ICU-hours was relaxed after a timing-only run (A1); cleaning rules were fixed for N2 and N3 (A2); the OpenML eligibility rule was relaxed using metadata only because the original rule left five tasks (A3); N3 was reclassified as a low-shift control after its observation rates were found to be nearly identical (A4); a pre-processing defect that disadvantaged the LR and MLP baselines (division by the standard deviation of source-constant features) was repaired after early log lines had shown near-chance cross-site AUROC for the MLP, and the affected rows were recomputed in full (A5; superseded rows are kept); a non-reproducible random seed in the scenario generator was replaced before the C-series ran (A6); percentile rather than BCa bootstrap intervals were used (A7); a data-volume control without masking (MRM-dup) was added before the ablation stage (A8); and, after the main results were known, one exploratory variant (MRM-strat, mechanisms drawn without replacement) was added to diagnose an instability of the pre-registered recipe, and is labelled post hoc wherever it appears (A9); and, in response to a reviewer objection, early stopping on a masked validation set was added for the two i.i.d. tabular testbeds (MRM-mval, MCAR-mval) and is labelled post hoc as well (A10). Stage 2 was designed after all stage-1 verdicts were known: its hypotheses H4–H6 and the ARS and ABM definitions were written down and committed before any stage-2 model was fitted (A11), but they are *motivated* by a stage-1 failure, so every stage-2 result is exploratory relative to stage 1. The dose–response sweep (A12) was specified while the main stage-2 run was executing and after its first N1 log lines had been seen (GB-ABM 0.778 against GB-native 0.780 for A→B, seeds 11 and 23); it was specified before its own results existed and before the C-series part of the main run had finished. A13 was written after all A11 and A12 results were known, in response to the objection that the stage-2 scenarios favour the proposal by construction, and before any A13 scenario was run; it also records expectations, one of which (the ARS of the negative control within 0.01 of zero) was missed (Results). A12 and a recorded prediction (H6(a) fails) are the places where the protocol shows what was known when. Stage 3 followed the same pattern. A14 (permutation-calibrated ARS) and A15 (held-out replication, H7–H9) were committed before any stage-3 quantity existed, with recorded expectations; the development re-fit of A14 showed that the permutation null does not remove the floor (expectation (i) missed, and H8(c) expected to fail). A16 (the floor diagnosis, ARS~rev~, ARS^val^ and H10) was therefore committed *after* those development results were seen and *before* the held-out rows of A15 were opened and before any A16 quantity was computed, so H10 is a held-out test of a statistic whose design used development data only, while every development-data comparison involving ARS^val^ is post hoc. Stage 4 (A17–A19) has the same structure and one more disclosure. A17 (CPM, the multi-site scenarios MH0–MH5, hypotheses H11–H14 and recorded expectations (i)–(v)) was committed before any stage-4 model was fitted, except for a one-task implementation check (spambase, seed 11, to confirm that the code runs and that the screen flags what it should); that check showed that native handling is hardly hurt in MH3 when half of the variables carry a strong stable signal, which led to A18 (the sparse scenario MH6, hypothesis H11b and expectations (vi)–(viii)), again written before the development series. A19 is post hoc with respect to the development results: it adds the pure variants and H15 after the development series had shown that the extra MCAR step costs AUROC where the gap is stable and the screen is accurate; its expectations (ix)–(xii) were recorded before the held-out rows were opened. Several of the recorded expectations did not hold in the development data, and all of them are checked and reported in the Results.

### Feature construction in full

For the longitudinal ICU data (N1) each ICU-hour is one row. The *value block* (56 features) holds the last observed value of each of the 34 variables (last observation carried forward within the stay; missing until the first measurement), the 6-hour rolling mean and standard deviation of the eight vital signs (missing when no measurement falls in the window), the static covariates and the hour of ICU stay. The *presence block* (68 features) holds, for every variable, the hours since the last measurement and the number of measurements so far in the stay. All features use only information up to the current hour (verified by a perturbation test, Supplementary). For the i.i.d. tabular testbeds the value block is the raw table (missing entries kept as missing) and the presence block is one missing flag per column plus the number of missing columns. Methods named "-native" use the value block only; "-presence" and the neural/linear baselines add the presence block.

## S14. Extended discussion of stages 2 and 3

The main text condenses the three paragraphs below.

**Why equalising observation rates helps, and where it stops.** A tree ensemble that handles missing values natively can split on "this value is missing". If a variable is missing more often in one outcome class, such a split carries label information in the source data, and the model learns it. When the class-conditional pattern is lost or reversed at deployment, the learned splits become wrong in a systematic direction, which is why GB-native falls far below chance in SC4. MCAR-only masking and MRM drop cells independently of the label, so they leave the class-wise gap intact (their copies show the original gap diluted, not removed). ABM drops, for each variable, observed cells of the more-often-observed class until the per-class observation rates agree, so that in the added copies presence carries no information about the label and the model has to use the observed values. Three observations from the data fit this reading: the gain over MCAR-only masking grows with the injected gap (+0.0060 at g = 0.1 to +0.0433 at g = 0.4); copies that contain only equalised rows (GB-ABM-pure) do better still under reversal (0.799 against 0.678), which says that the unequalised original rows are where the remaining association is learned; and the ARS of the ABM-trained models is lower than that of GB-native at every gap. A further three scenarios (A13) show the same direction with smaller sizes: a pattern on a quarter of the variables (+0.0205 [95% CI +0.0109, +0.0294]), a covariate-driven pattern whose realised class gap is 0.08 (+0.0061 [95% CI +0.0009, +0.0118]), and no gain in a label-free negative control (+0.0024 [95% CI −0.0003, +0.0054]). These are consistent with, and do not prove, the mechanism, and all of them come from injected data. The price shows up where the gap is not injected: keeping only equalised rows reduced the in-site AUROC by −0.040 in C, which is why we kept the original rows in the primary recipe.

**Why natural shift was not helped.** On N1 the presence variant of the same tree model had the highest cross-site AUROC in both directions, and the masked variants were below GB-native in A→B (GB-ABM by −0.0045 [95% CI −0.0073, −0.0019]) and within about 0.005 of it in B→A (GB-ABM +0.0010 [95% CI −0.0009, +0.0029]). The audit explains part of this. In N1 the class-wise observation gap is about 0.014 to 0.035 and its change between hospitals about 0.027, several times below the injected gaps and below the smallest value we swept; at that level the sweep predicts a gain of about +0.003 to +0.006, and GB-ABM is within a few thousandths of GB-MCAR on N1. In N1 the presence of a measurement seems to be informative in the same direction in both hospitals, so removing it only costs accuracy; Pike et al. report that the benefit of observation-pattern features depends on the transfer direction in other ICU data sets [10], and our two directions do not contradict that. The N2 sites are the one natural case in which the audit and the sweep overlap: the mean association shift is 0.098, about the g = 0.1 point of the sweep (whose test gap is zero), and the mean ARS of GB-native is 0.086, close to its value at g = 0.1 (0.091). There GB-ABM was ahead of GB-native by +0.0351 [95% CI −0.0197, +0.1065] but not ahead of MCAR-only masking (−0.0062 [95% CI −0.0268, +0.0099]), with four source sites and an in-site cost; the gain over native handling in N2 is therefore the one that plain masking also delivers, not evidence for association removal.

**What the diagnostics are and are not.** MTRS needs only the target observation rates and the frozen model; ARS needs only source data and labels. Where deployment differs from development in the *rate* at which variables are observed, MTRS is informative (mean MTRS equals mean realised loss in SC1b). It is blind by construction to a change of the presence–outcome association and to target sites that measure *more* often than the source. ARS covers the second of these, because it asks how much of the model's accuracy depends on presence–outcome association regardless of what the target does, and for GB-native in SC3 and SC4 its mean (0.278 and 0.278) approaches the realised loss (0.243 and 0.782). The raw ARS has a floor of about 0.012 on the development data (SC0 and the negative control NC3 give 0.012 and 0.013) and of 0.0019 on the larger held-out tasks. Stage 3 traced it to the model's reliance on a chance gap between the class-wise observation rates of its own training sample, which falls with the size of the training table, and a permutation null that does not refit the model could not remove it. Taking the rates from the validation table (ARS^val^) did, and a fixed flagging rule ARS^val^ > 0.02 flagged none of the association-free held-out units; the threshold, the floor diagnosis and the advantage over the raw ARS on small tasks all come from injected data, and the diagnosis is a reading of the evidence that we did not test by refitting models on permuted labels. It is not a predictor of loss in general: without SC3 and SC4 it adds nothing to MTRS, it overstates the exposure on N2 (mean ARS 0.086 against a realised loss of 0.056), and on N1 it is small (0.0048 and 0.0122) next to a loss that is mainly something else. A reasonable reading is ARS as a *source-side warning*: a value near zero says a model does not lean on presence–outcome associations; a value of the order of 0.1 says that it does, and that the deployment site's pattern should be checked before trusting the model. The threshold of 0.02 was fixed before the held-out tasks were fitted and tested only on injected shift; we did not validate it on natural shift, where N1 and N3 fall below it and N2 far above it. Both tests are lower bounds on exposure and neither is evidence of safety. A complementary check that needs no new method is to compare a model with and without presence features on the target data when labels become available; informative presence is well documented in routine health data [11, 12].

**Why equalising observation rates helps, and where it stops (full text).** A tree ensemble that handles missing values natively can split on "this value is missing". If a variable is missing more often in one outcome class, such a split carries label information in the source data, and it is wrong in a systematic direction when the pattern is lost or reversed (GB-native falls far below chance in SC4). MCAR-only masking and MRM drop cells independently of the label and leave the class-wise gap diluted but intact; ABM equalises the per-class observation rates in the added copies, so that there presence carries no information about the label. Three observations fit this reading: the gain over MCAR-only masking grows with the injected gap (+0.0060 at g = 0.1 to +0.0433 at g = 0.4); copies with only equalised rows do better still under reversal (0.799 against 0.678), so the unequalised original rows are where the remaining association is learned; and the ARS of the ABM-trained models is lower at every gap. These are consistent with, and do not prove, the mechanism, and all come from injected data. The price is in-site accuracy (−0.040 for the pure variant in C), which is why the primary recipe keeps the original rows (Supplementary Section S14).

**Why natural shift was not helped (full text).** On N1 the presence variant of the same model had the highest cross-site AUROC in both directions, and the masked variants were below GB-native in A→B (GB-ABM by −0.0045 [95% CI −0.0073, −0.0019]) and within about 0.005 of it in B→A (+0.0010 [95% CI −0.0009, +0.0029]). The audit explains part of this: the class-wise observation gap in N1 (about 0.014 to 0.035) and its change between hospitals (about 0.027) are several times below the injected gaps and below the smallest value we swept, where the sweep predicts a gain of about +0.003 to +0.006. In N1 the presence of a measurement seems to be informative in the same direction in both hospitals, so removing it only costs accuracy, which does not contradict the direction-dependence reported for other ICU data sets [10]. In N2, the one natural case in which the audit and the sweep overlap, GB-ABM was ahead of GB-native (+0.0351 [95% CI −0.0197, +0.1065]) but not of MCAR-only masking (−0.0062 [95% CI −0.0268, +0.0099]), so that gain is the one plain masking also delivers (Supplementary Section S14).

## S15. Limitations in full

The main text lists the limitations that matter most for the conclusions; the full list follows.

- **Few natural shifts.** The natural-shift evidence rests on two hospital systems (N1, two directions) four heart-disease sites (N2, 12 ordered pairs that share sites and are therefore not independent), twelve air-quality stations (N3, a low-shift control) and four ICU unit types (N4). The stay-level bootstrap in N1 quantifies sampling uncertainty of the target hospital, not the uncertainty from having only two hospitals. Conclusions about the population of hospitals are not supported.
- **Stage-4 scenarios are injected, and designed around the idea.** A habit is defined in MH2 to MH6 as a gap that differs between sites and a stable clue as a gap that is common to all sites, so the near-perfect sensitivity of the screen shows that it detects this contrast, not that real habits have it. The three source sites of the controlled series are random splits of one table: they differ in nothing but the injected gap, whereas real hospitals also differ in case mix, which adds heterogeneity that the screen cannot tell from a habit. We used three source sites throughout and did not vary their number; with two sites the test has little power, and with many it will flag small differences. The screen's settings (Cochran Q, Benjamini–Hochberg at q = 0.05, a conservative core from 95% limits, at least 10 rows per class and site) were fixed in advance and their sensitivity was not examined. A post hoc simulation of the screen alone (Section S12) shows that its power depends on the size of the habit and on the number of positive rows per site: gaps of 0.10 need about 400 to 1,000 rows per site at a 30% positive share and about 1,000 to 3,000 at 5%.
- **No rate shift in the multi-site scenarios.** The target mechanism changes the class-conditional gap of a variable but keeps its overall observation rate. A change of the rates alone, which stage 1 showed to matter for other methods, was not part of stage 4, and CPM-pure, which has no random drops, may be more exposed to it than CPM.
- **The natural multi-site evidence is negative or inconclusive.** N3 is a low-shift control on which every method is within 0.001; N2 has four target sites of 123 to 303 patients, and its interval for CPM against native handling spans −0.016 to +0.018. N4 (12,000 ICU stays) is the larger test, and CPM-pure was below native handling in all four targets. N4 has only four targets, so its intervals resample four numbers and its seed ranges are wide in the medical unit (Table S29); the four unit types are care units of one data collection, and we did not verify whether they belong to one hospital system, so N4 tests transfer between units, not between independent institutions; and each variable is summarised by its 48-hour mean. The variables the screen flags (NO2 and its lags, the ST-segment slope, lactate and blood gases) are candidates, not validated habits: we have no ground truth about which measurements are habits in these data, and our reading that the differing part of the clue was still useful at the target is untested.
- **A habit shared by every source site is invisible to CPM.** This is the declared identifiability limit (MH4). Adding a source site with different practices, or ABM, is the only protection, and ABM costs accuracy where clues are stable.
- **Stage 4 is partly post hoc and its held-out tasks are not new to the project.** The sparse scenario MH6 and H11b (A18) were added after a one-task implementation check; the pure variants and H15 (A19) were added after the development results had shown the cost of the random-drop step. The nine held-out tasks were fitted in stage 3 with other methods and scenarios, and no stage-4 method was designed or tuned on them, but they come from the same benchmark family as the development tasks. Two of five stage-4 hypotheses (H11, H12) failed as predicted, a third (H14) was inconclusive on one testbed, and two of the three stage-5 hypotheses (H16a, H16b) failed. Stage 5 (A21, N4) was designed after every stage-4 result was known, as a response to the thin natural evidence, with its criteria committed before the run.
- **Cohort definition.** The N1 cohort rule removes rows after clinical onset using the label, and the challenge label itself is shifted six hours before onset. Absolute AUROCs are therefore not estimates of performance in a live deployment stream; paired differences between methods are unaffected because every method sees the same rows. We did not evaluate the challenge's utility score, calibration-in-the-large against clinical decision thresholds, or any clinical outcome.
- **Controlled scenarios favour the proposals by design.** SC1, SC2 and SC5 lie inside the family of mechanisms that MRM samples. SC3 and SC4, and the dose–response sweep, are built around exactly the class-conditional presence pattern that ARS measures and ABM removes, with the same gap for every variable; the support for H5 is therefore a mechanism check that the equalisation step does what it is designed to do, not evidence that it generalises. Two further scenarios with a sparse and a covariate-driven pattern (A13) show smaller but positive gains, and a label-free negative control shows none, but real association shifts may be mixed with changes of the feature distribution itself, differ between variables in sign, and are not covered by any of our generators.
- **The mixture is hand-specified.** The mechanism mixture, rate range and number of copies were fixed before the study and varied only in the sensitivity analysis; no attempt was made to learn them. K masked copies multiply training cost.
- **The diagnostics are coarse.** MTRS matches per-variable observation rates with independent drops and never adds observations, so it cannot register a target that is observed more often, nor a change of the association between presence and outcome. ARS removes per-variable class-wise rate differences only; it does not see dependence between variables' missingness (which variables are measured together), time-dependence, or associations that run through values rather than presence. Neither is a predictor of the size of the change in AUROC of an arbitrary model, and ARS overstated the exposure on N2 (Discussion). No threshold on ARS was validated.
- **Stage 2 is exploratory relative to stage 1.** ARS, ABM and H4–H6 were written down (A11) before any stage-2 model was fitted, but after every stage-1 verdict was known and because of the stage-1 failure; the dose–response sweep (A12) was specified while the main stage-2 run was executing and after its first N1 log lines had been seen. Stage-2 verdicts therefore carry less weight than a blind replication would, and a recorded prediction (H6(a) fails) is the only place where the outcome was fixed in advance. H4 was pre-registered as a conjunction whose second part fails by a narrow margin (lower limit −0.002 with 24 units that come from 12 datasets, two per dataset); a post hoc analysis that resamples datasets instead of units has a lower limit of 0.21, so a different pre-registered resampling unit might have led to a supported verdict, and we report the verdict as written.
- **Stage 3 is partly post hoc, and its held-out tasks are not independent of the design.** The permutation-calibrated ARS (A14) failed its pre-registered false-positive criterion. The floor diagnosis, ARS~rev~ and ARS^val^ (A16) were defined after the development results of A14 had been seen; H10 is a held-out test of ARS^val^, but every development-data comparison of ARS^val^ with the raw ARS is post hoc, the explanation (a chance association in the training sample that the fitted model leans on) is a reading supported by two observations (the sign of ARS~rev~ and the dependence on training size) and was not tested by refitting models on permuted labels, and on the held-out tasks, whose training tables are large, ARS^val^ is not distinguishable from the raw ARS. The nine held-out tasks come from the same benchmark family and were evaluated with scenarios, a stress test and a recipe designed on the twelve development tasks; they test generalisation across datasets, not across scenario designs, and none of them has a natural presence–label association. The flagging threshold 0.02 is a fixed convention, was not tuned and was not validated on natural shift, and it missed the weak covariate-driven pattern CV3 in every held-out task. The row-level permutation null treats rows as independent, which they are not in N1 and N3, so its p values there are descriptive. ARS^val^ is noisy when the validation table is small (the N2 sites have about 12–30 validation rows), and the validation table is not strictly independent of the fitted model because early stopping selects the number of trees on it (a single scalar). The smallest injected gap examined is 0.1, so the detection power for weaker patterns is untested, and the held-out detection test is easy by design because the injected patterns are large compared with the floor.
- **ABM uses source labels.** ARS and ABM use the labels of the source training and validation data, never target data or target labels. This is unproblematic for a model trained on those labels, but it means that ABM is not applicable when the source labels are themselves recorded under the process that creates the presence pattern (for example, labels defined by a test that is only ordered in some cases), and that the equalisation rates are estimated from the source and can be noisy for rare classes or rare variables. The recipe keeps the original rows in each stacked training set; the pure variant, which does not, lost much in-site accuracy.
- **No invariance-learning or neural baselines for association shift.** We compared ABM with native handling, presence features, MCAR and MRM masking, importance weighting, imputation and two non-tree models. Methods that learn representations invariant to presence patterns, or that use target data to adapt to a changed mechanism [13, 14], were not run, so we cannot say how ABM compares with them. For CPM the closest works are a rule for adding missing-indicator features by in-sample informativeness [15], which has no counterpart in a tree model with native missing-value handling, and a neural method for unseen missingness shifts [16], which we did not run.
- **Natural association shifts are weak and few.** The natural class-wise observation gaps in our data are several times below the injected ones (mean source gap 0.003 to 0.052; the injected gaps are 0.1–0.4; Table S7), although the change of the gap between N2 sites (mean 0.098) is comparable to the smallest injected shift, the two hospital systems of N1 are the only hospital-scale test, and N2 has four sites. The audit uses target labels and is descriptive; it shows neither that larger natural shifts lower the benefit of presence features nor that they do not.
- **Model coverage.** We compare gradient-boosted trees, logistic regression and one MLP. Sequence models that model measurement times explicitly [17], generative missing-data models [18, 19], neural architectures designed for missingness shift [20], methods that use target data beyond importance weights [13, 14] and tabular foundation models [21] were not evaluated; TabPFN-type models are not feasible on four CPU cores at this data size.
- **Stacking and early stopping.** GB-MRM, GB-MCAR and the ablation variants train on the original rows plus masked copies and stop early on the *unmasked* source validation split. Stacking changes the effective sample size seen by the regularisation of the trees (the duplicate control MRM-dup shows this alone moves N1 AUROC), and early stopping on unmasked data may choose a model that is too reliant on the signals that masking tries to remove. A post hoc check with early stopping on masked validation data (amendment A10) improved both masked recipes slightly on the i.i.d. tabular testbeds without changing their ranking, but it could not be run on N1, where the natural-shift conclusion rests, because the features there are derived from event sequences.
- **Independent per-copy mechanism draws.** The pre-registered recipe draws the mechanism of each of the K = 3 copies independently, so a single model often sees one to three of the four families and the leave-one-mechanism-out ablations are partly confounded by which mechanisms were realised (Results). The exploratory variant that draws mechanisms without replacement (amendment A9) was added after the main results were known and is reported only as a diagnosis.
- **Duplicate rows in C.** Some of the twelve OpenML tables contain many exact duplicate rows across the train/test split (up to nearly half of the test rows for one dataset). This is identical for all methods, but it favours methods that fit the training rows closely, and it affects the margin between GB-MRM and GB-MCAR (Results, post hoc sensitivity analysis). We kept the datasets because the selection was fixed before the results were known.
- **Post-hoc and secondary analyses.** The post hoc recomputation of H4 with ARS^val^, the diagnose-then-treat policy, the floor-versus-size correlation, the decomposition of the N1 loss, the per-scenario correlations of MTRS and ARS, the pooled correlation without the label-informative scenarios, the mechanism-coverage analysis, the duplicate-row sensitivity analysis, the cluster-level analyses and the association-shift audit were not part of the pre-registered hypothesis families, were not adjusted for multiplicity and are descriptive.
- **Literature coverage.** The novelty assessment is based on keyword searches of one bibliographic database and web search and on reading of the closest papers (title and abstract level for the stage-4 additions); no patent database or full systematic review was used. Relevant work, in particular on invariance learning across sites, may have been missed.
- **Tuning.** Baselines use fixed, sensible defaults; the tuned-baseline check covers a pre-specified subset and a small random search. A larger search could change absolute numbers.
- **Process.** The pre-registration is time-stamped only by the files in the code package; it was not deposited with an independent registry. One baseline defect (amendment A5) was found and repaired during the run, after a few early log lines had been seen; the repair strengthens the baselines and all affected rows were recomputed. Stage-2 code was committed before the stage-2 run, and the stage-2 re-fit reproduced the stage-1 rows of the shared methods exactly (determinism check), which bounds the possibility of unnoticed drift between the two stages but does not make stage 2 blind.

## S16. Stage 5: the ICU unit-type testbed (N4) in detail

**Data and features.** The PhysioNet/Computing in Cardiology Challenge 2012 files (sets A, B and C; 12,000 adult ICU stays; the outcomes of all three sets are published) are pooled, and the challenge's own splits are not used [22, 23]. Each stay is a list of time-stamped measurements of up to 37 variables in the first 48 hours. For every stay and variable the table holds the mean of all measurements of that variable (missing if it was never measured); a value of exactly −1, the challenge's marker for a missing value, is treated as not measured; the height descriptor is added (missing when not recorded), and age and sex enter as always-known covariates. The unit type (coronary care, cardiac-surgery recovery, medical, surgical) defines the site and is not a feature. The 38 table variables therefore include quantities that are measured in nearly every stay (heart rate, blood pressures) and quantities that are measured in few (cholesterol, troponins, albumin; observation rates from 1% to 99%); the ventilation indicator exists only for ventilated patients, so its presence is itself a clinical event. Each source unit is split 0.7/0.1/0.2 stratified by outcome with the seed, and the target is the whole target unit. LightGBM uses the default setting of the study (minimum child samples 50). The stay counts and deaths per unit are: CCU 1,769 stays with 224 deaths; CSRU 2,530 stays with 123 deaths; MICU 4,293 stays with 852 deaths; SICU 3,408 stays with 508 deaths.

**Results per target unit.** Table S29 gives the AUROC at each target for every method. The seed ranges show that the medical unit, the largest target, is the least stable: the difference between CPM-pure and native handling ranges from −0.028 to +0.032 over the five seeds, although it is −0.006 on average; in coronary care and surgical units the difference is negative for every seed. The extra random drops of CPM are a small part of the loss here: CPM-pure minus CPM is −0.0016 (interval −0.0038 to +0.0010).

**Table S29** Stage 5 (A21): AUROC at the target ICU unit type for every method, mean over five seeds; the other three unit types are the source sites. The last columns give the difference between CPM-pure and native handling, its range over the five seeds, and the share of the 38 variables that the habit screen flagged in the source units.

| Target unit | native | MCAR | ABM | ABM-site | CPM | CPM-pure | ABM-site-pure | CPM-pure − native | Range over 5 seeds | Variables flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| CCU | 0.8345 | 0.8294 | 0.8299 | 0.8240 | 0.8244 | 0.8198 | 0.8163 | −0.0146 | [−0.0246, −0.0069] | 0.511 |
| CSRU | 0.8658 | 0.8603 | 0.8518 | 0.8565 | 0.8608 | 0.8632 | 0.8457 | −0.0027 | [−0.0077, +0.0067] | 0.089 |
| MICU | 0.7699 | 0.7834 | 0.7614 | 0.7619 | 0.7672 | 0.7642 | 0.7610 | −0.0058 | [−0.0284, +0.0316] | 0.542 |
| SICU | 0.8329 | 0.8307 | 0.8218 | 0.8228 | 0.8220 | 0.8210 | 0.8090 | −0.0119 | [−0.0154, −0.0091] | 0.542 |
| Mean over the four units | 0.8258 | 0.8259 | 0.8162 | 0.8163 | 0.8186 | 0.8170 | 0.8080 | −0.0087 |  | 0.421 |

**What differs between the unit types.** Table S30 lists the twelve variables with the strongest heterogeneity of the class-wise observation gap across the four unit types, computed on all rows with the same test as the habit screen (Cochran Q, Benjamini–Hochberg at q = 0.05); 22 of the 38 variables are flagged. This is a description of the data, not a fit of any method, and it uses all four units, whereas the screen inside the experiment sees only three. In the cardiac-surgery recovery unit the gaps of blood gases, blood pressures and ventilation are near zero, while in the other three units patients who died were measured more often (gaps +0.11 to +0.26); respiratory rate shows the opposite sign in three units. The complete table of 38 variables is in `supplementary/icu_presence_gaps.csv`.

**Table S30** Observation gap (share observed among deaths minus share observed among survivors) per unit type for the twelve variables with the most heterogeneous gaps (all rows; descriptive). CCU: coronary care; CSRU: cardiac-surgery recovery; MICU: medical; SICU: surgical.

| Variable | Observed overall | Gap CCU | Gap CSRU | Gap MICU | Gap SICU | Heterogeneity p |
|---|---|---|---|---|---|---|
| RespRate | 0.28 | −0.24 | +0.03 | −0.21 | −0.23 | < 0.0001 |
| pH | 0.76 | +0.25 | −0.01 | +0.21 | +0.15 | < 0.0001 |
| PaCO2 | 0.75 | +0.25 | −0.01 | +0.21 | +0.15 | < 0.0001 |
| PaO2 | 0.75 | +0.25 | −0.01 | +0.21 | +0.15 | < 0.0001 |
| MechVent | 0.63 | +0.26 | −0.06 | +0.19 | +0.21 | < 0.0001 |
| SysABP | 0.70 | +0.15 | −0.05 | +0.19 | +0.11 | < 0.0001 |
| DiasABP | 0.70 | +0.15 | −0.05 | +0.19 | +0.11 | < 0.0001 |
| MAP | 0.70 | +0.14 | −0.05 | +0.19 | +0.11 | < 0.0001 |
| FiO2 | 0.68 | +0.25 | −0.03 | +0.20 | +0.20 | < 0.0001 |
| SaO2 | 0.45 | +0.26 | +0.01 | +0.15 | +0.13 | < 0.0001 |
| Bilirubin | 0.43 | +0.14 | +0.36 | +0.12 | +0.11 | < 0.0001 |
| ALT | 0.43 | +0.14 | +0.36 | +0.11 | +0.11 | < 0.0001 |

**Sensitivity to the LightGBM setting (post hoc, A22).** Table S31 repeats the N4 comparison with two alternative settings that were fixed before the run (a smaller minimum child size and a shallower, faster model). The reference row reproduces the main result exactly. CPM-pure stays below native handling in all four targets under both settings, by a larger margin than in the main run, and above site-wise ABM without random drops in all four targets. The N4 conclusion therefore does not depend on the default hyper-parameters, within the two alternatives tried.

**Table S31** Post hoc sensitivity of the N4 result (A22): mean AUROC over the four target unit types and five seeds under three LightGBM settings; the last four columns count the targets in which CPM-pure is below native handling and above site-wise ABM without random drops.

| LightGBM setting | native | CPM-pure | ABM-site-pure | CPM-pure − native | Targets below native | CPM-pure − ABM-site-pure | Targets above ABM-site-pure |
|---|---|---|---|---|---|---|---|
| default (reference) | 0.8258 | 0.8170 | 0.8080 | −0.0087 | 4/4 | +0.0090 | 4/4 |
| minimum child samples 20 | 0.8310 | 0.8194 | 0.8114 | −0.0116 | 4/4 | +0.0079 | 4/4 |
| 15 leaves, learning rate 0.1, 300 trees | 0.8285 | 0.8144 | 0.8073 | −0.0141 | 4/4 | +0.0072 | 4/4 |

# References

1. Wilcoxon F (1945) Individual Comparisons by Ranking Methods. Biometrics Bulletin 1(6):80. https://doi.org/10.2307/3001968
2. Holm S (1979) A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics 6:65-70
3. Demšar J (2006) Statistical Comparisons of Classifiers over Multiple Data Sets. Journal of Machine Learning Research 7(1):1-30
4. Vanschoren J, van Rijn JN, Bischl B, Torgo L (2014) OpenML: networked science in machine learning. ACM SIGKDD Explorations Newsletter 15(2):49-60. https://doi.org/10.1145/2641190.2641198
5. Bischl B, Casalicchio G, Feurer M, et al. (2017) OpenML Benchmarking Suites. arXiv:1708.03731
6. Guo C, Pleiss G, Sun Y, Weinberger KQ (2017) On Calibration of Modern Neural Networks. arXiv:1706.04599
7. Pedregosa F, Varoquaux G, Gramfort A, et al. (2012) Scikit-learn: Machine Learning in Python. arXiv:1201.0490
8. Paszke A, Gross S, Massa F, et al. (2019) PyTorch: An Imperative Style, High-Performance Deep Learning Library. arXiv:1912.01703
9. Virtanen P, Gommers R, Oliphant TE, et al. (2020) SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17(3):261-272. https://doi.org/10.1038/s41592-019-0686-2
10. Pike BT (2026) Physiological Trajectories and Observation Patterns in ICU Mortality Prediction: Transportability Under Changing Measurement Conditions. arXiv:2610.42126
11. Sisk R, Lin L, Sperrin M, et al. (2020) Informative presence and observation in routine health data: A review of methodology for clinical risk prediction. Journal of the American Medical Informatics Association 28(1):155-166. https://doi.org/10.1093/jamia/ocaa242
12. Agniel D, Kohane IS, Weber GM (2018) Biases in electronic health record data due to processes within the healthcare system: retrospective observational study. BMJ:k1479. https://doi.org/10.1136/bmj.k1479
13. Zhou H, Balakrishnan S, Lipton ZC (2022) Domain Adaptation under Missingness Shift. arXiv:2211.02093
14. Stokes T, Do H, Blecker S, Chunara R (2025) Domain Adaptation Under MNAR Missingness. arXiv:2504.00322
15. Van Ness M, Bosschieter TM, Halpin-Gregorio R, Udell M (2023) The Missing Indicator Method: From Low to High Dimensions. arXiv:2211.09259
16. Lee J, Kang M, Kim D (2025) MIRRAMS: Learning Robust Tabular Models under Unseen Missingness Shifts. arXiv:2507.08280
17. Che Z, Purushotham S, Cho K, Sontag D, Liu Y (2018) Recurrent Neural Networks for Multivariate Time Series with Missing Values. Scientific Reports 8(1). https://doi.org/10.1038/s41598-018-24271-9
18. Ipsen NB, Mattei P, Frellsen J (2020) not-MIWAE: Deep Generative Modelling with Missing not at Random Data. arXiv:2006.12871
19. Mattei P, Frellsen J (2018) MIWAE: Deep Generative Modelling and Imputation of Incomplete Data. arXiv:1812.02633
20. Rockenschaub P, Xian Z, Zamanian A, et al. (2024) Robust prediction under missingness shifts. arXiv:2406.16484
21. Hollmann N, Müller S, Purucker L, et al. (2025) Accurate predictions on small data with a tabular foundation model. Nature 637(8045):319-326. https://doi.org/10.1038/s41586-024-08328-6
22. Silva I, Moody GB, Scott DJ, Celi LA, Mark RG (2012) Predicting In-Hospital Mortality of ICU Patients: The PhysioNet/Computing in Cardiology Challenge 2012. Computing in Cardiology 39:245-248
23. Goldberger AL, Amaral LAN, Glass L, et al. (2000) PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals. Circulation 101(23). https://doi.org/10.1161/01.cir.101.23.e215