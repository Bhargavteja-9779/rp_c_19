# Habit or medicine? Which test-ordering clues should a hospital risk model trust?

[Author names, affiliations and corresponding-author e-mail: to be completed by the submitting author]

**Abstract** A risk model that works at one hospital often fails at the next. One reason: tree models learn *which tests were ordered* as a clue. Some clues are medicine (ordered because the patient looks ill; true everywhere), others local habits (ordered by the order set; true only here). In a four-stage, pre-registered study (two hospital systems, four heart-disease sites, twelve air-quality stations, public tasks with injected shift) we asked three questions. **Will it break?** A source-only stress test (ARS), repaired after its first calibration failed, flagged none of 54 association-free held-out units and 0.86 of those with an injected association. **One hospital?** Association-breaking masking (ABM) raised held-out AUROC over random masking by +0.054 and +0.228 under injected shift, but gave no gain on natural shift and cost AUROC where clues are stable. **Several hospitals?** We propose consensus-presence masking (CPM), which tests each variable for site-to-site variation of the clue and masks only the excess. With three source sites it flagged every injected habit and under 1% of variables otherwise. CPM beat site-wise ABM by +0.032 with mixed clues and native handling by +0.023 when habits were sparse; it did not beat native handling with mixed clues (+0.010, interval includes zero) and scored −0.009 against it when all clues were stable, a cost its variant without random drops avoids. On real data CPM neither helped nor clearly harmed. A habit shared by all source hospitals is undetectable; two earlier proposals were not supported.

**Keywords:** missing data; informative presence; distribution shift; multi-site learning; gradient boosting; clinical prediction; stress testing; data augmentation

# Introduction

An early-warning score for sepsis is trained at one hospital, works well there, and is moved to another. Its accuracy drops, and nobody can say in advance by how much or why. Patient populations differ, but a quieter difference is *how the hospitals measure*. Which blood tests are ordered, how often, and for whom depends on local protocols, order sets, staffing and information systems [1, 2]. In the two hospital systems of the PhysioNet/Computing in Cardiology 2019 sepsis challenge, the fraction of ICU-hours with a diastolic blood-pressure measurement is 52% in one system and 86% in the other, and some variables are almost never recorded in one of them [3]. A gradient-boosted tree model with native missing-value handling treats "this test was not ordered" as a clue, because a missing value is simply another branch of the tree.

Some of those clues are **medicine**. A lactate level is ordered because the patient looks septic, in every hospital, so its presence predicts the outcome everywhere. Other clues are **habits**. A test is ordered for every admission because one hospital's order set says so, or is skipped on night shifts, so its presence predicts the outcome *here* and not at the next hospital. Only the habits break when the model is moved, and a model trained at one hospital cannot tell the two apart. Models that exploit the presence of a measurement are accurate where the measurement process is stable, but their advantage can be unreliable when it changes [4, 5].

This paper follows the three questions that a hospital's data team would ask, in order.

- **Q1. Will it break?** Before deployment, how much of the model's accuracy depends on presence–outcome clues, using only the source hospital's labelled data? We propose a stress test, ARS, that equalises each variable's observation rate in the two outcome classes on validation data and measures the AUROC the frozen model loses.
- **Q2. Can one hospital's data be made safer?** With a single source hospital, a habit cannot be told from medicine, so we ask how much it costs to remove *all* presence–outcome clues during training. This recipe, association-breaking masking (ABM), adds one rate-equalising step to masked augmentation.
- **Q3. What if several hospitals are available?** A clue that every hospital agrees on is probably medicine; a clue whose strength differs from hospital to hospital is a habit. Consensus-presence masking (CPM) tests this per variable, keeps the part that all source hospitals share and masks only the excess.

Three strands of work are close. Theory for supervised learning with missing values shows when imputation or native handling is consistent, mostly under a fixed mechanism shared by training and test data [6, 7]. The *missingness-shift* literature formalises a change of mechanism between source and target and proposes adaptation with unlabelled target data or missingness indicators [8, 9], or analyses which estimators remain robust [4]. Training with random feature deletion is a long-standing route to robustness against missing inputs [10, 11], and a recent audit of a neural mask-augmented recipe reports large robustness gains under copied MCAR, MAR and MNAR test-time overlays [12]. For the selective use of missingness signals, recent work keeps indicators by in-sample informativeness [13] or trains neural models to be robust to unseen missingness shifts [14]. In the literature we searched we did not find a pre-deployment diagnostic of reliance on the presence–outcome association, a training recipe aimed at that association without target data, or a method that uses the *stability of the association across source sites* to decide what to keep.

We studied these questions in a four-stage, pre-registered empirical project (the protocol and its nineteen dated amendments are part of the code package). Stage 1 tested two earlier proposals, mechanism-randomised masking and a rate-matched stress test; neither was supported, and the failure showed that masking at random does not remove the presence–outcome association and that a rate-matched stress test cannot see it (Appendix A7). Stage 2 built ARS and ABM in response (Q1, Q2) and tested them on natural shift (two hospital systems, four heart-disease sites, twelve air-quality stations) and on a controlled series of public tabular tasks with injected shift. Stage 3 replicated the findings on nine tasks that had never been fitted and repaired the stress test after its permutation-calibrated version failed. Stage 4 added CPM (Q3), with its own pre-registered held-out test, natural multi-site testbeds and a list of failure cases that we declared before running it. The Results report every pre-registered test, including those that fail.

The contributions are (1) a plain framing of presence–outcome clues as *habit or medicine*, with one tool for each of the three questions a data team asks; (2) CPM, a per-variable cross-site screen with a conservative consensus core and selective masking, with a pre-registered held-out test in which, in injected scenarios, it matched an oracle that knows the target mechanism where habits and stable clues were mixed, beat both single-site recipes there, and failed two of its own pre-registered criteria, as the amendments had predicted; (3) ARS^val^, a source-only stress test with a fixed flagging rule, whose first, permutation-calibrated version failed and was repaired with a diagnosis of the floor; (4) paired evidence, replicated on nine held-out tasks, that ABM repairs injected informative-presence shift (gains over MCAR-only masking up to +0.21 AUROC, growing with the strength of the pattern) while being neutral to slightly costly on natural shift, where the associations turn out to be much weaker than the injected ones; and (5) an explicit account of what changed during the study: a baseline defect that was repaired, post hoc analyses that are labelled as such, and the hypotheses that failed (H1 to H4, H6, H8, H11, H12, and H14 on one testbed). We do not claim state-of-the-art performance on any dataset, that training-time masking itself is new, that CPM improves accuracy on the natural data we could study, or that any of these tools protects against a habit that every source hospital shares.

# Related work

**Missing values in supervised learning.** Rubin's taxonomy of missingness mechanisms (MCAR, MAR, MNAR) is the vocabulary used throughout [15]. For prediction, constant imputation followed by a flexible learner is consistent when missingness is not informative [6], and impute-then-regress with a powerful learner is Bayes-optimal for almost all imputation functions and all mechanisms [7]. Benchmarks on health databases compare imputation and native strategies under a fixed mechanism [16]; Sperrin and colleagues argue that prediction and description or causal explanation call for different handling of missing data [17]. Tree ensembles handle missing values natively [18–21], following earlier decision-tree work on missing-value branching [22]. Deep generative and neural approaches model the missingness process explicitly [23–26]; imputation methods such as MissForest and HyperImpute target accuracy of the imputed values [27–29].

**Informative presence and observation.** In routine health data, whether and when a variable is measured depends on the clinical course. The presence of a laboratory test can predict survival better than its result [1]; methodology for informative presence and observation in clinical prediction models is reviewed by Sisk et al. [2]; structured missingness is discussed more generally by Mitra et al. [30]. Models that exploit these patterns gain accuracy where the measurement process is stable. Evidence that such patterns transport less reliably comes from external validation of deployed sepsis models [31], from general arguments about generalisability [32, 33], and from an analysis of observation-pattern features across ICU databases, whose benefit depended on the transfer direction [5]. What these works describe is a *presence–outcome association*: observed and unobserved cells differ in outcome rate. It is the part of the missingness mechanism that a model can learn from missingness indicators and that can change from site to site. We did not find a method that measures, from the source data alone, how much of a model's accuracy depends on this association, nor one that removes it at training time.

**Missingness shift.** Zhou et al. define domain adaptation under missingness shift (DAMS): labelled source and unlabelled target data are exchangeable except for the missingness mechanism; with indicators the problem reduces to covariate shift, and without them linear predictors can be arbitrarily worse than predicting the mean [8]. Stokes et al. extend adaptation to MNAR missingness by reducing it to an imputation problem [9]. Rockenschaub et al. show that the Bayes predictor is unchanged by ignorable shifts, that estimators nevertheless differ in practical robustness, and propose a neural architecture (NeuMISE) evaluated on simulated and semi-simulated regression [4]. Ouyang and Key minimise the maximum mean discrepancy between training and test sets in input or representation space to handle distribution and missingness shift, which needs the test set [34]. Compatibility between missing-data handling at development, validation and deployment is analysed for clinical prediction models by Tsvetanova et al. [35]. Delord describes how a selectively measured predictor makes a prediction model non-invariant between selected patients and the target population, and proposes diagnostic tests for selective measurement for nested models [36]; our stress test concerns instead how much of a *fitted tree ensemble's* accuracy depends on presence–outcome association, without nested models or a target sample. Missingness groups have also been used to calibrate the *uncertainty* of predictions across hospitals [37], a different aim from the robustness of the point prediction studied here. Covariate-shift weighting [38] and the broader taxonomy of dataset shift [39, 40] provide the background; our importance-weighting baseline is a practical analogue of the DAMS reduction.

**Robustness by training-time deletion.** Training with randomly removed inputs or units is a classical route to robustness: feature-deletion-robust classifiers [10] and dropout [11]. For tabular data, a leakage-controlled audit of mask-augmented imputation training in a neural model reports that train-time masking improves robustness to test-time MCAR, MAR and MNAR overlays on several OpenML tasks, while tree ensembles or TabPFN lead on absolute AUROC for three of the five datasets [12]. Missingness-avoiding training reduces reliance on features likely to be missing [41]. Injecting missingness into complete data to test robustness is standard in benchmarks [12, 16]; MTRS differs in that the injection is matched to the per-variable observation rates of a specific target site and is used as a pre-deployment diagnostic of a frozen model. We build on this lineage. Stage 1 of our design adds a mechanism-family randomisation at the measurement-event level for tree ensembles, a label-free exposure diagnostic and an evaluation on natural between-site shift. Stage 2 differs from random or mechanism-matched masking in one respect: its deletion is label-aware on the source side. It removes cells so that each variable is observed at the same rate in both outcome classes, which is what a missingness-avoiding or mask-augmentation recipe does not do by design [12, 41]. Our search found no work that combines this with a source-only stress test, but it is a title-level search, and we word the claim accordingly.

**Tabular learning and shift benchmarks.** Tree ensembles remain strong on tabular data [42–44], and tabular foundation models are emerging [45]. Shift benchmarks for tabular data exist [46, 47] but do not isolate the missingness mechanism. Sepsis models under distribution shift across ICU databases have been compared for several deployment strategies, including strategies that use target data [48].

**Selective use of missingness indicators, and learning across sites.** Four recent works are close to CPM. Van Ness et al. add a missing-indicator feature only for variables whose missingness is informative within the training data, selecting by in-sample informativeness and not in a shift setting [13]. MIRRAMS trains deep tabular models with extra masking and mutual-information conditions so that they are robust to unseen missingness shifts; its masking is not conditioned on site or on the label [14]. Lasko et al. discuss, in a perspective, why risk models fail to transport when site-specific clinical practices differ, and outline isolating the imprint of those practices [49]. Jeanselme et al. model the observation process jointly with a recurrent network under "clinical presence shift" [50]. In none of these did we find a per-variable test of whether the class-conditional presence gap is *stable across source sites*, a conservative estimate of its stable part, and training that removes only the unstable excess. This is a statement about a title- and abstract-level search of one bibliographic database and web search; we did not search patent databases, and we word the claim as "we did not find". Domain-generalisation methods that look for features or splits that are stable across environments exist; we did not find one applied to *measurement patterns* or to class-conditional observation rates. CPM is a data-preparation step for an ordinary tree ensemble and needs no neural network and no invariance penalty.

# Methods

## Problem setting

A hospital trains a risk model, for example an early-warning score for sepsis, on its own records. Another hospital then wants to use it, or the same hospital changes its order sets. Each case has raw measurements *x~j~* (j = 1…d) that are either recorded or missing, a label *y* and, for longitudinal data, a time index within a stay. Whether *x~j~* was recorded is itself data. A clinician orders a lactate test because the patient looks ill, or because the local order set says to order it for every admission. The first is a clinical signal, *medicine*: it will be true at the next hospital too. The second is a local *habit*: it will not. Both make the presence of a measurement predict the outcome, and a tree ensemble with native missing-value handling learns both, because a missing value is simply another branch. The quantity of interest is the *presence gap* of a variable, g~j~ = P(*x~j~* recorded | *y* = 1) − P(*x~j~* recorded | *y* = 0). A model that leans on g~j~ is exposed when the gap at the target differs from the gap at the source.

At a target site T the *measurement process* differs: the mechanism that decides which *x~j~* are recorded is not the one that generated the training data, while the relation between physiology and outcome is assumed comparable. The target provides features (and, at evaluation time, labels), but we assume no target labels and, for the methods proposed here, no target data at all. We evaluate discrimination (AUROC) on the whole target site and report the loss relative to the in-site test AUROC. The work is organised around three questions that a modeller would ask in this order. **Q1**: will the model break, that is, how much of its accuracy depends on presence gaps (a stress test on source data; ARS)? **Q2**: with one source site, can the dependence be removed in training (association-breaking masking; ABM)? **Q3**: with several source sites, can training keep the gaps that every site agrees on and remove only the local habits (consensus-presence masking; CPM)?

## Backbone and feature construction

All gradient-boosted tree (GBDT) variants use LightGBM [19] with identical hyper-parameters fixed before any result was seen: num_leaves 31, learning rate 0.05, at most 600 trees with early stopping after 30 rounds, feature fraction 0.8, bagging fraction 0.8, minimum child samples 50 (20 for N2 and C because of their size), L2 regularisation 1.0. Early stopping uses the source validation split only. LightGBM routes missing values natively [19].

For the longitudinal ICU data (N1) each ICU-hour is one row. The *value block* (56 features) holds the last observed value of each of the 34 variables (last observation carried forward within the stay; missing until the first measurement), the 6-hour rolling mean and standard deviation of the eight vital signs (missing when no measurement falls in the window), the static covariates and the hour of ICU stay. The *presence block* (68 features) holds, for every variable, the hours since the last measurement and the number of measurements so far in the stay. All features use only information up to the current hour (verified by a perturbation test, Supplementary). For the i.i.d. tabular testbeds the value block is the raw table (missing entries kept as missing) and the presence block is one missing flag per column plus the number of missing columns. Methods named "-native" use the value block only; "-presence" and the neural/linear baselines add the presence block.

The two stage-1 proposals, mechanism-randomised masking (MRM) and the mask-transplant stress test (MTRS), are described in Appendix A7 together with their results; both are compared against the later methods as baselines.

## Q1: association-removal stress test (ARS)

The stage-1 mask-transplant stress test (MTRS, Appendix A7) removes cells to match the target's *rates*, so it cannot see a shift in whether a variable's *presence* is tied to the outcome. ARS is built for exactly that blind spot, and it was added in a second stage after the first-stage results were known (Deviations). For each variable j let r~j,1~ and r~j,0~ be the fraction of observed cells among source training rows with label 1 and 0, let h be the class with the larger rate and l the other, and set q~j~ = 1 − r~j,l~ / r~j,h~ (zero when r~j,h~ = 0 or a class is absent). Each observed cell of a class-h validation row is dropped independently with probability q~j~. After the drop, both classes have the same observation rate for every variable, so *whether a variable was measured* carries no information about the label, while the observed values are untouched. ARS is the AUROC on the untouched validation data minus the AUROC on the equalised data (mean of 3 draws). Like MTRS it only adds missingness, so it can be computed on the raw event table (hour-level labels in N1); it needs source labels but no target data and no target labels. We combine the two stress tests as E = max(MTRS, ARS): the larger of the loss under a rate shift and the loss when the presence-outcome association is removed. ARS measures how much a model *leans on* the association; it does not say whether the association will persist at the target.

![Fig. 1](../figures/fig16_stage2_workflow.png)

**Fig. 1** Stage-2 additions. **a** ARS: source validation cells of the class that is observed more often are dropped so that both classes have the same observation rate per variable, and the frozen model is re-scored. **b** ABM: every training copy is first rate-equalised and then dropped completely at random; the copies are stacked below the original rows.

## Calibrating ARS: a permutation null and a validation-table variant (stage 3)

ARS is not zero when presence carries no information about the label, which makes small values hard to read. Stage 3 examined this floor. **ARS excess** (A14) recomputes the whole statistic under the hypothesis of no association between presence and label in the training table: the labels of the source training rows are permuted R = 20 times; in each replicate the class-wise rates and the drop probabilities are recomputed from the permuted labels, the validation table is equalised by its *true* class with these probabilities (the same three draws as ARS) and the AUROC drop of the frozen model is recorded. ARS excess is ARS minus the mean of these null drops, and the permutation p value is (1 + the number of null drops at least as large as ARS) / (R + 1), at best 1/21. The null does not refit the model. After this test failed its pre-registered criterion (Results), two source-only variants were defined post hoc (A16). **ARS~rev~** applies the training drop probabilities to the *other* class (the less-often-observed class of each variable). **ARS^val^** computes the class-wise observation rates and drop probabilities from the labelled source *validation* table itself and equalises that table with them. The rationale is that the validation table is independent of the fitted model: a chance gap in the training sample can be learned by the model but is unrelated to the validation sample's own chance gap, whereas a population-level gap appears in both tables (the injected scenarios apply the same mechanism to training and validation rows). All variants use source labels and the frozen model, no target data and no target labels. To make ARS^val^ usable as a decision aid we fixed one flagging rule before the held-out tasks were fitted: an association is flagged when ARS^val^ > 0.02; the threshold was not tuned. Finally, the exploratory *diagnose-then-treat* policy uses GB-ABM for a unit when its gate (max(MTRS, ARS excess) or max(MTRS, ARS^val^)) exceeds 0.02 and GB-native otherwise.

## Q2: association-breaking masking (ABM)

ABM is GB-MCAR with one change. Each of the K = 3 training copies is first rate-equalised exactly as in ARS, with the per-class rates estimated on the source training table and the labels of the source training rows, and is then dropped completely at random with an overall rate ρ drawn uniformly from [0, 0.5] (the same per-variable rate for both classes, so the equality of class rates is preserved). The copies are stacked below the original rows, features are rebuilt from the masked events, and the model is trained with early stopping on the unmasked source validation split. The contrast GB-ABM − GB-MCAR therefore isolates the equalisation step. GB-ABM-pure trains on the equalised copies only (no original rows) and is a secondary variant. ABM uses source labels (to equalise) but never target data or target labels, and its hyper-parameters (K, ρ~max~) are those of GB-MCAR and were not tuned.

## Q3: consensus-presence masking (CPM) when several source sites are available

ABM treats every association between a variable's presence and the outcome as a local habit and removes all of it. With one source site that is the safe choice, because a single site cannot tell a habit from a clinical signal. It is also wasteful when the signal is real: a lactate level is ordered because the patient looks septic in every hospital, and a model that has been taught to ignore whether it was ordered has been taught to ignore something true. With S ≥ 2 labelled source sites there is a handle on the difference. A habit varies between sites; a clinical signal is the same at all of them. CPM uses only this contrast and has three steps, all of which use source rows, labels and site identifiers, and nothing from the target.

**Habit screen.** For site s, variable j and class c, let r~sjc~ be the fraction of training rows of class c in which the variable is observed (smoothed as (k + 1)/(n + 2)), g~sj~ = r~sj1~ − r~sj0~ the class-conditional presence gap, and v~sj~ its sampling variance. A (site, variable) pair is used only if both classes have at least 10 rows. For every variable, Cochran's Q statistic (inverse-variance weights) tests whether the gaps differ between sites more than chance allows, against χ^2^ with S − 1 degrees of freedom, and the p values are adjusted over variables by the Benjamini–Hochberg procedure at q = 0.05 [51]. A flagged variable is a habit candidate; an unflagged one is left untouched.

**Consensus core.** For a flagged variable, what all sites agree on is kept. Let L~sj~ and U~sj~ be g~sj~ ∓ 1.96 standard errors. The core γ~j~ is the smallest lower limit over the sites when every lower limit is positive, the largest upper limit when every upper limit is negative, and zero otherwise. It is a deliberately conservative estimate of the gap that survives in every site.

**Selective masking.** Training uses the pooled source rows plus K = 3 masked copies. In each copy, every flagged variable is thinned *per site*, in one class only, with the probability that moves that site's gap g~sj~ to γ~j~; unflagged variables receive no class-dependent deletion. Each copy then receives the MCAR drop of ABM, with ρ drawn uniformly from [0, 0.5]. The original rows are kept, and early stopping uses the pooled unmasked validation rows. When all variables are flagged and γ~j~ = 0, CPM is ABM applied site by site (MS-ABM-site); when nothing is flagged it is MCAR-only masking (MS-MCAR). *CPM-pure*, a variant added in amendment A19 after the development results had been seen, omits the MCAR step.

**What CPM cannot do.** A habit that all source sites share has no between-site variation to detect, and CPM keeps it. This is a limit of identifiability, not of the implementation: from the source data alone, a habit common to every source site and a clinical signal are the same object. Scenario MH4 (below) is built to show this limit.

**What is and is not new.** Each ingredient is standard: Cochran's Q is the usual heterogeneity test of meta-analysis, the Benjamini–Hochberg procedure is a standard multiplicity control, and masked augmentation is established. We claim only their combination, applied to class-conditional *presence* gaps across source sites as a data-preparation step for tree ensembles, and we word even that as "we did not find" (Related work).

![Fig. 2](../figures/fig20_stage4_workflow.png)

**Fig. 2** Habit or medicine? Three hospitals (sites 1 to 3) record whether a test was ordered. **a** The test is ordered more often in patients who go on to have the outcome at all three sites by about the same amount: a stable gap, kept as "medicine". **b** The gap differs in size and sign between sites: a habit, which CPM thins only as far as needed to bring each site's gap down to what all sites share.

## Compared methods

We compare nine baselines with GB-MRM (Table 1): logistic regression and a two-hidden-layer MLP (128 units) on median-imputed inputs (after last-observation carry-forward in the longitudinal data) with the presence block (LR-imp, MLP-imp); XGBoost and CatBoost with native missing-value handling [18, 20]; LightGBM with native handling (GB-native), with the presence block (GB-presence), with median imputation (GB-impute), with MCAR-only masking (GB-MCAR); and LightGBM with importance weights on missingness patterns, estimated by a domain classifier on presence features of the source versus the *unlabelled target* (GB-IW), a practical analogue of the covariate-shift reduction of Zhou et al. [8] that uses target information. GB-IW and MTRS are the only components that touch the target site, and neither uses target labels. A tabular foundation model [45] is not included (see Limitations). In the multi-site experiments of stage 4 (Q3) the comparison is among LightGBM models only, all trained on the pooled source rows with native missing-value handling: MS-native; MS-MCAR (K = 3 copies, random drops only); MS-ABM (ABM with class rates pooled over the sites); MS-ABM-site (ABM applied site by site); MS-CPM; and MS-oracle, which equalises exactly the variables whose gap differs between the source sites and the target. MS-oracle needs the target mechanism and exists only in the injected scenarios, as a reference that shows how much of the gap a perfect screen could close. The exploratory MS-CPM-pure and MS-ABM-site-pure omit the extra MCAR drop.

**Table 1** Compared methods. All GBDT variants share the same hyper-parameters, training rows and early-stopping data.

| Method | Description | Uses target data? | Uses target labels? |
|---|---|---|---|
| LR-imp | Logistic regression, median-imputed values + presence block | no | no |
| MLP-imp | 2 x 128 ReLU MLP, same inputs, early stopping on source validation | no | no |
| XGB-native | XGBoost, native missing-value routing, value block only | no | no |
| CatBoost-native | CatBoost, missing values as minimum, value block only | no | no |
| GB-native | LightGBM, native missing-value routing, value block only (reference baseline) | no | no |
| GB-presence | GB-native + presence block (indicators / time-since / counts) | no | no |
| GB-impute | LightGBM on median-imputed values (no indicators) | no | no |
| GB-MCAR | GB-native trained on original + K = 3 MCAR-masked copies (rate ~ U(0, 0.5)) | no | no |
| GB-IW | GB-native with importance weights on missingness patterns from a source-vs-target domain classifier | yes: unlabelled target presence features | no |
| GB-MRM (proposed) | GB-native trained on original + K = 3 copies masked by a randomly drawn mechanism (MCAR / MAR / MNAR-self / block), events masked before feature rebuild | no | no |

## Statistical analysis

All analyses were specified in the pre-registration file of the code package (PREREGISTRATION.md) before the corresponding results existed, and nineteen dated amendments record when each stage was written, what had been seen by then, and what was expected (Deviations). The unit of inference is a site pair (N2, N3) or a task × scenario (C), averaged over the 5 seeds (11, 23, 37, 41, 59); in the multi-site testbeds it is the target site (N2, N3) or the task (C). Paired comparisons report the mean difference in cross-site AUROC with a 95% percentile-bootstrap interval (2,000 resamples of units; datasets, source sites or stations replace pairs as clusters where pairs share a source), an exact two-sided Wilcoxon signed-rank test [52] and Holm correction [53] where several comparisons share a hypothesis. The criteria of stages 1 to 3 (H1–H10) are in Appendix A8; the stage-1 criteria H1–H3 were not met, and the stage-2 and stage-3 criteria are summarised in Table 3 and Table 5. Stage 4 is confirmatory on the nine held-out tasks, with the following criteria, all written before the held-out rows were opened (A17–A19):

- **H11** (benefit, mixed gaps): in MH3, MS-CPM minus each of MS-native, MS-ABM and MS-ABM-site has a lower 95% bound above 0 and a Holm-adjusted p < 0.05. **H11b**: the same in the sparse scenario MH6.
- **H12** (cost): MS-CPM minus MS-native has a lower bound above −0.005 AUROC in MH0 and in MH1.
- **H13** (screen): in MH3 the share of true habit variables that are flagged has a lower bound above 0.8, and in MH0 and MH1 the share of variables flagged has an upper bound of at most 0.10.
- **H14** (natural data): on N2 and on N3, MS-CPM minus MS-native has a lower bound above −0.005 (target sites as clusters).
- **H15** (pure variants, A19): MS-CPM-pure minus MS-native has a lower bound above −0.005 in MH0 and MH1, and MS-CPM-pure exceeds MS-native in MH6 and MS-ABM-site-pure in MH3 and MH6 (lower bound above 0, Holm over three).

A recipe is called *supported* on a hypothesis only if every part holds. Recorded expectations (twelve statements, (i)–(xii), in A17–A19) are checked one by one in the Results, including those that fail.

# Experimental setup

## Testbeds

**N1, natural between-hospital shift (sepsis).** The PhysioNet/Computing in Cardiology Challenge 2019 training data contain hourly ICU records from two hospital systems, A (20,336 stays, 785,607 ICU-hours) and B (20,000 stays, 759,155 ICU-hours), with 34 time-varying measurements, five static covariates and a sepsis label [3, 54]. The challenge label is positive from six hours before clinical onset; rows after onset are removed (septic stays are kept through the first positive hour plus six hours), so that the task is early detection. Positive hours are 1.59% in A and 1.05% in B. Observation rates differ markedly between the systems (Fig. 3). Models are trained on one hospital with a stay-grouped 70/10/20 split into training, validation and in-site test sets, and evaluated on all stays of the other hospital (A→B, B→A). Training rows from non-septic hours are sub-sampled (keep probability 0.35, inverse-probability weights) for speed; evaluation sets are complete.

![Fig. 3](../figures/fig02_n1_measurement_shift.png)

**Fig. 3** Measurement shift between the two hospital systems of the N1 testbed. **a** Fraction of ICU-hours in which each variable is measured, hospital A versus hospital B (variables sorted by the difference). **b** Positive-hour rate and number of stays.

**N2, natural between-site shift (heart disease).** The UCI Heart Disease data from four sites (cleveland, n = 303, hungary, n = 294, switzerland, n = 123, va, n = 200) [55] give 12 ordered site pairs. Physiologically impossible zeros of cholesterol and resting blood pressure are treated as not recorded (rule fixed before training). Sites differ strongly in which tests were recorded. Splits are stratified 70/10/20 within the source site; the target is the whole other site.

**N3, low-shift control (air quality).** Hourly records of the twelve Beijing stations [56]; the task is PM2.5 > 75 µg m^−3^ six hours ahead from current and lagged (3 h, 6 h) readings. Training uses data through 2015-12-31, validation through 2016-02-29 and testing 2016-03-01 to 2017-02-28 (forward in time); all 132 ordered station pairs are used. Observation rates are similar across stations (mean observation rate 96.6–99.1%), so this testbed is a *control*: it asks whether a method harms performance when there is little measurement shift (amendment A4).

**C, controlled injection.** 12 binary classification tasks from OpenML [57, 58] (selected by a fixed metadata rule; Supplementary) are fully observed, so missingness can be injected under our control after splitting 60/20/20 (rows are capped at 20,000 (seeded stratified sub-sample)). Seven scenarios change the mechanism between training and deployment: SC0 no shift (MCAR 25% → 25%); SC1a/SC1b rate shift (MCAR 10% → 40% / 70%); SC2 mechanism shift (MCAR 25% → MAR 25%); SC3 label-informative presence in training (P(missing | y = 1) = 0.10, P(missing | y = 0) = 0.40) becoming uninformative (MCAR 25%); SC4 the informative pattern reversed at deployment; SC5 block outage (MCAR 10% → 20% of the variables missing entirely). SC1, SC2 and SC5 lie inside the MRM mixture's family of mechanisms; SC3 and SC4 do not, because MRM never sees the label. The C-series is simulated and probes mechanisms, not real deployment. A dose–response sweep (stage 2, A12) adds three scenarios with the same informative-presence pattern as SC3 but a different strength: P(missing | y = 1) = 0.25 − g/2 and P(missing | y = 0) = 0.25 + g/2 for the gap g = 0.1, 0.2 and 0.4 (SW1, SW2, SW4), tested under MCAR 25%; SC0 is g = 0 and SC3 is g = 0.3. Three further scenarios (A13) test whether the benefit survives less convenient patterns, each trained under the pattern and tested under MCAR 25%: SP3 puts the SC3 gap on a fixed random quarter of the variables; CV3 makes presence depend on a covariate score (the standardised variables weighted by the sign of their correlation with the label, rank-transformed) so that the class gap arises only through the covariates; NC3 is a negative control in which half of the rows are "sparse records" (drop probability 0.40) and half "dense records" (0.10), at random and independently of the label, so that presence is informative about nothing.

**Multi-site extensions (stage 4).** CPM needs several labelled source sites, so two testbeds change shape. In N2, each of the four heart-disease sites is the target in turn and the other three are the source sites (four fits per seed; pooled training rows, site identifiers kept). In N3, each of the twelve stations is the target and four stations drawn at random (seeded) are the source sites, with at most 8,000 training and 2,000 validation rows per station for speed. N1 has two hospitals and therefore a single source site, so it cannot test CPM. The controlled series is extended to the multi-site case with seven scenarios, MH0–MH6, each of which assigns every variable a *presence gap* g = P(observed | y = 1) − P(observed | y = 0) at each of three source sites and at the target. Cells are dropped with probability 0.25 − g/2 in the positive class and 0.25 + g/2 in the negative class (clipped to [0.02, 0.9]), so the realised gap equals g. Source sites are made by class-stratified round-robin assignment of the training rows, so that sites differ in nothing but the injected gap, and the target is the test split with the target's gaps. **MH0** has no gap anywhere. **MH1** has a stable gap of +0.3 for every variable at every source site and at the target: a clinical signal that transports. **MH2** has habits only: each variable has a gap of ±0.3 at each site, with both signs present among the source sites, and the target gap has the sign opposite to the source majority. **MH3** makes a random half of the variables stable (+0.3 everywhere, target included) and the other half habits as in MH2. **MH4** is a habit that *all* source sites share (+0.3 at each of them, −0.3 at the target): by design the case that CPM cannot identify. **MH5** is MH3 with weak habits (±0.15). **MH6** (added in A18, see Deviations) is sparse: one eighth of the variables are stable, one eighth are habits and the rest have no gap. These scenarios are built so that the proposed method is tested where it should help and where it must not; they are not a sample of real deployments, and we use them to answer *whether the mechanism works as designed*, and N2 and N3 to ask *whether it harms on real data*.

**Table 2** Testbeds. Rows are ICU-hours (N1), patients (N2), station-hours (N3) or table rows (C).

| Testbed | Site | Units | Rows | Positive rate | Variables | Mean observation rate |
|---|---|---|---|---|---|---|
| N1 sepsis (PhysioNet/CinC 2019) | Hospital A | 20,336 stays | 785,607 | 1.59% | 34 | 0.206 |
| N1 sepsis (PhysioNet/CinC 2019) | Hospital B | 20,000 stays | 759,155 | 1.05% | 34 | 0.191 |
| N2 heart disease (UCI) | cleveland | 303 patients | 303 | 45.9% | 13 | 0.998 |
| N2 heart disease (UCI) | hungary | 294 patients | 294 | 36.1% | 13 | 0.795 |
| N2 heart disease (UCI) | switzerland | 123 patients | 123 | 93.5% | 13 | 0.752 |
| N2 heart disease (UCI) | va | 200 patients | 200 | 74.5% | 13 | 0.712 |
| N3 air quality (low-shift control) | 12 stations (test window) | 102,681 hours | 8,375–8,643 per station | 30.1–41.7% | 25 | 0.966–0.991 |
| C series (OpenML task 37) | diabetes | 768 rows | 768 | 34.9% (minority) | 8 | 1.000 (before injection) |
| C series (OpenML task 44) | spambase | 4,601 rows | 4,601 | 39.4% (minority) | 57 | 1.000 (before injection) |
| C series (OpenML task 1049) | pc4 | 1,458 rows | 1,458 | 12.2% (minority) | 37 | 1.000 (before injection) |
| C series (OpenML task 1050) | pc3 | 1,563 rows | 1,563 | 10.2% (minority) | 37 | 1.000 (before injection) |
| C series (OpenML task 1067) | kc1 | 2,109 rows | 2,109 | 15.5% (minority) | 21 | 1.000 (before injection) |
| C series (OpenML task 1068) | pc1 | 1,109 rows | 1,109 | 6.9% (minority) | 21 | 1.000 (before injection) |
| C series (OpenML task 1487) | ozone-level-8hr | 2,534 rows | 2,534 | 6.3% (minority) | 72 | 1.000 (before injection) |
| C series (OpenML task 1494) | qsar-biodeg | 1,055 rows | 1,055 | 33.7% (minority) | 41 | 1.000 (before injection) |
| C series (OpenML task 23517) | numerai28.6 | 20,000 rows | 20,000 | 49.5% (minority) | 21 | 1.000 (before injection) |
| C series (OpenML task 44089) | credit | 16,714 rows | 16,714 | 50.0% (minority) | 10 | 1.000 (before injection) |
| C series (OpenML task 44121) | covertype | 20,000 rows | 20,000 | 50.0% (minority) | 10 | 1.000 (before injection) |
| C series (OpenML task 44122) | pol | 10,082 rows | 10,082 | 50.0% (minority) | 26 | 1.000 (before injection) |

## Protocol

Each (source, seed) pair trains every method once on identical training rows (the same row sub-sample and sampling weights), early-stops on the source validation split, and is evaluated on the in-site test set and on every target. Five seeds (11, 23, 37, 41, 59) control splits, injected masks, augmentation draws and model initialisation. Metrics are AUROC (primary), AUPRC, Brier score and the equal-mass expected calibration error [59]. Training time, inference latency and model size are recorded. A tuned-baseline check selects one of 12 LightGBM configurations (the default plus 11 random) by *source validation* AUROC only, for GB-native, GB-MCAR and GB-MRM, on N2, four N3 stations and four C tasks. Robustness experiments on N1 apply additional random missingness, laboratory-feed outages and measurement noise to the target hospital, and vary the training-set size. Everything ran on four CPU cores without a GPU, with scikit-learn [60] (logistic regression, utilities), PyTorch [61] (MLP) and SciPy [62] (statistics); exact versions are pinned in the code package.

Stage 2 (A11, A12, A13) uses the same testbeds, splits and seeds. Besides the stage-1 methods it fits GB-ABM and GB-ABM-pure and computes ARS (with E = max(MTRS, ARS)) for every GB-native model. Each stage-2 run is a fresh fit; the stage-1 rows of the shared methods (GB-native, GB-presence, GB-MCAR, GB-MRM) were refitted as a determinism check and agreed exactly. Nothing from the target site enters ARS or ABM except the unlabelled MTRS observation rates; the association-shift audit (Supplementary), which does use target labels, is descriptive and is not part of any method.

Stage 3 (A14–A16) re-fits GB-native with the permutation null (R = 20) on N1, N2, N3 and the C series with all thirteen scenarios, and fits the ARS variants in a further re-fit; the re-fitted AUROC, MTRS and ARS values reproduced the stored stage-2 rows exactly (maximum absolute deviation 0 on all four testbeds). The held-out replication uses the nine tasks of the pre-registered eligibility rule that stages 1 and 2 never fitted (OpenML data ids 44123 house_16H, 44125 MagicTelescope, 44128 MiniBooNE, 44129 Higgs, 44130 eye_movements, 45020 default-of-credit-card-clients, 45021 jannis, 45026 heloc, 45028 california; tasks above 20,000 rows are sub-sampled once), the thirteen scenarios of A11–A13 (SC0, SC1a, SC1b, SC2, SC3, SC4, SC5, the three sweep scenarios and the three shape scenarios), five seeds, and GB-native, GB-MCAR and GB-ABM. Before anything was fitted, only the shape and class balance of these nine tasks had been printed. The scenario definitions, ARS, ABM and the threshold of the flagging rule were designed on the development tasks, so the held-out tasks test generalisation across datasets of the same benchmark family and not the design of the scenarios.

Stage 4 (A17–A19) fits eight methods on the multi-site testbeds (Compared methods, Methods): MS-native, MS-MCAR, MS-ABM (class rates pooled over the sites), MS-ABM-site (equalisation site by site), MS-CPM, MS-oracle (injected scenarios only; it equalises exactly the variables whose gap differs between the source sites and the target, which needs the target mechanism, so it is a reference and not a method) and, from A19, the exploratory MS-CPM-pure and MS-ABM-site-pure without the extra MCAR drop. All use LightGBM with the same hyper-parameters, native missing-value handling and pooled source rows, five seeds, and early stopping on the pooled unmasked source validation rows. The method was developed and tuned on the twelve development tasks and the two natural testbeds (A17–A19); the confirmatory test then ran on the nine held-out tasks of stage 3, with the code frozen by a commit before it started. Of these nine tasks only the shape and class balance had been printed before stage 3, and they were fitted in stage 3, so they are not new to the project, but no stage-4 method had seen them.

## Deviations from the pre-registered protocol

All deviations and additions are listed with reasons in PREREGISTRATION.md (A1–A19): the sub-sampling rate of negative ICU-hours was relaxed after a timing-only run (A1); cleaning rules were fixed for N2 and N3 (A2); the OpenML eligibility rule was relaxed using metadata only because the original rule left five tasks (A3); N3 was reclassified as a low-shift control after its observation rates were found to be nearly identical (A4); a pre-processing defect that disadvantaged the LR and MLP baselines (division by the standard deviation of source-constant features) was repaired after early log lines had shown near-chance cross-site AUROC for the MLP, and the affected rows were recomputed in full (A5; superseded rows are kept); a non-reproducible random seed in the scenario generator was replaced before the C-series ran (A6); percentile rather than BCa bootstrap intervals were used (A7); a data-volume control without masking (MRM-dup) was added before the ablation stage (A8); and, after the main results were known, one exploratory variant (MRM-strat, mechanisms drawn without replacement) was added to diagnose an instability of the pre-registered recipe, and is labelled post hoc wherever it appears (A9); and, in response to a reviewer objection, early stopping on a masked validation set was added for the two i.i.d. tabular testbeds (MRM-mval, MCAR-mval) and is labelled post hoc as well (A10). Stage 2 was designed after all stage-1 verdicts were known: its hypotheses H4–H6 and the ARS and ABM definitions were written down and committed before any stage-2 model was fitted (A11), but they are *motivated* by a stage-1 failure, so every stage-2 result is exploratory relative to stage 1. The dose–response sweep (A12) was specified while the main stage-2 run was executing and after its first N1 log lines had been seen (GB-ABM 0.778 against GB-native 0.780 for A→B, seeds 11 and 23); it was specified before its own results existed and before the C-series part of the main run had finished. A13 was written after all A11 and A12 results were known, in response to the objection that the stage-2 scenarios favour the proposal by construction, and before any A13 scenario was run; it also records expectations, one of which (the ARS of the negative control within 0.01 of zero) was missed (Results). A12 and a recorded prediction (H6(a) fails) are the places where the protocol shows what was known when. Stage 3 followed the same pattern. A14 (permutation-calibrated ARS) and A15 (held-out replication, H7–H9) were committed before any stage-3 quantity existed, with recorded expectations; the development re-fit of A14 showed that the permutation null does not remove the floor (expectation (i) missed, and H8(c) expected to fail). A16 (the floor diagnosis, ARS~rev~, ARS^val^ and H10) was therefore committed *after* those development results were seen and *before* the held-out rows of A15 were opened and before any A16 quantity was computed, so H10 is a held-out test of a statistic whose design used development data only, while every development-data comparison involving ARS^val^ is post hoc. Stage 4 (A17–A19) has the same structure and one more disclosure. A17 (CPM, the multi-site scenarios MH0–MH5, hypotheses H11–H14 and recorded expectations (i)–(v)) was committed before any stage-4 model was fitted, except for a one-task implementation check (spambase, seed 11, to confirm that the code runs and that the screen flags what it should); that check showed that native handling is hardly hurt in MH3 when half of the variables carry a strong stable signal, which led to A18 (the sparse scenario MH6, hypothesis H11b and expectations (vi)–(viii)), again written before the development series. A19 is post hoc with respect to the development results: it adds the pure variants and H15 after the development series had shown that the extra MCAR step costs AUROC where the gap is stable and the screen is accurate; its expectations (ix)–(xii) were recorded before the held-out rows were opened. Several of the recorded expectations did not hold in the development data, and all of them are checked and reported in the Results.

# Results

All numbers in this section are generated from the result files of the full runs (5 seeds). The unit of every cross-unit test is the seed-averaged site pair (N2, N3) or dataset × scenario (C) in stages 2 and 3, and the target site or the task in stage 4. The study has four stages. Each was designed after the previous stage's results were known and pre-registered before its own models were fitted (Experimental setup), so every hypothesis of stages 2 to 4 is exploratory relative to the earlier stages; analyses added after the corresponding results were known are labelled *post hoc*. Of the ten hypotheses of stages 1 to 3, four were supported (H5, H7, H9, H10) and six were not (H1 to H4, H6, H8); stage 1 (H1 to H3: mechanism-randomised masking and the mask-transplant stress test) is reported in Appendix A7. The results follow the three questions of the Introduction: whether a model will break (Q1), what removing every presence–outcome clue costs and buys with one source site (Q2), and what a consensus between several source sites buys (Q3).

**Table 3** Stages 2 and 3: hypotheses H4–H6 (amendment A11) and their machine-evaluated verdicts. The stage-3 hypotheses H7–H10 are in Table 5.

| Hypothesis | Criterion | Result | Verdict |
|---|---|---|---|
| H4 diagnostic | ρ(E, degradation) lower 95% CI > 0.2 (pooled) and > 0 (SC3+SC4), GB-native | pooled ρ = +0.49 [+0.35, +0.61]; SC3+SC4 ρ = +0.42 [−0.00, +0.76] | not supported |
| H5 mechanism check | GB-ABM > GB-MCAR on SC3 and SC4, Holm p < 0.05 | SC3: Δ = +0.0299, Holm p <0.001; SC4: Δ = +0.2114, Holm p <0.001 | supported |
| H6a cost on N1 | GB-ABM − GB-native, lower 95% stay-level CI > −0.005 | A->B: −0.0045 [−0.0073, −0.0019]; B->A: +0.0010 [−0.0009, +0.0029] | not supported |
| H6b cost on N2 | same, resampling source sites | +0.0351 [−0.0197, +0.1065], 4 clusters | not supported |
| H6c cost on C without informative presence | same, resampling datasets | +0.0123 [+0.0081, +0.0167], 12 clusters | supported |
| H6 overall | a, b and c all hold |  | not supported |

## Question 1. Will the model break? A stress test that can see habits (H4, H8, H10)

### The rate-matched test is blind to association shift; ARS is not (H4)

Table 16 (Appendix) lists the two stress tests next to the realised loss. For GB-native the association-removal test is large exactly where the rate-matched transplant is zero: in SC3 and SC4 the mean ARS is 0.278 and 0.278 (MTRS 0.000 and 0.000) against realised losses of 0.243 and 0.782. Pooled over the 228 units of N2, N3 and C, the Spearman correlation between the combined exposure E = max(MTRS, ARS) and the realised loss is ρ = 0.49 (95% CI 0.35 to 0.61), compared with ρ = 0.05 (95% CI −0.10 to 0.21) for MTRS alone (Fig. 4; paired bootstrap difference +0.44, 95% CI +0.28 to +0.62). The pooled criterion of H4 (lower limit above 0.2) is met. The second criterion, ρ(E) within SC3 and SC4 only, has a point estimate of 0.42 (95% CI −0.00 to 0.76) but its lower limit is −0.002, narrowly below the required zero. Because H4 was pre-registered as the conjunction of the two criteria, **H4 is not supported**.

Three qualifications limit what this shows. First, the gain is confined to the scenarios in which the association shifts: without SC3 and SC4, ρ(E) = 0.29 (95% CI 0.14 to 0.43) and ρ(MTRS) = 0.26 (95% CI 0.09 to 0.41), i.e. ARS adds nothing where MTRS was already informative. Second, SC3 and SC4 are injected scenarios built around exactly the pattern that ARS removes, so the improvement is partly true by construction. Third, on the natural shifts the stress tests are small compared with the realised loss and the sample is too small to judge them: on the twelve N2 pairs ρ(E) = 0.15 (95% CI −0.61 to 0.82), and on N1 the mean ARS of GB-native is 0.0048 (A→B) and 0.0122 (B→A), against realised losses of 0.0340 and 0.0857. Most of the loss between the two hospital systems is neither a change of measurement rates (MTRS) nor a model's reliance on a presence–outcome association (ARS). *Post hoc*, resampling clusters (N2 source site, N3 source station, C dataset; 28 clusters) instead of units gives a pooled ρ(E) of 0.49 (95% CI 0.30 to 0.70) and, for SC3 and SC4 with the twelve datasets as clusters, 0.42 (0.21 to 0.55). The second interval excludes zero, unlike the pre-registered unit-level one. The difference arises because resampling datasets keeps each dataset's SC3 and SC4 units together, whereas resampling units can draw samples dominated by one scenario, in which the correlation is weak. We report it as a sensitivity analysis only: it was not the pre-registered one, and the verdict on H4 stands as stated.

![Fig. 4](../figures/fig13_stage2_exposure.png)

**Fig. 4** Rate-matched transplant (MTRS, **a**) and the combined exposure E = max(MTRS, ARS) (**b**) against the realised cross-site AUROC loss of GB-native, one point per unit (N2 site pairs, N3 station pairs, C dataset × scenario). The points at MTRS ≈ 0 with a large loss are SC3 and SC4, where the target is observed *more* often than the source and the presence–outcome association changes.

**Table 4** Stage 2 (H4): Spearman correlation between stress-test exposure and realised loss; 95% percentile-bootstrap intervals over units.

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

**The stress test has a floor, and the permutation null does not remove it (H8).** On the held-out tasks the detection AUROC of ARS excess is 0.997 (95% CI 0.989 to 1.000), against 0.273 (95% CI 0.230 to 0.317) for MTRS (which is *larger* in the rate-shift scenarios that carry no association), so criteria (a) and (b) of H8 are met (improvement over MTRS +0.72 (95% CI +0.68 to +0.77)). Criterion (c) is not: the permutation test rejects in 0.60 (95% CI 0.42 to 0.77) of the association-free fits, against a nominal 0.05, so H8 is not supported. The reason is in Table 6 and Fig. 5. In the six association-free scenarios the raw ARS of GB-native averages 0.0105 on the development tasks and 0.0019 on the held-out tasks, whereas the mean of the permutation null is 0.0016 and 0.0004. The pre-registered expectation that the excess would lie within ±0.005 of zero was met on the held-out tasks (+0.0016) but not on the development tasks (+0.0090), where the false-positive rate was 0.60 (95% CI 0.45 to 0.75) as well.

**Where the floor comes from (post hoc, A16).** The floor falls with the size of the training table: across the 21 tasks the Spearman correlation between the number of training rows and the raw ARS in the association-free scenarios is −0.72 (p = 0.0002), with a mean of 0.017 in the 7 tasks with fewer than 2,000 training rows and 0.0019 in the 13 with at least 4,000. The number of variables does not explain it (partial rank correlation of the floor with the number of rows given the number of variables −0.71, with the number of variables given the number of rows +0.08). The reversed-direction variant ARS~rev~ is negative where there is no association (−0.0059 on average on the development tasks, as recorded in advance), so equalising the other class *improves* the model. Both observations fit one reading: the fitted model leans on a chance gap between the class-wise observation rates of its own training sample; equalising the validation table with the training probabilities removes that gap in the wrong place and hurts exactly this model. A permutation null that does not refit the model cannot contain this reliance. Computing the class-wise rates from the validation table instead (ARS^val^) avoids it: the mean over the association-free scenarios is +0.0034 on the development and +0.0007 on the held-out tasks, with five of the six development scenario means within ±0.005 of zero (the negative control NC3 is at +0.0054, narrowly outside; a recorded expectation that was missed) and values of 0.269 in SC3 and 0.084 in SW1.

**ARS^val^ on the held-out tasks (H10).** ARS^val^ separated every unit with an injected association from every unit without one (detection AUROC 1.000, with every bootstrap resample separating them as well, so the interval has no width; improvement over MTRS +0.73 (95% CI +0.68 to +0.77)), and the fixed rule ARS^val^ > 0.02 flagged 0.00 (95% CI 0.00 to 0.00) of the association-free units, so H10 holds. The rule has limited power for weak patterns: it flagged all units in SC3, SC4, SW1, SW2, SW4 and SP3 but none in the covariate-driven pattern CV3 (power 0.86 over all present units), whose ARS^val^ is 0.010, below the threshold but above every association-free unit. The threshold is conservative: lowering it to 0.01 would have flagged 0.06 of the association-free development units and 0.00 of the held-out ones, at a power of 0.95 and 0.94, whereas 0.005 flags 0.26 of the development units (Appendix Table 19); the smallest injected gap we examined is 0.1, so sensitivity to weaker patterns is untested. The held-out tasks are large, so the floor is small there and the raw ARS does almost as well (detection AUROC 0.997 (95% CI 0.991 to 1.000); ARS^val^ minus ARS +0.003 (95% CI +0.000 to +0.009)). The advantage of ARS^val^ over the raw ARS therefore rests on the development tasks, which include the small ones, and is post hoc there: the fixed rule flags 0.19 (95% CI 0.04 to 0.38) of the association-free development units with the raw ARS and 0.01 (95% CI 0.00 to 0.04) with ARS^val^, at similar power (0.94 and 0.92), and its detection AUROC is 0.986 (95% CI 0.975 to 0.996) against 0.973 (95% CI 0.964 to 0.989) (difference +0.014 (95% CI +0.001 to +0.021)).

**Table 5** Stage 3: the pre-registered held-out hypotheses and their verdicts (A15, A16). Intervals resample the nine held-out datasets.

| Hypothesis | Estimate | Criterion | Result |
|---|---|---|---|
| H7 SC3: ABM − MCAR | +0.0543 (median +0.0511) | median > 0 and Holm p < 0.05 | 9/9 datasets; Holm p = 0.0078 |
| H7 SC4: ABM − MCAR | +0.2282 (median +0.2135) | median > 0 and Holm p < 0.05 | 9/9 datasets; Holm p = 0.0078 |
| H7 overall |  | both scenarios | supported |
| H8(a) ARS excess detection AUROC | 0.997 [0.989, 1.000] | lower bound > 0.8 | met |
| H8(b) minus MTRS | +0.724 [+0.680, +0.768] | lower bound > 0 | met |
| H8(c) false-positive rate of the permutation test | 0.604 [0.422, 0.770] | upper bound ≤ 0.15 | not met |
| H8 overall |  | (a), (b), (c) | not supported |
| H9 ABM − native, no-association scenarios | +0.0059 [+0.0052, +0.0067] | lower bound > −0.005 | supported |
| H10(a) ARS^val detection AUROC | 1.000 [1.000, 1.000] | lower bound > 0.8 | met |
| H10(b) minus MTRS | +0.727 [+0.681, +0.772] | lower bound > 0 | met |
| H10(c) absent units flagged (> 0.02) | 0.000 [0.000, 0.000] | upper bound ≤ 0.15 | met |
| H10 overall |  | (a), (b), (c) | supported |

**Table 6** Stage 3: stress-test values of GB-native by scenario on the development and held-out tasks. ARS^val^ is the variant that uses the class-wise rates of the validation table; ARS~rev~ equalises the other class.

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

![Fig. 5](../figures/fig18_stage3_floor.png)

**Fig. 5** The floor of the association-removal stress test. **a** Development tasks (twelve), mean over tasks: raw ARS, the mean of the permutation null of A14, the reversed-direction variant and ARS^val^ in each scenario (symmetric-log axis; the dotted line is the flagging threshold 0.02). **b** ARS^val^ of each held-out task (seed-averaged), grey for scenarios without a presence–label association and green for those with one.

**Natural shift, and two exploratory analyses.** On the natural testbeds ARS^val^ is 0.009 on average in N1 (0.007 for A→B and 0.011 for B→A), 0.0003 in N3 and 0.107 in N2 (Appendix Table 20), as predicted: N1 and N3 lie below the flagging threshold and N2 far above it. In N2 the two stress tests together (MTRS 0.066, ARS^val^ 0.107) exceed the realised loss of 0.056, and the validation tables of its sites hold about 12–30 rows, so that value is noisy. In N1 the realised loss is 0.060, of which the two stress tests together account for little (MTRS 0.007, ARS^val^ 0.009). Recomputing the H4 statistics on exactly the units of A11 with the combined exposure max(MTRS, ARS^val^) gives a pooled Spearman correlation of 0.61 (95% CI 0.49 to 0.71) (0.49 (95% CI 0.35 to 0.61) for max(MTRS, ARS)) and 0.42 (95% CI 0.02 to 0.74) within SC3 and SC4, whose lower limit is just above zero: the conjunction of H4 would hold with this score, but this is a post hoc recomputation after the verdict was known, the margin is slim, and the H4 verdict of stage 2 stands. Finally, a diagnose-then-treat policy that uses GB-ABM only when max(MTRS, ARS^val^) exceeds 0.02 reached a mean cross-site AUROC of 0.794 on the held-out units, against 0.794 for always using GB-ABM and 0.721 for GB-native; on the natural testbeds it chose GB-native for N1 and N3 and GB-ABM for all N2 pairs (Appendix Table 21). Because the injected scenarios reward masked training under rate shifts too, the policy cannot beat always-ABM there, and its only possible benefit is the small cost that ABM has on N1 and N3, which is exploratory.

## Question 2. One hospital: breaking the association (H5, H6, H7, H9)

With a single source site, a habit cannot be told from a clinical signal, so ABM removes the presence–outcome association from every variable. The question is what that buys where the association is the problem (injected shift) and what it costs where it is not (natural shift, no shift).

### Injected association shift: replication, dose–response and shape (H5)

Table 8 and Fig. 6 give the mean cross-site AUROC per scenario. In the five scenarios without an informative-presence pattern (SC0, SC1a, SC1b, SC2, SC5) the six methods are close, with GB-ABM never clearly behind (GB-ABM − GB-MCAR: +0.0016 [95% CI −0.0013, +0.0049] over datasets). In the two informative-presence scenarios the methods separate. When the pattern is lost at deployment (SC3), GB-ABM reaches 0.820, against 0.790 for MCAR-only masking, 0.787 for GB-MRM, 0.740 for GB-native and 0.612 for GB-presence. When the association is reversed (SC4), GB-native and GB-presence fall far below chance (0.204 and 0.061), MCAR-only masking and GB-MRM stay below chance (0.466 and 0.450), and GB-ABM reaches 0.678. The pre-registered contrast GB-ABM − GB-MCAR is +0.0299 [95% CI +0.0193, +0.0401] in SC3 (Holm p = 0.002) and +0.2114 [95% CI +0.1588, +0.2633] in SC4 (Holm p = 0.002), in all twelve datasets in both scenarios, so **H5 is supported**. Because the two scenarios are built around the pattern that ABM removes, this is a mechanism check that the equalisation step does what it is designed to do, not evidence that it generalises.

The training copies that contain *only* equalised rows (GB-ABM-pure) show where the remaining loss comes from: in SC4 they reach 0.799, +0.1209 [95% CI +0.0676, +0.1871] above GB-ABM, because GB-ABM still contains the original, unequalised rows and so still learns part of the reversed association. The price is in-site accuracy: the mean in-site AUROC of GB-ABM-pure is 0.838 in C and 0.709 in N2, compared with 0.878 and 0.757 for GB-native (GB-ABM: 0.866 and 0.740).

**Dose–response (A12).** To see how strong the pattern must be before any of this matters, the same series was repeated with the gap g between the class-wise missing probabilities set to 0, 0.1, 0.2, 0.3 (SC3) and 0.4 (Table 9, Fig. 7). The AUROC lost by GB-native grows from 0.001 to 0.072, 0.183, 0.243 and 0.284, and ARS follows it (0.012, 0.091, 0.208, 0.278, 0.312) while MTRS stays at zero. The gain of GB-ABM over MCAR-only masking is +0.0025, +0.0060, +0.0115, +0.0299 and +0.0433 (Spearman correlation of g with the gain over the 60 dataset × g units: 0.70), and over native handling +0.0038 to +0.1006. We had recorded the expectation that the gain at g ≤ 0.1 would be within ±0.005; it was +0.0060 at g = 0.1, just outside that band. ARS of the GB-ABM models is lower than that of GB-native at every g (0.126 against 0.278 at g = 0.3), as intended, but not zero, again because the original rows are kept.

**Non-uniform patterns and a negative control (A13).** The objection that H5 holds partly by construction was put to the data with three further scenarios, defined and committed before they were run (Table 7). When the same class-conditional pattern sits on only a quarter of the variables (SP3; realised mean gap 0.100, because most of the variables carry none), GB-native still loses 0.177 AUROC, its ARS is 0.196, and GB-ABM is ahead of MCAR-only masking by +0.0205 [95% CI +0.0109, +0.0294] (11 of 12 datasets). When presence depends on a covariate score and not directly on the label (CV3; realised mean gap 0.080), the loss of GB-native is small (0.007), its ARS is 0.028 and GB-ABM is ahead of MCAR-only masking by +0.0061 [95% CI +0.0009, +0.0118] (7 of 12 datasets): a real but small gain. In the label-free negative control (NC3), GB-ABM and MCAR-only masking are not distinguishable (+0.0024 [95% CI −0.0003, +0.0054]). The first recorded expectation, that the gain would be positive but smaller than in SC3 in SP3 and CV3 and smaller in CV3 than in SP3, held. The second held in part: the difference between GB-ABM and MCAR-only masking in NC3 is within ±0.005, but the ARS of GB-native in NC3 is 0.013, above the recorded bound of 0.010. It is close to the 0.012 of SC0, where no pattern exists, so ARS has a floor of about 0.012 on these data (it removes cells even when class-wise rates differ only by chance), and the 0.028 of CV3 is only about 0.016 above it. GB-ABM is also slightly ahead of native handling when no pattern exists (NC3 +0.0050 [95% CI +0.0013, +0.0088], SC0 +0.0038 [95% CI −0.0006, +0.0085]), in line with H6(c). The gain of ABM thus follows the size of the realised class gap and its concentration (SP3 has a smaller mean gap than SC3 but the same gap on the variables it affects) and is close to zero where the gap is at chance level.

**Table 7** Stage 2 (A13): non-uniform presence patterns and a label-free negative control; test mechanism MCAR 25%. Realised class gap: mean over variables of the absolute difference between the observation rates of the two classes in the injected training table (seed 11). The interval resamples the 12 datasets and refers to ABM − MCAR.

| Scenario | Class gap | GB-native | GB-MCAR | GB-ABM | ABM − MCAR | 95% CI | ABM − native | ARS (native) | Loss (native) | ARS (ABM) |
|---|---|---|---|---|---|---|---|---|---|---|
| SC0 none (g = 0) | 0.023 | 0.8244 | 0.8257 | 0.8282 | +0.0025 | [−0.0018, +0.0080] | +0.0038 | 0.012 | 0.001 | 0.003 |
| NC3 label-free control | 0.022 | 0.8250 | 0.8276 | 0.8300 | +0.0024 | [−0.0003, +0.0054] | +0.0050 | 0.013 | −0.004 | 0.004 |
| CV3 covariate-driven | 0.080 | 0.8264 | 0.8297 | 0.8358 | +0.0061 | [+0.0009, +0.0118] | +0.0093 | 0.028 | 0.007 | 0.000 |
| SP3 25% of variables | 0.100 | 0.7617 | 0.8057 | 0.8262 | +0.0205 | [+0.0109, +0.0294] | +0.0645 | 0.196 | 0.177 | 0.065 |
| SC3 uniform (g = 0.3) | 0.299 | 0.7397 | 0.7898 | 0.8197 | +0.0299 | [+0.0188, +0.0407] | +0.0801 | 0.278 | 0.243 | 0.126 |

![Fig. 6](../figures/fig14_stage2_scenarios.png)

**Fig. 6** Mean cross-site AUROC per scenario of the C series (12 datasets, five seeds). The shaded rows are the informative-presence scenarios SC3 and SC4. Open circles: GB-ABM-pure.

**Table 8** Stage 2: C series, mean cross-site AUROC per injected scenario for the six re-fitted methods.

| Scenario | GB-native | GB-presence | GB-MCAR | GB-MRM | GB-ABM | GB-ABM-pure |
|---|---|---|---|---|---|---|
| SC0 | 0.8244 | 0.8252 | 0.8257 | 0.8266 | 0.8282 | 0.8273 |
| SC1a | 0.7999 | 0.7984 | 0.8138 | 0.8117 | 0.8129 | 0.8126 |
| SC1b | 0.7146 | 0.7131 | 0.7474 | 0.7463 | 0.7503 | 0.7504 |
| SC2 | 0.8287 | 0.8251 | 0.8307 | 0.8246 | 0.8312 | 0.8259 |
| SC3 | 0.7397 | 0.6122 | 0.7898 | 0.7867 | 0.8197 | 0.8214 |
| SC4 | 0.2036 | 0.0613 | 0.4664 | 0.4496 | 0.6778 | 0.7986 |
| SC5 | 0.8370 | 0.8380 | 0.8405 | 0.8413 | 0.8433 | 0.8363 |

![Fig. 7](../figures/fig17_stage2_sweep.png)

**Fig. 7** Dose–response to the strength g of the class-conditional presence pattern (training: P(missing given y = 1) = 0.25 − g/2, P(missing given y = 0) = 0.25 + g/2; test: MCAR 25%). **a** Mean cross-site AUROC of four methods. **b** GB-native: realised AUROC loss, ARS and MTRS, and the ARS of GB-ABM.

**Table 9** Stage 2 (A12): dose–response table underlying Fig. 7.

| Gap g | GB-native | GB-presence | GB-MCAR | GB-ABM | ABM − MCAR | ABM − native | ARS (native) | MTRS (native) | Loss (native) | ARS (ABM) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.8244 | 0.8252 | 0.8257 | 0.8282 | +0.0025 | +0.0038 | 0.012 | 0.002 | 0.001 | 0.003 |
| 0.1 | 0.8120 | 0.7827 | 0.8248 | 0.8308 | +0.0060 | +0.0188 | 0.091 | 0.001 | 0.072 | 0.028 |
| 0.2 | 0.7690 | 0.6804 | 0.8121 | 0.8235 | +0.0115 | +0.0546 | 0.208 | 0.000 | 0.183 | 0.078 |
| 0.3 | 0.7397 | 0.6122 | 0.7898 | 0.8197 | +0.0299 | +0.0801 | 0.278 | 0.000 | 0.243 | 0.126 |
| 0.4 | 0.7112 | 0.5643 | 0.7685 | 0.8119 | +0.0433 | +0.1006 | 0.312 | 0.000 | 0.284 | 0.166 |

### What association-breaking masking costs when the shift is not an association shift (H6)

H6 asked whether ABM stays within 0.005 AUROC of native handling when the shift is not an association shift. Table 10 gives the mean cross-site and in-site AUROC of the six re-fitted methods on every testbed. H6 does not hold in all three families (Fig. 8, Table 3), and we had recorded in advance that H6(a) would fail. (a) On N1 GB-ABM is −0.0045 [95% CI −0.0073, −0.0019] relative to GB-native in A→B, whose lower limit is below the margin, and +0.0010 [95% CI −0.0009, +0.0029] in B→A, which satisfies it: the cross-site AUROC is 0.771 and 0.755 for GB-ABM, 0.775 and 0.755 for GB-native, and 0.781 and 0.757 for GB-presence, which is again the best method. Against MCAR-only masking GB-ABM is slightly ahead (A→B +0.0008 [95% CI −0.0015, +0.0032]; B→A +0.0020 [95% CI +0.0001, +0.0041]). (b) On N2 the mean difference to GB-native is +0.0351 [95% CI −0.0197, +0.1065]; with four source-site clusters the interval is too wide to establish non-inferiority, and against MCAR-only masking the difference is −0.0062 [95% CI −0.0268, +0.0099]. GB-ABM is ahead of GB-MRM in all four clusters (+0.0170 [95% CI +0.0083, +0.0255]). (c) In the five C scenarios without informative presence, GB-ABM is not worse than GB-native but better, by +0.0123 [95% CI +0.0079, +0.0166] (all twelve datasets), as masked training helps under rate shifts; relative to MCAR-only masking the difference is +0.0016 [95% CI −0.0013, +0.0049]. **H6 is therefore not supported** (a and b fail, c holds).

The low-shift control shows a small but consistent cost: on N3 GB-ABM is −0.0011 [95% CI −0.0016, −0.0007] relative to GB-native (ahead in only 1 of 12 source stations). The in-site AUROC of GB-ABM relative to GB-native is −0.0012 on N1, −0.0176 on N2 (a larger cost, in sites of 123–303 patients), −0.0009 on N3 and −0.0123 on C (median +0.0001).

**Table 10** Stage 2: mean cross-site and in-site AUROC of the six re-fitted methods per testbed (N1 by direction; N2, N3 and C averaged over units, C over its 84 dataset × scenario units).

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

![Fig. 8](../figures/fig15_stage2_forest.png)

**Fig. 8** Paired difference of cross-site AUROC, GB-ABM − GB-native and GB-ABM − GB-MCAR, with 95% intervals; N1 by stay-level bootstrap, N2, N3 and C by resampling clusters (source sites, source stations, datasets), SC3 and SC4 by resampling datasets. Symmetric-log axis; the dotted line is the −0.005 margin of H6.

### How strong are presence–outcome associations in the natural data?

The injected scenarios use a gap of 0.3 (SC3) and 0.1–0.4 (sweep) between the class-wise observation rates. The descriptive audit of the natural pairs (Table 11) puts the real data far below that range. In N1 the mean absolute gap between the observation rates of positive and negative ICU-hours is 0.014 in hospital A and 0.035 in hospital B; in N3 it is 0.003, and in N2 0.052 on average (up to 0.085 in one site). The change of the gap between source and target (the association shift) is 0.027 for N1 and 0.098 on average for N2. Natural data therefore lie at or below the lowest point of the dose–response curve, where ABM gains +0.0060 over MCAR-only masking at g = 0.1 and +0.0025 at g = 0, which is compatible with its being neutral on N1. The audit does not show that a larger association shift lowers the benefit of presence features: on the twelve N2 pairs the correlation between association shift and presence gain is ρ = +0.67 (p = 0.017; pairs share source sites and are not independent), and on the 132 N3 pairs it is −0.01. The audit uses target labels; it explains, but cannot be used to diagnose, the shifts.

**Table 11** Descriptive association-shift audit of the natural source → target pairs: mean absolute change of the per-variable observation rate (rate shift), mean absolute gap between the observation rates of the two classes in the source (source association), mean absolute change of that gap between source and target (association shift), and realised outcomes of GB-native and GB-presence (stage-1 rows).

| Testbed | Pairs | Mean rate shift | Mean source association | Mean association shift | Mean GB-native degradation | Mean presence gain (GB-presence − GB-native) |
|---|---|---|---|---|---|---|
| N1 | 2 | 0.049 | 0.024 | 0.027 | 0.060 | 0.0044 |
| N2 | 12 | 0.215 | 0.052 | 0.098 | 0.056 | 0.0106 |
| N3 | 132 | 0.011 | 0.003 | 0.005 | 0.008 | −0.0001 |

### Replication on nine tasks that were never fitted (H7, H9)

GB-ABM exceeded GB-MCAR by +0.0543 in SC3 and +0.2282 in SC4, in all nine tasks (exact p = 0.0039, the smallest two-sided value an exact test over nine tasks allows; Holm p = 0.008 for both), so H7 holds. The gain again grows with the strength of the pattern (SW1 +0.0112, SW2 +0.0357, SC3 +0.0543, SW4 +0.0783; Appendix Table 17), is small for the covariate-driven pattern CV3 (+0.0008), and is at most about 0.001 in the six scenarios without an association, among them the label-free negative control NC3 (+0.0011). These are the same patterns as on the development tasks. Against native handling, GB-ABM was ahead by +0.0059 (95% CI +0.0052 to +0.0067) averaged over the six scenarios without an association, so H9 holds; this margin is carried by the two rate-shift scenarios (SC1a +0.0089, SC1b +0.0225), where masked training helps in general, and not by the equalisation (GB-ABM − GB-MCAR in those scenarios is below 0.001). The held-out result therefore replicates the *direction and size* of the stage-2 findings across datasets, but SC3 and SC4 still contain the pattern that ABM removes, and nothing in it speaks to natural shift.

## Question 3. Several hospitals: habit or medicine? (H11–H15)

Stage 4 asks whether, with three source sites, a model can keep what all sites agree on and mask only the habit. Hypotheses H11 to H15 (with H11b, the variant for the sparse scenario) were fixed before the held-out rows were opened (Table 12, Fig. 9). Two did not hold, and in both cases the amendments had said in advance that they would not: H11 (CPM beats native handling when half of the variables carry a stable signal and half a habit; it beat both ABM variants but not native handling) and H12 (CPM costs nothing when no habit exists; it costs about 0.009 AUROC when the signal is stable). H11b (the sparse mixed scenario), H13 (the screen) and H15 (the pure variants) held; H14 (natural data) held on N3 and was inconclusive on N2. Unless stated otherwise the numbers below are means of the nine held-out tasks (five seeds each) and intervals are 95% percentile-bootstrap intervals over tasks.

**The screen finds the habits and leaves the rest alone (H13).** In MH3 the screen flagged 1.000 of the true habit variables (lower bound of the 95% interval 1.000, so every one in each task), and 0.043 of the stable variables (0.027 to 0.061). When no habit exists it flagged 0.004 (MH0) and 0.005 (MH1) of all variables, with upper bounds below 0.01. The same holds for the sparse scenario MH6 (sensitivity 1.000, false-flag share 0.018). H13 is supported. In MH4, where every source site shares the habit, the screen flags 0.0025 of the variables: there is nothing for it to see, which is the declared limit.

**Where habits and stable signals are mixed, CPM beats the single-site recipes and matches the oracle (H11, H11b).** Table 13 gives the mean AUROC at the target site for every method and scenario. When all variables are habits (MH2), native handling falls to 0.368, far below chance, MCAR-only masking recovers 0.483 and CPM reaches 0.647, the same value as the oracle and as site-wise ABM (all variables are flagged and every core is zero, so CPM reduces to site-wise ABM). Pooled ABM does slightly better here (0.675). In MH3, with half stable and half habit variables, CPM scores 0.948, equal to the oracle (0.948), and exceeds ABM by +0.037 (95% CI +0.024 to +0.052) and site-wise ABM by +0.032 (95% CI +0.021 to +0.045) in all nine tasks (Holm p = 0.0117, the smallest value that nine tasks permit after correction). Against native handling the difference is +0.010 (95% CI −0.002 to +0.021) (Holm p = 0.16): H11 is not supported, as A18 had recorded. The reason is the scenario: when half of the variables carry a strong stable signal, the stable half alone classifies well and native handling is hardly hurt by the other half (native 0.938). In the sparse scenario MH6, where the stable signal is weaker and the habits matter more, CPM scores 0.891 against 0.868 for native handling: +0.023 (95% CI +0.013 to +0.033), and +0.031 (95% CI +0.017 to +0.047) over ABM and +0.030 (95% CI +0.017 to +0.044) over site-wise ABM, in all nine tasks each (Holm p = 0.0117). H11b is supported.

**What CPM costs when the signal is stable (H12) and the pure variant (H15).** Where every gap is stable at every site (MH1), breaking all of them is expensive: ABM and site-wise ABM score −0.029 and −0.029 relative to native handling, and CPM is +0.020 above both. CPM itself is −0.0090 (95% CI −0.0125 to −0.0060) relative to native handling. The screen is not the cause, because CPM flags 0.005 of the variables and equals the oracle (0.9818 against 0.9818); the cost comes from the extra MCAR copies that CPM inherits from ABM, which dilute a strong stable signal (MCAR-only masking scores 0.9840). H12 is therefore not supported: its lower bound in MH1 is −0.0125, below the margin of −0.005, although in MH0 CPM is slightly *above* native handling (+0.0024 (95% CI +0.0014 to +0.0034)). Amendment A19, written after the development results had shown this, defined a variant without the MCAR step. **CPM-pure** is within the margin of native handling in both scenarios (MH0 +0.0008 (95% CI −0.0006 to +0.0027); MH1 −0.0002 (95% CI −0.0003 to −0.0000)), and it beats native handling in MH6 by +0.028 (95% CI +0.017 to +0.039) and site-wise ABM without the MCAR step by +0.060 (95% CI +0.039 to +0.078) (MH3) and +0.044 (95% CI +0.026 to +0.062) (MH6), in all nine tasks each (Holm p = 0.0117). H15 is supported. Descriptively, and outside H15, CPM-pure is also above native handling in MH3 (+0.029 (95% CI +0.017 to +0.041)). The price of protection is paid in-site: where a habit is masked, in-site AUROC falls (MH3: CPM 0.966, CPM-pure 0.972, native 0.975), because the habit is predictive at the source sites.

**The limit that cannot be removed (MH4).** When all three source sites share the habit and the target does not, CPM-pure scores 0.134, the same as native handling (0.133; difference +0.0013 (95% CI −0.0001 to +0.0029)), far below chance, while ABM without the MCAR step reaches 0.574. CPM with its MCAR copies is +0.260 (95% CI +0.131 to +0.423) above native handling, but only because random drops dilute the pattern and not because the screen saw it (it flagged 0.0025 of the variables), and it remains −0.149 (95% CI −0.187 to −0.118) relative to site-wise ABM. The recorded expectation that CPM would stay near native handling in MH4 (iii) failed for this reason. The scenario states plainly what CPM cannot do: a habit that is the same at every source hospital is, from source data alone, indistinguishable from medicine.

**Table 12** Stage 4: pre-registered hypotheses H11–H15 (A17–A19) and their verdicts. H11–H13 and H15 are confirmatory on the nine held-out tasks; H14 uses the natural leave-one-site-out testbeds. Estimates are paired differences in cross-site AUROC with 95% percentile-bootstrap intervals over tasks (H14: target sites).

| Hypothesis | Estimate | Criterion | Result |
|---|---|---|---|
| H11 MH3: CPM − native | +0.0100 [−0.0015, +0.0210] | lower bound > 0 and Holm p < 0.05 | 6/9 tasks; Holm p = 0.1641 |
| H11 MH3: CPM − ABM | +0.0374 [+0.0244, +0.0525] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H11 MH3: CPM − ABM-site | +0.0322 [+0.0207, +0.0446] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H11 overall |  | all three comparisons | not supported |
| H11b MH6: CPM − native | +0.0227 [+0.0127, +0.0334] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H11b MH6: CPM − ABM | +0.0312 [+0.0167, +0.0474] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H11b MH6: CPM − ABM-site | +0.0302 [+0.0169, +0.0444] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H11b overall |  | all three comparisons | supported |
| H12 MH0: CPM − native | +0.0024 [+0.0014, +0.0034] | lower bound > −0.005 | met |
| H12 MH1: CPM − native | −0.0090 [−0.0125, −0.0060] | lower bound > −0.005 | not met |
| H12 overall |  | MH0 and MH1 | not supported |
| H13(a) MH3: true habits flagged | 1.000 [1.000, 1.000] | lower bound > 0.8 | met |
| H13(b) variables flagged when no habit exists (MH0, MH1) | 0.004 [0.000, 0.009]; 0.005 [0.001, 0.010] | upper bounds ≤ 0.10 | met |
| H13 overall |  | (a), (b) | supported |
| H15 MH0: CPM-pure − native | +0.0008 [−0.0006, +0.0027] | lower bound > −0.005 | met |
| H15 MH1: CPM-pure − native | −0.0002 [−0.0003, −0.0000] | lower bound > −0.005 | met |
| H15 MH6: CPM-pure − native | +0.0282 [+0.0170, +0.0390] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H15 MH3: CPM-pure − ABM-site-pure | +0.0595 [+0.0390, +0.0782] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H15 MH6: CPM-pure − ABM-site-pure | +0.0435 [+0.0259, +0.0616] | lower bound > 0 and Holm p < 0.05 | 9/9 tasks; Holm p = 0.0117 |
| H15 overall |  | cost and benefit parts | supported |
| H14 N2 heart disease, 4 target sites: CPM − native | +0.0013 [−0.0156, +0.0181] | lower bound > −0.005 | not supported |
| H14 N3 air quality, 12 target stations: CPM − native | −0.0009 [−0.0012, −0.0006] | lower bound > −0.005 | supported |

**Table 13** Stage 4: mean AUROC at the target site per multi-site scenario for the eight methods (injected shift, three source sites). The oracle equalises exactly the variables whose gap differs between the source sites and the target and needs the target mechanism. "CPM flags" is the mean share of variables flagged by the habit screen. Held-out rows are confirmatory; development rows were used to design the method.

| Tasks | Scenario | native | MCAR | ABM | ABM-site | CPM | CPM-pure | ABM-site-pure | oracle | CPM in-site | Native in-site | CPM flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| held-out | MH0 no pattern | 0.8261 | 0.8287 | 0.8294 | 0.8291 | 0.8284 | 0.8269 | 0.8275 |  | 0.8284 | 0.8262 | 0.004 |
| held-out | MH1 stable only | 0.9908 | 0.9840 | 0.9619 | 0.9623 | 0.9818 | 0.9907 | 0.9582 | 0.9818 | 0.9816 | 0.9909 | 0.005 |
| held-out | MH2 habits only | 0.3679 | 0.4828 | 0.6749 | 0.6470 | 0.6470 | 0.7119 | 0.7119 | 0.6470 | 0.8701 | 0.9003 | 1.000 |
| held-out | MH3 half stable, half habit | 0.9384 | 0.9243 | 0.9109 | 0.9161 | 0.9483 | 0.9674 | 0.9079 | 0.9484 | 0.9663 | 0.9748 | 0.522 |
| held-out | MH4 shared habit (unidentifiable) | 0.1329 | 0.3526 | 0.5430 | 0.5423 | 0.3929 | 0.1342 | 0.5736 | 0.5423 | 0.9820 | 0.9911 | 0.003 |
| held-out | MH5 weak habits (0.15) | 0.9649 | 0.9566 | 0.9296 | 0.9322 | 0.9598 | 0.9692 | 0.9209 | 0.9601 | 0.9634 | 0.9714 | 0.510 |
| held-out | MH6 sparse: d/8 stable, d/8 habit | 0.8680 | 0.8720 | 0.8595 | 0.8605 | 0.8907 | 0.8961 | 0.8526 | 0.8905 | 0.8972 | 0.9030 | 0.151 |
| development | MH0 no pattern | 0.8281 | 0.8311 | 0.8331 | 0.8309 | 0.8301 | 0.8288 | 0.8311 |  | 0.8325 | 0.8302 | 0.005 |
| development | MH1 stable only | 0.9856 | 0.9701 | 0.9360 | 0.9329 | 0.9687 | 0.9830 | 0.9328 | 0.9688 | 0.9683 | 0.9841 | 0.002 |
| development | MH2 habits only | 0.4862 | 0.6310 | 0.7515 | 0.7474 | 0.7474 | 0.7588 | 0.7588 | 0.7474 | 0.8654 | 0.8877 | 1.000 |
| development | MH3 half stable, half habit | 0.9349 | 0.9062 | 0.8820 | 0.8848 | 0.9383 | 0.9576 | 0.8826 | 0.9391 | 0.9510 | 0.9659 | 0.515 |
| development | MH4 shared habit (unidentifiable) | 0.2031 | 0.4634 | 0.6698 | 0.6738 | 0.5015 | 0.2565 | 0.6821 | 0.6738 | 0.9671 | 0.9844 | 0.002 |
| development | MH5 weak habits (0.15) | 0.9534 | 0.9378 | 0.9015 | 0.9039 | 0.9429 | 0.9546 | 0.8933 | 0.9438 | 0.9468 | 0.9563 | 0.445 |
| development | MH6 sparse: d/8 stable, d/8 habit | 0.8751 | 0.8705 | 0.8534 | 0.8553 | 0.8852 | 0.8946 | 0.8522 | 0.8847 | 0.8926 | 0.9045 | 0.142 |

![Fig. 9](../figures/fig19_stage4_cpm.png)

**Fig. 9** Paired differences in target-site AUROC on the nine held-out tasks (**a**, one point per task; bars are means; symmetric-logarithmic axis) and on the natural testbeds (**b**, one point per target site). Blue: CPM minus native handling; green: the pure variant (no extra random drops) minus native handling; orange: CPM minus site-wise ABM. The dotted line in **b** marks the non-inferiority margin of −0.005.

**Natural multi-site data (H14).** On the twelve air-quality stations, each predicted from four random source stations, all methods score within 0.001 of each other (native 0.9023, CPM 0.9014; Table 14). CPM is −0.0009 (95% CI −0.0012 to −0.0006) relative to native handling, a small but consistent deficit (CPM is lower in every target), inside the margin of −0.005, so H14 holds for N3. The screen flags 21% of the variables on average, most often NO2 and its lags and O3, which are plausible candidates for station-specific measurement behaviour but are not a validated habit. On the heart-disease data, each site is predicted from the other three. CPM scores 0.8003 against 0.7990 for native handling (+0.001 (95% CI −0.016 to +0.018)), while MCAR-only masking scores 0.7800; with four targets of 123 to 303 patients the interval is too wide for the non-inferiority margin, so H14 is not supported for N2 (a failure to show non-inferiority, not evidence of harm). The screen flags 9% of the variables, the slope of the ST segment in 70% of the fits, and the pure variant is −0.011 (95% CI −0.035 to +0.019) relative to native handling. In short, the natural data show no gain from CPM and no clear loss; they do not show that real hospitals have habits that CPM would fix.

**Table 14** Stage 4: natural multi-site testbeds. Mean target-site AUROC over target sites and five seeds; intervals resample target sites.

| Testbed | Targets | native | MCAR | ABM | ABM-site | CPM | CPM − native | CPM-pure − native | Variables flagged | Most often flagged (share of fits) |
|---|---|---|---|---|---|---|---|---|---|---|
| N2 heart disease (leave one site out) | 4 | 0.7990 | 0.7800 | 0.8025 | 0.8006 | 0.8003 | +0.0013 [−0.0156, +0.0181] | −0.0111 [−0.0345, +0.0190] | 0.088 | slope (0.70); oldpeak (0.15); trestbps (0.10); thalach (0.10) |
| N3 air quality (4 random source stations) | 12 | 0.9023 | 0.9013 | 0.9014 | 0.9014 | 0.9014 | −0.0009 [−0.0012, −0.0006] | −0.0002 [−0.0005, +0.0000] | 0.207 | NO2 (0.75); NO2_lag6 (0.75); NO2_lag3 (0.73); O3 (0.57) |

**Recorded expectations.** Twelve expectations, (i) to (xii), were written down in A17–A19. On the held-out tasks eight held. (ii) CPM's point estimate exceeds native handling in MH2 and MH3, exceeds site-wise ABM in MH3 and equals the oracle in MH2. (iv) The screen flags more than half of the true habit variables in the weak-habit scenario MH5 (sensitivity 1.00). (v) Fewer than a quarter of the variables are flagged on N2 and N3, and CPM is within the margin of native handling on N3. (vii) CPM exceeds native handling and site-wise ABM in MH6. (viii) CPM exceeds native handling in MH4 but stays below site-wise ABM. (ix) CPM-pure is within 0.005 of native handling in MH0 and MH1. (x) CPM-pure is within 0.02 of native handling in MH4, and site-wise ABM without the MCAR step exceeds it by more than 0.1. (xi) CPM-pure exceeds native handling and site-wise ABM without the MCAR step in MH6, and exceeds the latter in MH3. Four failed. (i) ABM and site-wise ABM were expected to be more than 0.005 below native handling in MH1, which they are (−0.029 and −0.029), while CPM was expected to be within 0.005 of it, and it is −0.0090 below it. (iii) CPM was expected to stay within 0.005 of native handling in MH4 (described above). (vi) CPM was expected not to exceed native handling in MH3, and its point estimate is +0.010 above it (H11 still failed, because the interval includes zero). (xii) CPM-pure was expected to be within 0.005 of native handling on N2 and N3; on N3 it is −0.0002, on N2 −0.011 with a very wide interval. In the development data the same four failed together with (x), which then did not hold (CPM-pure was +0.053 above native handling in MH4) and held in the held-out tasks (+0.001).

## Further analyses

Ablations of the MRM design, post hoc early stopping on masked validation data, robustness to perturbations of the target hospital, training-set size, tuned baselines, efficiency, cluster-level and duplicate-row sensitivity analyses and the decomposition of the N1 loss are reported in the Appendix. Their conclusions: the stage-1 gain of masked training under injected rate shift depends on how much is masked, not on which mechanism or on data volume; masking never beat native handling on N1 under any perturbation level; and the tuned-baseline check changes no verdict.

# Discussion

**What the evidence says.** The study has four stages and the evidence is mixed, so we summarise it by the three questions of the Introduction. *Q1, will it break?* Tree-ensemble models can lose a large part of their accuracy when a class-conditional presence pattern changes between sites. The first stress test, which matches the target's observation rates, cannot see this (H2); the association-removal stress test (ARS) can, but its permutation-calibrated version failed its false-positive criterion (H8), and a repaired score computed from the validation table's own class rates flagged none of 54 association-free held-out units with a fixed threshold (H10). *Q2, one hospital?* Association-breaking masking (ABM) beat MCAR-only masking in every one of nine held-out tasks under injected informative-presence shift (H5, H7), by an amount that grows with the strength of the pattern, but those scenarios are built around the pattern it removes; on natural shift it was neutral to slightly costly (H6 not supported), and where the clue is stable it is expensive (−0.029 AUROC in MH1). *Q3, several hospitals?* The consensus screen found every injected habit and almost no false habits (H13), CPM matched an oracle that knows the target mechanism where habits and stable clues were mixed and beat both single-site recipes there, and it beat native handling when habits were sparse (H11b). It did not beat native handling when half of the variables carried a strong stable clue (H11), it cost −0.009 AUROC when all clues were stable (H12; its variant without random drops did not, H15), and on the natural multi-site data it neither helped nor clearly harmed (H14). The honest summary is narrower than the title might suggest: the tools do what they were designed to do where the mechanism is known, with costs we can name, and in the natural data we could examine the presence–outcome clues were too weak, and the dominant sources of shift too different, for any of them to matter.

**Habit or medicine, and what the consensus buys.** The idea behind CPM is that a clinical signal is the same at every hospital and a habit is not, so the variation of the class-conditional presence gap between source sites carries the information that a single site lacks. The held-out results support this reading in the setting where it can be tested cleanly. The screen separates the two kinds of variable almost perfectly (1.000 of habits flagged against 0.043 of stable variables), and in MH3 CPM is indistinguishable from the oracle (0.948 against 0.948), so there is little left to gain from a better screen in that design. Two limits matter more. First, the benefit over native handling depends on how much the habits matter relative to the stable clues: with half of the variables carrying a strong stable clue the model is hardly hurt by the other half (H11), and the benefit appears in the sparse scenario where the habits are a larger share of what the model can still learn. Second, the extra MCAR copies that CPM inherits from ABM cost AUROC when nothing shifts, and the variant without them (CPM-pure, defined after the development results had shown this, A19) removes that cost without losing the benefit in the mixed and sparse scenarios; but it also leaves the model exposed to a rate shift, which our multi-site scenarios did not include. A shared habit, finally, is invisible to any method that has only source data: in MH4 CPM-pure is as bad as native handling, and only the recipe that breaks every clue (site-wise ABM) is protected. That is the price of what a consensus can buy; it is not a defect that a better implementation would remove.

**Why equalising observation rates helps, and where it stops.** A tree ensemble that handles missing values natively can split on "this value is missing". If a variable is missing more often in one outcome class, such a split carries label information in the source data, and the model learns it. When the class-conditional pattern is lost or reversed at deployment, the learned splits become wrong in a systematic direction, which is why GB-native falls far below chance in SC4. MCAR-only masking and MRM drop cells independently of the label, so they leave the class-wise gap intact (their copies show the original gap diluted, not removed). ABM drops, for each variable, observed cells of the more-often-observed class until the per-class observation rates agree, so that in the added copies presence carries no information about the label and the model has to use the observed values. Three observations from the data fit this reading: the gain over MCAR-only masking grows with the injected gap (+0.0060 at g = 0.1 to +0.0433 at g = 0.4); copies that contain only equalised rows (GB-ABM-pure) do better still under reversal (0.799 against 0.678), which says that the unequalised original rows are where the remaining association is learned; and the ARS of the ABM-trained models is lower than that of GB-native at every gap. A further three scenarios (A13) show the same direction with smaller sizes: a pattern on a quarter of the variables (+0.0205 [95% CI +0.0109, +0.0294]), a covariate-driven pattern whose realised class gap is 0.08 (+0.0061 [95% CI +0.0009, +0.0118]), and no gain in a label-free negative control (+0.0024 [95% CI −0.0003, +0.0054]). These are consistent with, and do not prove, the mechanism, and all of them come from injected data. The price shows up where the gap is not injected: keeping only equalised rows reduced the in-site AUROC by −0.040 in C, which is why we kept the original rows in the primary recipe.

**Why natural shift was not helped.** On N1 the presence variant of the same tree model had the highest cross-site AUROC in both directions, and the masked variants were below GB-native in A→B (GB-ABM by −0.0045 [95% CI −0.0073, −0.0019]) and within about 0.005 of it in B→A (GB-ABM +0.0010 [95% CI −0.0009, +0.0029]). The audit explains part of this. In N1 the class-wise observation gap is about 0.014 to 0.035 and its change between hospitals about 0.027, several times below the injected gaps and below the smallest value we swept; at that level the sweep predicts a gain of about +0.003 to +0.006, and GB-ABM is within a few thousandths of GB-MCAR on N1. In N1 the presence of a measurement seems to be informative in the same direction in both hospitals, so removing it only costs accuracy; Pike et al. report that the benefit of observation-pattern features depends on the transfer direction in other ICU data sets [5], and our two directions do not contradict that. The N2 sites are the one natural case in which the audit and the sweep overlap: the mean association shift is 0.098, about the g = 0.1 point of the sweep (whose test gap is zero), and the mean ARS of GB-native is 0.086, close to its value at g = 0.1 (0.091). There GB-ABM was ahead of GB-native by +0.0351 [95% CI −0.0197, +0.1065] but not ahead of MCAR-only masking (−0.0062 [95% CI −0.0268, +0.0099]), with four source sites and an in-site cost; the gain over native handling in N2 is therefore the one that plain masking also delivers, not evidence for association removal.

**What the diagnostics are and are not.** MTRS needs only the target observation rates and the frozen model; ARS needs only source data and labels. Where deployment differs from development in the *rate* at which variables are observed, MTRS is informative (mean MTRS equals mean realised loss in SC1b). It is blind by construction to a change of the presence–outcome association and to target sites that measure *more* often than the source. ARS covers the second of these, because it asks how much of the model's accuracy depends on presence–outcome association regardless of what the target does, and for GB-native in SC3 and SC4 its mean (0.278 and 0.278) approaches the realised loss (0.243 and 0.782). The raw ARS has a floor of about 0.012 on the development data (SC0 and the negative control NC3 give 0.012 and 0.013) and of 0.0019 on the larger held-out tasks. Stage 3 traced it to the model's reliance on a chance gap between the class-wise observation rates of its own training sample, which falls with the size of the training table, and a permutation null that does not refit the model could not remove it. Taking the rates from the validation table (ARS^val^) did, and a fixed flagging rule ARS^val^ > 0.02 flagged none of the association-free held-out units; the threshold, the floor diagnosis and the advantage over the raw ARS on small tasks all come from injected data, and the diagnosis is a reading of the evidence that we did not test by refitting models on permuted labels. It is not a predictor of loss in general: without SC3 and SC4 it adds nothing to MTRS, it overstates the exposure on N2 (mean ARS 0.086 against a realised loss of 0.056), and on N1 it is small (0.0048 and 0.0122) next to a loss that is mainly something else. A reasonable reading is ARS as a *source-side warning*: a value near zero says a model does not lean on presence–outcome associations; a value of the order of 0.1 says that it does, and that the deployment site's pattern should be checked before trusting the model. The threshold of 0.02 was fixed before the held-out tasks were fitted and tested only on injected shift; we did not validate it on natural shift, where N1 and N3 fall below it and N2 far above it. Both tests are lower bounds on exposure and neither is evidence of safety. A complementary check that needs no new method is to compare a model with and without presence features on the target data when labels become available; informative presence is well documented in routine health data [1, 2].

**Practical consequences.** These follow from two hospital systems, four small heart-disease sites, twelve air-quality stations and injected tasks, and are hypotheses for local checking, not rules. (i) *Before deployment*, compute the class-wise observation rates of the source data and the ARS^val^ of the trained tree model (minutes, no target data), reading it against the size of the training table, because small tables give a raw ARS floor of about 0.01; where the gap between classes is of the order of 0.1 or more, models that are given missing values natively should not be assumed to transport. (ii) *With one source hospital*, ABM kept the AUROC loss small in the injected scenarios but cost accuracy where the clue was stable; treat it as insurance with a premium, not as an improvement. (iii) *With several source hospitals*, run the habit screen first: it is cheap, it flagged almost nothing when there was nothing to flag, and the list of flagged variables is itself informative to clinicians (on the air-quality data it pointed at NO2 and ozone, on the heart-disease data mostly at the slope of the ST segment). If it flags nothing, no masking is needed. If it flags variables, CPM-pure was the better choice in our held-out tasks when no rate shift is expected; the random-drop step is the part to add if rate shifts are also a concern, at the cost shown in MH1. (iv) A habit common to all source hospitals is not detectable; adding a hospital with different practices to the source set is the only remedy that does not depend on the method. (v) Report the in-site cost and a native-handling comparator with any robustness recipe, and an unmasked duplicate control with stacking-based augmentation. (vi) Evaluate on natural shift whenever possible: the injected scenarios rewarded masking strongly and the natural ones did not.

**Relation to prior work.** The theory of missingness shift shows that the Bayes-optimal predictor is unaffected by ignorable shifts and that practical estimators differ in robustness [4]; with missingness indicators, adaptation to a changed mechanism reduces to covariate shift, which still needs target data [8, 9]. Our stress test and training recipe need no target data and address the part of the mechanism that a tree model can learn from presence, which the literature on informative presence describes qualitatively [1, 2, 5]. Train-time masking recipes in neural models report robustness gains against copied MCAR, MAR and MNAR overlays [12], and methods that regularise trees to avoid reliance on likely-missing features address a related test-time problem [41]; neither equalises per-class observation rates, and neither was evaluated in the presence-association setting we studied. The closest work on *selecting* which missingness signals to trust keeps indicators by in-sample informativeness [13] or trains neural models for unseen missingness shifts [14]; both are single-data-set or site-blind, whereas CPM uses the *stability across sites* as the selection criterion. Lasko et al. argue that site-specific clinical practices are a main reason for failure to transport and suggest isolating their imprint [49]; CPM is one operational reading of that suggestion for tree ensembles, and Jeanselme et al. approach the same shift with a neural observation-process model [50]. We found no prior work that does so, with the caveat that our search was limited to titles. The closest baseline we could build from the adaptation family, importance weighting of missingness patterns with unlabelled target data (GB-IW), was below GB-native on N1 and not significantly different from it on N2.

## Conclusion

A hospital risk model that learns *which tests were ordered* learns some medicine and some habit, and only the medicine travels. Across four pre-registered stages we built and tested one tool for each of three questions. A source-only stress test can warn that a model leans on such clues (after its first calibration failed and was repaired); with one source hospital, breaking every clue repairs injected shift at a cost where the clue is stable; and with several source hospitals, a consensus screen finds injected habits almost without false alarms and lets the model keep what all sites agree on, matching an oracle where habits and stable clues are mixed. Two earlier proposals and several pre-registered criteria were not supported, CPM did not beat native handling in every scenario, it did not help on the natural data we could study, and a habit shared by all source hospitals cannot be detected from source data. The claim we can support is therefore a diagnosis and a set of conditional remedies, tested where the mechanism is known and with their costs reported. The data, protocol, amendments, code and every number in this paper are in the accompanying package so that the findings can be checked and extended.

## Limitations

- **Few natural shifts.** The natural-shift evidence rests on two hospital systems (N1, two directions) and four heart-disease sites (N2, 12 ordered pairs that share sites and are therefore not independent). The stay-level bootstrap in N1 quantifies sampling uncertainty of the target hospital, not the uncertainty from having only two hospitals. Conclusions about the population of hospitals are not supported.
- **Stage-4 scenarios are injected, and designed around the idea.** A habit is defined in MH2 to MH6 as a gap that differs between sites and a stable clue as a gap that is common to all sites, so the near-perfect sensitivity of the screen shows that it detects this contrast, not that real habits have it. The three source sites of the controlled series are random splits of one table: they differ in nothing but the injected gap, whereas real hospitals also differ in case mix, which adds heterogeneity that the screen cannot tell from a habit. We used three source sites throughout and did not vary their number; with two sites the test has little power, and with many it will flag small differences. The screen's settings (Cochran Q, Benjamini–Hochberg at q = 0.05, a conservative core from 95% limits, at least 10 rows per class and site) were fixed in advance and their sensitivity was not examined. A post hoc simulation of the screen alone (Appendix A9) shows that its power depends on the size of the habit and on the number of positive rows per site: gaps of 0.10 need about 400 to 1,000 rows per site at a 30% positive share and about 1,000 to 3,000 at 5%.
- **No rate shift in the multi-site scenarios.** The target mechanism changes the class-conditional gap of a variable but keeps its overall observation rate. A change of the rates alone, which stage 1 showed to matter for other methods, was not part of stage 4, and CPM-pure, which has no random drops, may be more exposed to it than CPM.
- **The natural multi-site evidence is inconclusive.** N3 is a low-shift control on which every method is within 0.001; N2 has four target sites of 123 to 303 patients, and its interval for CPM against native handling spans −0.016 to +0.018. The variables the screen flags there (NO2 and its lags, the ST-segment slope) are candidates, not validated habits: we have no ground truth about which measurements are habits in these data.
- **A habit shared by every source site is invisible to CPM.** This is the declared identifiability limit (MH4). Adding a source site with different practices, or ABM, is the only protection, and ABM costs accuracy where clues are stable.
- **Stage 4 is partly post hoc and its held-out tasks are not new to the project.** The sparse scenario MH6 and H11b (A18) were added after a one-task implementation check; the pure variants and H15 (A19) were added after the development results had shown the cost of the random-drop step. The nine held-out tasks were fitted in stage 3 with other methods and scenarios, and no stage-4 method was designed or tuned on them, but they come from the same benchmark family as the development tasks. Two of five main hypotheses (H11, H12) failed as predicted, and a third (H14) was inconclusive on one testbed.
- **Cohort definition.** The N1 cohort rule removes rows after clinical onset using the label, and the challenge label itself is shifted six hours before onset. Absolute AUROCs are therefore not estimates of performance in a live deployment stream; paired differences between methods are unaffected because every method sees the same rows. We did not evaluate the challenge's utility score, calibration-in-the-large against clinical decision thresholds, or any clinical outcome.
- **Controlled scenarios favour the proposals by design.** SC1, SC2 and SC5 lie inside the family of mechanisms that MRM samples. SC3 and SC4, and the dose–response sweep, are built around exactly the class-conditional presence pattern that ARS measures and ABM removes, with the same gap for every variable; the support for H5 is therefore a mechanism check that the equalisation step does what it is designed to do, not evidence that it generalises. Two further scenarios with a sparse and a covariate-driven pattern (A13) show smaller but positive gains, and a label-free negative control shows none, but real association shifts may be mixed with changes of the feature distribution itself, differ between variables in sign, and are not covered by any of our generators.
- **The mixture is hand-specified.** The mechanism mixture, rate range and number of copies were fixed before the study and varied only in the sensitivity analysis; no attempt was made to learn them. K masked copies multiply training cost.
- **The diagnostics are coarse.** MTRS matches per-variable observation rates with independent drops and never adds observations, so it cannot register a target that is observed more often, nor a change of the association between presence and outcome. ARS removes per-variable class-wise rate differences only; it does not see dependence between variables' missingness (which variables are measured together), time-dependence, or associations that run through values rather than presence. Neither is a predictor of the size of the change in AUROC of an arbitrary model, and ARS overstated the exposure on N2 (Discussion). No threshold on ARS was validated.
- **Stage 2 is exploratory relative to stage 1.** ARS, ABM and H4–H6 were written down (A11) before any stage-2 model was fitted, but after every stage-1 verdict was known and because of the stage-1 failure; the dose–response sweep (A12) was specified while the main stage-2 run was executing and after its first N1 log lines had been seen. Stage-2 verdicts therefore carry less weight than a blind replication would, and a recorded prediction (H6(a) fails) is the only place where the outcome was fixed in advance. H4 was pre-registered as a conjunction whose second part fails by a narrow margin (lower limit −0.002 with 24 units that come from 12 datasets, two per dataset); a post hoc analysis that resamples datasets instead of units has a lower limit of 0.21, so a different pre-registered resampling unit might have led to a supported verdict, and we report the verdict as written.
- **Stage 3 is partly post hoc, and its held-out tasks are not independent of the design.** The permutation-calibrated ARS (A14) failed its pre-registered false-positive criterion. The floor diagnosis, ARS~rev~ and ARS^val^ (A16) were defined after the development results of A14 had been seen; H10 is a held-out test of ARS^val^, but every development-data comparison of ARS^val^ with the raw ARS is post hoc, the explanation (a chance association in the training sample that the fitted model leans on) is a reading supported by two observations (the sign of ARS~rev~ and the dependence on training size) and was not tested by refitting models on permuted labels, and on the held-out tasks, whose training tables are large, ARS^val^ is not distinguishable from the raw ARS. The nine held-out tasks come from the same benchmark family and were evaluated with scenarios, a stress test and a recipe designed on the twelve development tasks; they test generalisation across datasets, not across scenario designs, and none of them has a natural presence–label association. The flagging threshold 0.02 is a fixed convention, was not tuned and was not validated on natural shift, and it missed the weak covariate-driven pattern CV3 in every held-out task. The row-level permutation null treats rows as independent, which they are not in N1 and N3, so its p values there are descriptive. ARS^val^ is noisy when the validation table is small (the N2 sites have about 12–30 validation rows), and the validation table is not strictly independent of the fitted model because early stopping selects the number of trees on it (a single scalar). The smallest injected gap examined is 0.1, so the detection power for weaker patterns is untested, and the held-out detection test is easy by design because the injected patterns are large compared with the floor.
- **ABM uses source labels.** ARS and ABM use the labels of the source training and validation data, never target data or target labels. This is unproblematic for a model trained on those labels, but it means that ABM is not applicable when the source labels are themselves recorded under the process that creates the presence pattern (for example, labels defined by a test that is only ordered in some cases), and that the equalisation rates are estimated from the source and can be noisy for rare classes or rare variables. The recipe keeps the original rows in each stacked training set; the pure variant, which does not, lost much in-site accuracy.
- **No invariance-learning or neural baselines for association shift.** We compared ABM with native handling, presence features, MCAR and MRM masking, importance weighting, imputation and two non-tree models. Methods that learn representations invariant to presence patterns, or that use target data to adapt to a changed mechanism [8, 9], were not run, so we cannot say how ABM compares with them. For CPM the closest works are a rule for adding missing-indicator features by in-sample informativeness [13], which has no counterpart in a tree model with native missing-value handling, and a neural method for unseen missingness shifts [14], which we did not run.
- **Natural association shifts are weak and few.** The natural class-wise observation gaps in our data are several times below the injected ones (mean source gap 0.003 to 0.052; the injected gaps are 0.1–0.4; Table 11), although the change of the gap between N2 sites (mean 0.098) is comparable to the smallest injected shift, the two hospital systems of N1 are the only hospital-scale test, and N2 has four sites. The audit uses target labels and is descriptive; it shows neither that larger natural shifts lower the benefit of presence features nor that they do not.
- **Model coverage.** We compare gradient-boosted trees, logistic regression and one MLP. Sequence models that model measurement times explicitly [26], generative missing-data models [23, 24], neural architectures designed for missingness shift [4], methods that use target data beyond importance weights [8, 9] and tabular foundation models [45] were not evaluated; TabPFN-type models are not feasible on four CPU cores at this data size.
- **Stacking and early stopping.** GB-MRM, GB-MCAR and the ablation variants train on the original rows plus masked copies and stop early on the *unmasked* source validation split. Stacking changes the effective sample size seen by the regularisation of the trees (the duplicate control MRM-dup shows this alone moves N1 AUROC), and early stopping on unmasked data may choose a model that is too reliant on the signals that masking tries to remove. A post hoc check with early stopping on masked validation data (amendment A10) improved both masked recipes slightly on the i.i.d. tabular testbeds without changing their ranking, but it could not be run on N1, where the natural-shift conclusion rests, because the features there are derived from event sequences.
- **Independent per-copy mechanism draws.** The pre-registered recipe draws the mechanism of each of the K = 3 copies independently, so a single model often sees one to three of the four families and the leave-one-mechanism-out ablations are partly confounded by which mechanisms were realised (Results). The exploratory variant that draws mechanisms without replacement (amendment A9) was added after the main results were known and is reported only as a diagnosis.
- **Duplicate rows in C.** Some of the twelve OpenML tables contain many exact duplicate rows across the train/test split (up to nearly half of the test rows for one dataset). This is identical for all methods, but it favours methods that fit the training rows closely, and it affects the margin between GB-MRM and GB-MCAR (Results, post hoc sensitivity analysis). We kept the datasets because the selection was fixed before the results were known.
- **Post-hoc and secondary analyses.** The post hoc recomputation of H4 with ARS^val^, the diagnose-then-treat policy, the floor-versus-size correlation, the decomposition of the N1 loss, the per-scenario correlations of MTRS and ARS, the pooled correlation without the label-informative scenarios, the mechanism-coverage analysis, the duplicate-row sensitivity analysis, the cluster-level analyses and the association-shift audit were not part of the pre-registered hypothesis families, were not adjusted for multiplicity and are descriptive.
- **Literature coverage.** The novelty assessment is based on keyword searches of one bibliographic database and web search and on reading of the closest papers (title and abstract level for the stage-4 additions); no patent database or full systematic review was used. Relevant work, in particular on invariance learning across sites, may have been missed.
- **Tuning.** Baselines use fixed, sensible defaults; the tuned-baseline check covers a pre-specified subset and a small random search. A larger search could change absolute numbers.
- **Process.** The pre-registration is time-stamped only by the files in the code package; it was not deposited with an independent registry. One baseline defect (amendment A5) was found and repaired during the run, after a few early log lines had been seen; the repair strengthens the baselines and all affected rows were recomputed. Stage-2 code was committed before the stage-2 run, and the stage-2 re-fit reproduced the stage-1 rows of the shared methods exactly (determinism check), which bounds the possibility of unnoticed drift between the two stages but does not make stage 2 blind.

# Appendix: additional results

## A1. What drives the stage-1 gain under injected shift? Ablations (RQ4)

The ablation variants (Table 33, Fig. 10) separate three possible explanations for the gain of GB-MRM over GB-native in C. *Data volume* is not the explanation: stacking three unmasked copies (MRM-dup) gives 0.7100 against 0.7068 for GB-native and 0.7552 for GB-MRM. *Mechanism diversity* is not the explanation either: removing the block-outage mechanism improves the full recipe (MRM-noBlock +0.0050 relative to GB-MRM, Holm p 0.016), removing MAR or MNAR changes it by −0.0053 and −0.0016, and MCAR-only masking is at least as good (GB-MCAR 0.7592). What does matter is the *amount* of masking: relative to GB-MRM, the mean AUROC changes by −0.0266 with one copy instead of three (Holm p <0.001), by +0.0112 with six copies (<0.001), by +0.0098 when the maximum masking rate is raised from 0.5 to 0.75 (<0.001) and by −0.0209 when it is lowered to 0.25 (<0.001). Masking the derived features instead of the raw events (MRM-featlevel) is no different from the full recipe (−0.0035), and adding the presence block (MRM-presence) loses most of the gain (0.7124), plausibly because the model can again rely on the signal that the deployment shift destroys (not tested separately). On N1 no variant exceeds GB-native (0.7648); the unmasked duplicate control alone already lowers the N1 AUROC to 0.7607 (GB-MRM 0.7593, GB-native 0.7648), so most of the N1 gap between GB-MRM and GB-native is attributable to stacking copies (which changes how early stopping and the regularisation of the trees behave) rather than to the masking itself. N1 has only two units, so these N1 comparisons are descriptive.

The pre-registered recipe draws the mechanism of each of the three copies independently, so a single model often sees few mechanisms. Replaying the random stream (Supplementary, `mrm_mechanism_coverage_N1.csv`), a GB-MRM model on N1 contains on average 2.5 distinct mechanisms among its three masked copies; MAR was drawn in 40% of the ten (direction, seed) models, MNAR in 70% and block outage in 60%. The leave-one-mechanism-out ablations are therefore partly confounded by which mechanisms happened to be realised (in the first N1 seed the MRM-noMAR and MRM-noMNAR models were identical because both drew three block outages), and they should be read as a sensitivity analysis of the recipe, not as a clean attribution.

**Early stopping on masked validation data (post hoc, A10).** A reviewer objection to the recipe is that early stopping on the *unmasked* validation split selects a model that is too reliant on the signals masking tries to remove. For the i.i.d. tabular testbeds we therefore reran GB-MRM and GB-MCAR with an early-stopping set made of the unmasked validation rows plus three copies masked with the same mixture (MRM-mval, MCAR-mval; Table 31). In C this helps both recipes slightly (MRM-mval versus GB-MRM +0.0032, Wilcoxon p < 0.001, ahead in 10 of 12 datasets; MCAR-mval versus GB-MCAR +0.0028, p < 0.001), but it does not change the ranking: MRM-mval remains below MCAR-mval (−0.0036, p = 0.002, ahead in only 2 of 12 datasets) and both remain far above GB-native (0.758 and 0.762 versus 0.707). In N2, MRM-mval raises the mean cross-site AUROC from 0.719 to 0.731 (p = 0.110) and the in-site AUROC from 0.709 to 0.740, against 0.757 for GB-native, so part of the in-site cost in small sites is an early-stopping effect; MCAR-mval is unchanged (+0.0014). The N1 features are derived from event sequences and this variant is not defined there. None of these comparisons is part of the pre-registered hypotheses, none is corrected for multiplicity, and none changes a verdict on H1–H3.

![Fig. 10](../figures/fig07_ablation.png)

**Fig. 10** Ablations of the MRM design. Difference in mean cross-site AUROC to the full GB-MRM (positive = better than full GB-MRM); blue: MRM variants, orange: GB-native and GB-MCAR. N2 and C show the mean paired difference over units with a 95% percentile-bootstrap interval; N1 has two units and shows point differences only. MRM-dup: three unmasked copies (volume control); MRM-strat: post hoc variant with mechanisms drawn without replacement.

## A2. Robustness, training size and tuning (RQ5)

Adding random missingness to the target hospital (Fig. 11a, Table 28) reproduces the premise of the study for the presence variant. Relative to GB-native, GB-presence is +0.0044 AUROC without extra missingness, −0.0082 with 50% and −0.0144 with 70% extra missingness (paired over the ten direction × seed cells; at 70% it is lower in every cell). Masked training does not overtake native handling at any level: GB-MRM is −0.0056, −0.0041 and −0.0043 at 0%, 30% and 70% extra missingness, and GB-MCAR −0.0031, −0.0017 and −0.0013. Full outage of the laboratory feed changes all methods by less than 0.002 AUROC relative to GB-native (GB-MRM −0.0017), and under measurement noise the presence variant gains (+0.0085 at 0.3 SD) while GB-MRM loses (−0.0065). With ten paired cells per level these sweeps are descriptive; no formal test was planned for them.

Reducing the number of source training stays (Fig. 11d, Table 29) did not reveal a small-sample regime in which masking helps: GB-MRM relative to GB-native is −0.0088 with 5% of the training stays, −0.0016 with 10%, −0.0001 with 25% and −0.0089 with 50%.

The tuned-baseline check (Table 32) selected one of twelve LightGBM configurations per method by source-validation AUROC on N2, four N3 stations and four C tasks. It does not change the conclusions: on C the tuned GB-MRM exceeds the tuned GB-native by +0.0473 AUROC but not the tuned MCAR-only model (0.7891 versus 0.7841), and the N2 and N3 differences to GB-native are small (+0.0114 and −0.0007).

*Post hoc*, to test whether the instability of independent mechanism draws explains the weak performance of the recipe, MRM-strat draws the three mechanisms without replacement (every model then sees three different families). It did not help: its mean cross-site AUROC is 0.7566 on N1 (GB-MRM 0.7593), 0.7162 on N2 (0.7194) and 0.7488 on C (0.7552; Holm p 0.170 against GB-MRM). The instability is a property of the recipe that should be understood by users, but it does not account for the negative result.

![Fig. 11](../figures/fig08_robustness.png)

**Fig. 11** Robustness of the N1 result, paired with GB-native over the ten direction × seed cells (mean and t-based 95% interval). **a** Extra random missingness added to the target hospital. **b** Fraction of target stays with a complete laboratory-feed outage. **c** Gaussian measurement noise (in units of each variable's SD). **d** Training-set size (share of source training stays); **e** GB-native cross-site AUROC by training-set size and direction.

![Fig. 12](../figures/fig12_error_analysis.png)

**Fig. 12** Error analysis. **a** N1 A→B AUROC by hours since ICU admission. **b** N1 A→B AUROC by tercile of stay-level laboratory measurement density in the target hospital. **c** C series: per-unit AUROC difference GB-MRM − GB-native, sorted. **d** C series: mean AUROC difference to GB-native per scenario for GB-MRM and GB-MCAR.

## A3. Cluster-level and duplicate-row sensitivity, and the N1 loss decomposition (stage 1, post hoc)

**Cluster-level sensitivity (post hoc).** The units of N2, N3 and C are not independent: pairs share a source site or station, and the seven scenarios of C share a dataset. When the dataset (C), the source station (N3) or the source site (N2) is resampled as a cluster instead (Table 30), GB-MRM remains ahead of GB-native in C in 12 of 12 datasets (+0.0484 [95% CI +0.0361, +0.0599]). It is, however, no longer distinguishable from GB-impute (+0.0107 [95% CI −0.0001, +0.0213]) or GB-MCAR (−0.0039 [95% CI −0.0078, +0.0003]), so the statement that GB-MRM beats eight of nine baselines holds for the unit-level tests but not for the dataset-level analysis. In N3, GB-MRM is below GB-native in all but 1 of 12 source-station clusters (−0.0006 [95% CI −0.0008, −0.0004]). With four source sites the N2 intervals are wide (GB-MRM − GB-MCAR: −0.0233 [95% CI −0.0534, +0.0003]) and we draw no conclusion from them.

![Fig. 13](../figures/fig11_mtrs_vs_degradation.png)

**Fig. 13** MTRS against realised cross-site AUROC loss for GB-native (**a**) and GB-MRM (**b**); one point per unit (N2 site pairs, N3 station pairs, C dataset × scenario) and the two N1 directions. The points at MTRS ≈ 0 with a large realised loss are the label-informative scenarios of C, where the target is observed more often than the source and the association between presence and outcome changes; a rate-matched transplant cannot reproduce such a shift.

**Table 15** Natural shift in N1: realised cross-site AUROC loss and the part reproduced by the rate-matched mask transplant (MTRS), mean over five seeds.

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

## A4. Stage-2 stress-test values

**Table 16** Stage 2: mean MTRS (rate-matched transplant, label-free), ARS (association removal, source labels) and realised cross-site degradation per method, for the natural testbeds and for C with and without the informative-presence scenarios. ABM lowers ARS by design.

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

## A5. Stage-3 details

**Table 17** Stage 3 (A15): held-out replication on nine OpenML tasks, mean cross-site AUROC of GB-native and the paired differences GB-ABM − GB-MCAR and GB-ABM − GB-native per scenario (percentile bootstrap over the datasets; ARS of GB-native for reference).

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

**Table 18** Stage 3: how well each source-only score separates units with an injected presence–label association from units without one (detection AUROC, intervals resample datasets), and the share of units flagged by the fixed rule score > 0.02.

| Score | Detection AUROC (development) | Detection AUROC (held-out) | Absent units flagged (> 0.02), development | Absent units flagged (> 0.02), held-out | Present units flagged, development / held-out |
|---|---|---|---|---|---|
| MTRS (rate-matched transplant) | 0.147 [0.093, 0.224] | 0.273 [0.228, 0.319] | 0.42 [0.33, 0.49] | 0.41 [0.33, 0.48] | 0.00 / 0.00 |
| ARS (raw, A11) | 0.973 [0.964, 0.989] | 0.997 [0.991, 1.000] | 0.19 [0.04, 0.38] | 0.00 [0.00, 0.00] | 0.94 / 0.86 |
| ARS excess (permutation null, A14) | 0.976 [0.966, 0.991] | 0.997 [0.989, 1.000] |  |  |  |
| ARS^val (validation table, A16) | 0.986 [0.975, 0.996] | 1.000 [1.000, 1.000] | 0.01 [0.00, 0.04] | 0.00 [0.00, 0.00] | 0.92 / 0.86 |
| E = max(MTRS, ARS) | 0.892 [0.869, 0.917] | 0.903 [0.869, 0.935] | 0.57 [0.42, 0.72] | 0.41 [0.33, 0.48] | 0.94 / 0.86 |
| max(MTRS, ARS excess) | 0.891 [0.866, 0.917] | 0.902 [0.867, 0.934] |  |  |  |
| max(MTRS, ARS^val) | 0.889 [0.866, 0.909] | 0.903 [0.867, 0.933] | 0.43 [0.35, 0.50] | 0.41 [0.33, 0.48] | 0.92 / 0.86 |

**Table 19** Stage 3 (descriptive): sensitivity of the flagging rule "score > threshold" to the threshold; units are dataset × scenario; intervals resample datasets.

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

**Table 20** Stage 3: association exposure of GB-native on the natural testbeds; the permutation test of A14 treats rows as independent, which they are not in N1 and N3.

| Testbed | Loss | MTRS | ARS (raw) | Null mean (A14) | ARS excess (A14) | ARS_rev | ARS^val | Fits with p < 0.05 |
|---|---|---|---|---|---|---|---|---|
| N1 sepsis A↔B (2 directions) | 0.060 | 0.007 | 0.008 | 0.000 | 0.008 | −0.004 | 0.009 | 1.00 |
| N2 heart disease (12 pairs) | 0.056 | 0.066 | 0.086 | 0.011 | 0.075 | −0.015 | 0.107 | 0.55 |
| N3 air quality (132 pairs) | 0.008 | 0.000 | 0.000 | 0.000 | 0.000 | −0.000 | 0.000 | 0.35 |

**Table 21** Stage 3 (exploratory): diagnose-then-treat policy, GB-ABM only when the gate exceeds 0.02, mean cross-site AUROC over units.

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

## A6. Further tables and figures

**Table 22** Main results for every method and testbed: mean ± SD over units of the seed-averaged metric (units: N1 = 2 directions, N2 = 12 site pairs, N3 = 132 station pairs, C = dataset × scenario).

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

**Table 23** Paired comparisons of GB-MRM with each baseline (mean difference of cross-site AUROC over units, bootstrap interval, two-sided Wilcoxon p with Holm adjustment over nine baselines, rank-biserial correlation and win rate).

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

**Table 24** N1: paired stay-level cluster bootstrap of the cross-site AUROC difference GB-MRM − baseline (resampling the stays of the target hospital; mean over five seeds; 500 resamples per seed).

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

**Table 25** C series: mean cross-site AUROC per injected scenario (mean over the 12 datasets and seeds). SC0 = no shift; SC1a/SC1b = missing-rate increase (10% to 40% / 70%); SC2 = MCAR to MAR; SC3 = label-informative presence lost at deployment; SC4 = association between presence and label reversed; SC5 = block outage.

| Scenario | LR-imp | MLP-imp | XGB-native | CatBoost-native | GB-native | GB-presence | GB-impute | GB-MCAR | GB-IW | GB-MRM |
|---|---|---|---|---|---|---|---|---|---|---|
| SC0 | 0.7609 | 0.7680 | 0.8214 | 0.8211 | 0.8244 | 0.8252 | 0.8235 | 0.8257 | 0.8228 | 0.8266 |
| SC1a | 0.7121 | 0.7085 | 0.8016 | 0.8042 | 0.7999 | 0.7984 | 0.8094 | 0.8138 | 0.7907 | 0.8117 |
| SC1b | 0.6359 | 0.6240 | 0.7173 | 0.7263 | 0.7146 | 0.7131 | 0.7232 | 0.7474 | 0.7055 | 0.7463 |
| SC2 | 0.7696 | 0.7747 | 0.8243 | 0.8213 | 0.8287 | 0.8251 | 0.8283 | 0.8307 | 0.8223 | 0.8246 |
| SC3 | 0.6167 | 0.6461 | 0.7336 | 0.7108 | 0.7397 | 0.6122 | 0.7719 | 0.7898 | 0.7536 | 0.7867 |
| SC4 | 0.0478 | 0.0680 | 0.1984 | 0.1619 | 0.2036 | 0.0613 | 0.4177 | 0.4664 | 0.2172 | 0.4496 |
| SC5 | 0.7916 | 0.8061 | 0.8362 | 0.8390 | 0.8370 | 0.8380 | 0.8375 | 0.8405 | 0.8246 | 0.8413 |

![Fig. 14](../figures/fig04_degradation.png)

**Fig. 14** Realised AUROC loss (in-site minus cross-site; mean ± SD over units) per testbed and method.

![Fig. 15](../figures/fig05_n1_roc_pr.png)

**Fig. 15** ROC and precision–recall curves of the focal methods on N1 (first seed, 11, shown).

![Fig. 16](../figures/fig06_n1_calibration.png)

**Fig. 16** Calibration on N1 (reliability curves of the focal methods).

![Fig. 17](../figures/fig10_critical_difference.png)

**Fig. 17** Mean ranks of the ten methods over units with the Nemenyi critical difference (lower rank = better).

![Fig. 18](../figures/fig09_efficiency.png)

**Fig. 18** Training time and inference latency per method (N1, mean over runs; log scale).

**Table 26** Training time, inference latency and model size.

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

**Table 27** MTRS versus realised cross-site AUROC loss (Spearman correlation across units, percentile-bootstrap interval). C:SCx rows are the secondary per-scenario analyses; "pooled-without-SC3-SC4" is post hoc.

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

**Table 28** N1 robustness: cross-site AUROC (mean over seeds and both directions) under additional deployment-time perturbation of the target hospital.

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

**Table 29** N1: cross-site AUROC versus fraction of source training stays (mean over seeds and both directions).

| train_fraction | GB-MCAR | GB-MRM | GB-native | GB-presence |
|---|---|---|---|---|
| 0.05 | 0.7140 | 0.7112 | 0.7200 | 0.7173 |
| 0.1 | 0.7298 | 0.7256 | 0.7272 | 0.7341 |
| 0.25 | 0.7502 | 0.7500 | 0.7500 | 0.7565 |
| 0.5 | 0.7559 | 0.7471 | 0.7560 | 0.7614 |

**Table 30** Cluster-level sensitivity analysis (post hoc): resampling unit = source site (N2), source station (N3) or dataset (C). The Holm-adjusted p value is from a Wilcoxon test on the cluster means (not computed with fewer than eight clusters).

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

**Table 31** Post hoc (A10): early stopping on a masked validation set for the i.i.d. tabular testbeds. Δ is the paired difference to the same recipe with early stopping on the unmasked validation split (mean over units); p values are unadjusted Wilcoxon tests and exploratory.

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

**Table 32** Tuned-baseline check: 12-configuration random search per method, configuration chosen on source-validation AUROC only.

| Testbed | Units | GB-native (tuned) | GB-MCAR (tuned) | GB-MRM (tuned) | Δ MRM − native | Wilcoxon p |
|---|---|---|---|---|---|---|
| C | 28 | 0.7368 | 0.7891 | 0.7841 | +0.0473 | <0.001 |
| N2 | 12 | 0.7125 | 0.7315 | 0.7239 | +0.0114 | 0.339 |
| N3 | 12 | 0.8990 | 0.8984 | 0.8983 | −0.0007 | 0.016 |

**Table 33** Ablations of the MRM design (mean cross-site AUROC over units; Holm-adjusted Wilcoxon p versus full GB-MRM; N1 has two units so no test is reported).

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

## A7. Stage 1: mechanism-randomised masking and the mask-transplant stress test (H1–H3)

Stage 1 tested the two proposals that preceded the present work. Both are described in the Methods of the code package and below; neither was supported. All numbers are generated from the result files of the full runs.

**Table 34** Stage 1: pre-registered hypotheses H1–H3 and their machine-evaluated verdicts. "Contradicted" means that GB-MRM was significantly *worse* than at least one baseline; "not supported" that the criterion was not met without such a contradiction.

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

![Fig. 19](../figures/fig01_workflow.png)

**Fig. 19** Workflow of the study. **a** Mechanism-randomised masking (MRM): raw measurement events of the source site are masked by randomly drawn mechanisms and features are rebuilt before one tree ensemble is trained on the stacked copies. **b** Mask-transplant stress test (MTRS): source validation cells are dropped so that per-variable observation rates match the unlabelled target, and the frozen model is re-scored.

### natural between-hospital shift in sepsis prediction (N1)

Averaged over five seeds, the cross-site AUROC of GB-MRM is 0.768 (A→B) and 0.750 (B→A). Gradient-boosted trees with native handling or with the presence block score higher (GB-native 0.775 and 0.755; GB-presence 0.781 and 0.757), whereas logistic regression (0.700 and 0.711) and the MLP (0.644 and 0.707) are clearly lower (Fig. 20a–c; Table 22). The paired stay-level bootstrap (Table 24) puts GB-MRM significantly below GB-native by −0.0070 [95% CI −0.0103, −0.0043] in A→B and −0.0041 [95% CI −0.0059, −0.0024] in B→A, and below the presence variant in both directions (A→B −0.0132 [95% CI −0.0163, −0.0099]; B→A −0.0068 [95% CI −0.0092, −0.0045]). Against MCAR-only masking the difference is −0.0017 [95% CI −0.0039, +0.0004] in A→B (bootstrap p = 0.112) and −0.0031 [95% CI −0.0049, −0.0013] in B→A (p = 0.004). GB-MRM is significantly better than the two non-tree models, than importance weighting with unlabelled target data (GB-IW) in A→B and than median imputation (GB-impute) in B→A; it is statistically indistinguishable from GB-impute in A→B. The in-site cost of masking is negligible (+0.0012 AUROC versus GB-native). H1 is therefore contradicted on N1 in both directions. In both directions the presence variant scores highest, the native-handling variants come next and the two masked variants (GB-MCAR, GB-MRM) score below them, so the natural shift did not reward robustness-oriented training. These N1 intervals condition on the two hospital systems: they quantify sampling variability of the stays within the target hospital, not variability across hospital systems (see Limitations).

### heart disease (N2) and the low-shift control (N3)

On the twelve ordered site pairs of N2 no paired comparison survives Holm correction; the smallest adjusted p is 0.062 (MLP-imp, which GB-MRM beats by +0.138 AUROC; Fig. 20d). Mean cross-site AUROC is 0.719 for GB-MRM, 0.743 for MCAR-only masking, 0.746 for CatBoost and 0.701 for GB-native. The sites have 123–303 patients and the unit-level SDs are about 0.1, so twelve units give little power. The in-site cost of masking is not negligible: the median in-site AUROC change versus GB-native is −0.0211, which violates the pre-registered limit of −0.005. H1 is not supported on N2.

N3 behaves as the control it was designed to be: observation rates differ by at most a few percentage points between stations, so there is almost no measurement shift to defend against (mean observation rate 96.6–99.1%). The tree-based methods lie within about 0.002 AUROC of each other (GB-native 0.897, GB-MRM 0.897; Table 22). GB-MRM is nominally below GB-native by −0.0006 [95% CI −0.0007, −0.0004] (Holm p <0.001), which is detectable with 132 units but of no practical size. Masking neither helps nor meaningfully harms when there is no shift to defend against.

### injected shift in twelve public tasks (C)

When missingness shift is injected into fully observed tables, training on masked copies matters. Averaged over the 84 dataset × scenario units, GB-MRM reaches a cross-site AUROC of 0.755 versus 0.707 for GB-native (+0.0484 [95% CI +0.0295, +0.0703]; GB-MRM is better in 83% of the units; Holm p <0.001), and it is significantly better than eight of the nine baselines (Fig. 20f). The exception is MCAR-only masking, which is nominally better than GB-MRM (−0.0039 [95% CI −0.0082, +0.0002] for GB-MRM − GB-MCAR; the interval of the mean difference includes zero, the Wilcoxon test gives Holm p 0.024), so H1 is contradicted on C by a very small margin. A post hoc split by duplicate-heavy datasets (Appendix) shows that the nominal disadvantage against MCAR-only masking is carried by the five datasets in which at least 5% of the test rows have an exact duplicate in the training split. The gain is concentrated in particular scenarios (Table 25, Fig. 12d). Under a large rate increase (SC1b, 10% → 70% MCAR) GB-MRM scores 0.746 against 0.715 for GB-native; when label-informative presence is lost at deployment (SC3) it scores 0.787 against 0.740; and when the association between presence and outcome is reversed (SC4) GB-native falls to 0.204, far below chance, while GB-MRM reaches 0.450 (GB-presence: 0.061). Where the deployment shift is a switch from MCAR to MAR (SC2) or a block outage of a fifth of the columns (SC5), GB-MRM and GB-MCAR differ from GB-native by less than 0.01 AUROC. In every scenario GB-MCAR is within 0.02 AUROC of GB-MRM or better: SC3 −0.0031, SC4 −0.0168 (GB-MRM − GB-MCAR). H3, which required MRM to beat MCAR-only masking on SC3 and SC4, is therefore not supported (Δ = −0.0031 and −0.0168; Holm p = 0.18 and 0.53; twelve datasets per scenario). The in-site cost of masking in C is negligible (median −0.0012).

A post hoc cluster-level re-analysis (Appendix) shows that the advantage over GB-native holds in every dataset (12 of 12), whereas the advantages over GB-impute and GB-MCAR are not distinguishable from zero at the dataset level, so "better than eight of nine baselines" is a statement about units, not about datasets.

![Fig. 20](../figures/fig03_main_results.png)

**Fig. 20** Cross-site AUROC under natural and injected shift. **a**, **b** N1 sepsis, mean (large symbol) and individual seeds (small symbols) per method; one common order in both panels. **c** Paired stay-level bootstrap difference GB-MRM − baseline (95% interval; seeds averaged). **d–f** Paired differences GB-MRM − baseline (mean over units with 95% percentile-bootstrap interval; Holm-adjusted Wilcoxon p in the labels) on N2 (12 pairs), N3 (132 pairs) and C (84 dataset × scenario units). Positive values favour GB-MRM.

### does MTRS predict the realised loss? (H2)

Pooled over N2, N3 and C, the Spearman correlation between a model's MTRS and its realised cross-site AUROC loss is ρ = 0.05 (95% CI −0.10 to 0.21, n = 228) for GB-native, far from the pre-registered requirement of a lower limit above 0.2; H2 is not supported. The scatter plot (Fig. 4a) shows why. Where the injected shift is a change of observation *rates* the diagnostic is accurate: in SC1b the mean MTRS (0.128) equals the mean realised loss (0.128) and ρ = 0.85 (95% CI 0.36 to 1.00). In the two label-informative scenarios the target is observed *more* often than the source (less missingness at deployment) while the association between presence and outcome is lost (SC3) or reversed (SC4). MTRS only simulates additional missingness, so it removes nothing, and it is essentially zero (SC3 0.000, SC4 0.000) although the realised loss is large (SC3 0.243, SC4 0.782). A rate-matched transplant cannot see an association shift, or a target that is observed more often than the source, by construction. *Post hoc*, leaving out these two scenarios raises the pooled correlation to ρ = 0.26 (95% CI 0.09 to 0.41, n = 204): positive and distinguishable from zero, but still weak and below the pre-registered bar.

On the natural shift of N1 the rate component explains only part of the loss (Appendix): 32% in A→B and 4% in B→A for GB-native. For GB-native the transplant reproduces 0.0108 of a realised loss of 0.0340 AUROC in A→B and 0.0035 of 0.0857 in B→A. Most of the loss between the two hospital systems therefore comes from something other than the marginal change of measurement rates (in B→A almost all of it); case mix, the timing of measurements or the clinical processes behind them are candidates that we did not test. Masked training lowers the rate component slightly in A→B (MTRS 0.0080 for GB-MRM, 0.0073 for GB-MCAR versus 0.0108 for GB-native), but this does not translate into a better cross-site AUROC.

## A8. Statistical analysis and pre-registered criteria of stages 1 to 3 (H1–H10)

The analysis was specified before any result was seen (Supplementary, PREREGISTRATION.md); the dated amendments are listed there and summarised under Deviations, and those that post-date some results are flagged as such (A5, A8, A9, A10, A11, A12, A13, A14, A15, A16). The unit of inference for cross-method tests is a site pair (N2, N3) or a dataset × scenario (C), averaged over the 5 seeds (11, 23, 37, 41, 59). For each baseline we compute the paired difference in cross-site AUROC (GB-MRM minus baseline), a two-sided Wilcoxon signed-rank test [52], Holm correction over the nine baselines [53], the rank-biserial correlation, and a percentile-bootstrap CI of the mean difference (2,000 resamples of units). Friedman tests with Nemenyi critical differences summarise average ranks [63]. N1 has two units, so the comparison there is a paired stay-level cluster bootstrap of the AUROC difference on the target hospital (500 resamples, cluster = ICU stay, averaged over seeds), complemented by seed-level spread. RQ2 uses the Spearman correlation between MTRS and the realised AUROC loss with a percentile-bootstrap CI. Three post hoc sensitivity analyses, added after the main results were known (Supplementary, PREREGISTRATION.md A9–A10), are labelled as such wherever they appear: a cluster-level re-analysis in which the source site, source station or dataset replaces the pair or dataset × scenario unit as the resampling unit; a split of C by the fraction of test rows that have an exact duplicate in the training split; and early stopping on a masked validation set. The pre-registered success criteria were: **H1**, GB-MRM beats every baseline with Holm-adjusted p < 0.05 and a median in-site loss versus GB-native ≤ 0.005 AUROC; **H2**, the lower bound of the 95% CI of the Spearman correlation exceeds 0.2; **H3**, GB-MRM exceeds GB-MCAR on the label-informative scenarios SC3 and SC4. Stage 2 was specified after all stage-1 verdicts were known (A11). Its three criteria were: **H4**, the Spearman correlation between the combined exposure E = max(MTRS, ARS) and the realised AUROC loss of GB-native has a lower 95% CI bound above 0.2 on the pooled units *and* above 0 within the label-informative scenarios SC3 and SC4 (units from N2, N3 and C; percentile bootstrap, 2,000 resamples); **H5**, GB-ABM exceeds GB-MCAR on SC3 and on SC4 (paired Wilcoxon signed-rank test over the 12 datasets, Holm over the two scenarios); **H6**, GB-ABM is non-inferior to GB-native with margin 0.005 AUROC, in three families that must all hold: N1 (stay-level cluster bootstrap, each direction), N2 (resampling the source sites) and the five C scenarios without an informative-presence shift (resampling the datasets). The dose–response sweep (A12) and the shape scenarios with a negative control (A13) are descriptive and have no verdict; a cluster-level re-analysis of H4 (resampling N2 source sites, N3 source stations and C datasets) was added after the H4 result was known and is labelled post hoc. Stage 3 was specified after every stage-2 result was known and was evaluated on nine held-out tasks (117 seed-averaged dataset × scenario units, of which 63 carry an injected presence–label association: SC3, SC4, SW1, SW2, SW4, SP3, CV3, and 54 do not: SC0, SC1a, SC1b, SC2, SC5, NC3). The detection AUROC of a score is the AUROC with which it separates the two kinds of unit; intervals resample the nine datasets as clusters (2,000 resamples). **H7** replicates H5 on the held-out tasks (GB-ABM − GB-MCAR on SC3 and SC4, exact paired Wilcoxon test, Holm over two). **H8**: the detection AUROC of ARS excess has a lower 95% bound above 0.8, its paired improvement over MTRS has a lower bound above 0, *and* the share of association-free GB-native fits for which the permutation test rejects (p < 0.05) has an upper bound of at most 0.15. **H9**: GB-ABM is non-inferior to GB-native (margin 0.005 AUROC, lower bound of the mean over the six association-free scenarios, datasets as clusters). **H10** (written after the development results of A14 were known, before the held-out ARS^val^ values were computed): the detection AUROC of ARS^val^ has a lower bound above 0.8, its improvement over MTRS a lower bound above 0, and the fixed rule ARS^val^ > 0.02 flags at most 15% of the association-free units (upper bound). The follow-up methods were re-fitted rather than reused, and the stage-1 numbers of the shared methods were reproduced exactly (maximum absolute deviation 0 for cross-site AUROC, in-site AUROC, MTRS and degradation on all four testbeds), which is the determinism check of A11.

## A9. How many rows does the habit screen need? (post hoc, review round 18)

The held-out sensitivity of the screen (1.000) comes from large injected gaps (0.3; 0.15 in the weak scenario) and tables of thousands of rows. To show what the screen needs, we simulated the screen alone, without any model (`code/experiments/screen_power.py`): three source sites, 20 variables, half with a stable gap of 0.3 at every site and half habits with the stated gap and both signs among the sites, 100 replications per cell (Table 35). With a positive share of 30% the screen finds habits of gap 0.15 from about 400 rows per site and of gap 0.10 from about 1,000; with a positive share of 5% the same detection needs about 1,000 and 3,000 rows per site. Habits of gap 0.05 are found reliably only with 3,000 rows per site and a positive share of 30%. When there is no habit, 0.2–0.5% of the variables are flagged. Among the stable variables the false-flag share is about 1–3% in cells where habits are detectable. A screen that flags nothing is therefore not evidence of absence in small or rare-outcome source data; this matters for N2, whose source sites have 123–303 patients and few positives per class, and it is one reason why the natural N2 result is inconclusive.

**Table 35** Power of the habit screen by simulation (sensitivity: share of habit variables flagged; no model is fitted). Three source sites, 20 variables, half stable at gap 0.3 and half habits with the stated gap; 100 replications per cell; the last column is the share of variables flagged when no habit exists.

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

## Declarations



## Funding

No specific funding was received for this work. [The submitting author must confirm this statement before submission.]

## Competing interests

[To be completed by the submitting author. The drafting process involved no commercial parties.]

## Ethics approval and consent to participate

Not applicable. Only publicly available, de-identified datasets were analysed (PhysioNet/Computing in Cardiology Challenge 2019, UCI Machine Learning Repository, OpenML); no new data were collected and no individual-level data are redistributed with this work.

## Data availability

All datasets are public. PhysioNet/Computing in Cardiology Challenge 2019 training data (Creative Commons Attribution 4.0 licence): https://doi.org/10.13026/v64v-d857 [3, 54]. UCI Heart Disease and UCI Beijing Multi-Site Air Quality: UCI Machine Learning Repository [55, 56]. The OpenML tasks used are listed with their identifiers in Supplementary Table S1 [57]. All result files (per-seed, per-method metrics) and the dataset-selection audit are included in the code package.

## Code availability

The complete code, configuration, pre-registration (with dated amendments), unit tests, raw result tables and scripts that regenerate every number, table and figure in this paper accompany the submission (`run_all.py --mode quick` verifies the pipeline in minutes; `--mode full` reproduces the study on four CPU cores). The package will be deposited in a public repository with a persistent identifier on acceptance. [The submitting author chooses the repository and licence.]

## Author contributions

[To be completed by the submitting author.]

## Use of AI tools

This study was designed, programmed, executed and drafted by an autonomous AI research agent (a large language model-based coding agent) working in a sandboxed computing environment under the instruction of the submitting author. [The submitting author must name the tool and version in the form the journal requires.] This includes literature search, selection of the research question, writing of the pre-registration and its nineteen amendments (including the second, third and fourth stages of the study, which were designed after the preceding stages' results were known), code, statistical analysis, figures and the text of this paper. All numbers in the paper are generated by the released code from the released result files. The AI agent cannot take responsibility or authorship; the submitting author is responsible for the content and must verify it independently before submission. Journal policy on the disclosure of AI use should be checked at submission and the statement adapted accordingly.

# References

1. Agniel D, Kohane IS, Weber GM (2018) Biases in electronic health record data due to processes within the healthcare system: retrospective observational study. BMJ:k1479. https://doi.org/10.1136/bmj.k1479
2. Sisk R, Lin L, Sperrin M, et al. (2020) Informative presence and observation in routine health data: A review of methodology for clinical risk prediction. Journal of the American Medical Informatics Association 28(1):155-166. https://doi.org/10.1093/jamia/ocaa242
3. Reyna M, Shashikumar SP, Moody B, et al. (2019) Early Prediction of Sepsis from Clinical Data: The PhysioNet/Computing in Cardiology Challenge 2019. Computing in Cardiology Conference (CinC) 45. https://doi.org/10.22489/cinc.2019.412
4. Rockenschaub P, Xian Z, Zamanian A, et al. (2024) Robust prediction under missingness shifts. arXiv:2406.16484
5. Pike BT (2026) Physiological Trajectories and Observation Patterns in ICU Mortality Prediction: Transportability Under Changing Measurement Conditions. arXiv:2610.42126
6. Josse J, Chen JM, Prost N, Scornet E, Varoquaux G (2019) On the consistency of supervised learning with missing values. arXiv:1902.06931
7. Le Morvan M, Josse J, Scornet E, Varoquaux G (2021) What's a good imputation to predict with missing values? arXiv:2106.00311
8. Zhou H, Balakrishnan S, Lipton ZC (2022) Domain Adaptation under Missingness Shift. arXiv:2211.02093
9. Stokes T, Do H, Blecker S, Chunara R (2025) Domain Adaptation Under MNAR Missingness. arXiv:2504.00322
10. Globerson A, Roweis S (2006) Nightmare at test time: robust learning by feature deletion. Proceedings of the 23rd international conference on Machine learning  - ICML '06:353-360. https://doi.org/10.1145/1143844.1143889
11. Srivastava N, Hinton GE, Krizhevsky A, Sutskever I, Salakhutdinov R (2014) Dropout: a simple way to prevent neural networks from overfitting. Journal of Machine Learning Research 15(1):1929-1958
12. Jang S, Eun J, Yi H, Choi C (2026) When Does Train-Time Masking Help? A Leakage-Controlled Robustness Audit of Tabular Classifiers Under Feature Missingness. IEEE Access 14:84378-84398. https://doi.org/10.1109/ACCESS.2026.3695538
13. Van Ness M, Bosschieter TM, Halpin-Gregorio R, Udell M (2023) The Missing Indicator Method: From Low to High Dimensions. arXiv:2211.09259
14. Lee J, Kang M, Kim D (2025) MIRRAMS: Learning Robust Tabular Models under Unseen Missingness Shifts. arXiv:2507.08280
15. RUBIN DB (1976) Inference and missing data. Biometrika 63(3):581-592. https://doi.org/10.1093/biomet/63.3.581
16. Perez-Lebel A, Varoquaux G, Le Morvan M, Josse J, Poline J (2022) Benchmarking missing-values approaches for predictive models on health databases. GigaScience 11. https://doi.org/10.1093/gigascience/giac013
17. Sperrin M, Martin GP, Sisk R, Peek N (2020) Missing data should be handled differently for prediction than for description or causal explanation. Journal of Clinical Epidemiology 125:183-187. https://doi.org/10.1016/j.jclinepi.2020.03.028
18. Chen T, Guestrin C (2016) XGBoost: a scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining:785-794. https://doi.org/10.1145/2939672.2939785
19. Ke G, Meng Q, Finley T, et al. (2017) LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Advances in Neural Information Processing Systems 30
20. Prokhorenkova L, Gusev G, Vorobev A, Dorogush AV, Gulin A (2017) CatBoost: unbiased boosting with categorical features. arXiv:1706.09516
21. Friedman JH (2001) Greedy function approximation: A gradient boosting machine. The Annals of Statistics 29(5):1189-1232. https://doi.org/10.1214/aos/1013203451
22. Twala BETH, Jones MC, Hand DJ (2008) Good methods for coping with missing data in decision trees. Pattern Recognition Letters 29(7):950-956. https://doi.org/10.1016/j.patrec.2008.01.010
23. Mattei P, Frellsen J (2018) MIWAE: Deep Generative Modelling and Imputation of Incomplete Data. arXiv:1812.02633
24. Ipsen NB, Mattei P, Frellsen J (2020) not-MIWAE: Deep Generative Modelling with Missing not at Random Data. arXiv:2006.12871
25. Le Morvan M, Josse J, Moreau T, Scornet E, Varoquaux G (2020) NeuMiss networks: differentiable programming for supervised learning with missing values. arXiv:2007.01627
26. Che Z, Purushotham S, Cho K, Sontag D, Liu Y (2018) Recurrent Neural Networks for Multivariate Time Series with Missing Values. Scientific Reports 8(1). https://doi.org/10.1038/s41598-018-24271-9
27. Stekhoven DJ, Bühlmann P (2011) MissForest—non-parametric missing value imputation for mixed-type data. Bioinformatics 28(1):112-118. https://doi.org/10.1093/bioinformatics/btr597
28. Jarrett D, Cebere B, Liu T, Curth A, van der Schaar M (2022) HyperImpute: Generalized Iterative Imputation with Automatic Model Selection. arXiv:2206.07769
29. van Buuren S, Groothuis‐Oudshoorn CGM (2011) mice: multivariate imputation by chained equations in R. Journal of Statistical Software 45(3). https://doi.org/10.18637/jss.v045.i03
30. Mitra R, McGough SF, Chakraborti T, et al. (2023) Learning from data with structured missingness. Nature Machine Intelligence 5(1):13-23. https://doi.org/10.1038/s42256-022-00596-z
31. Wong A, Otles E, Donnelly JP, et al. (2021) External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients. JAMA Internal Medicine 181(8):1065. https://doi.org/10.1001/jamainternmed.2021.2626
32. Futoma J, Simons M, Panch T, Doshi-Velez F, Celi LA (2020) The myth of generalisability in clinical research and machine learning in health care. The Lancet Digital Health 2(9):e489-e492. https://doi.org/10.1016/s2589-7500(20)30186-2
33. Finlayson SG, Subbaswamy A, Singh K, et al. (2021) The Clinician and Dataset Shift in Artificial Intelligence. New England Journal of Medicine 385(3):283-286. https://doi.org/10.1056/nejmc2104626
34. Ouyang L, Key A (2021) Maximum Mean Discrepancy for Generalization in the Presence of Distribution and Missingness Shift. arXiv:2111.10344
35. Tsvetanova A, Sperrin M, Jenkins DA, et al. (2025) Compatibility of Missing Data Handling Methods across the Stages of Producing Clinical Prediction Models. arXiv:2504.06799
36. Delord M (2026) Non-Invariance in Nested Prediction Models under Selective Predictor Availability. arXiv:2609.02836
37. You L, Ou D, Shi H, Dai S (2026) Missingness-Aware Conformal Prediction Under Cross-Hospital Distribution Shift. arXiv:2609.30781
38. Shimodaira H (2000) Improving predictive inference under covariate shift by weighting the log-likelihood function. Journal of Statistical Planning and Inference 90(2):227-244. https://doi.org/10.1016/s0378-3758(00)00115-4
39. Moreno-Torres JG, Raeder T, Alaiz-Rodríguez R, Chawla NV, Herrera F (2012) A unifying view on dataset shift in classification. Pattern Recognition 45(1):521-530. https://doi.org/10.1016/j.patcog.2011.06.019
40. Gama J, Žliobaitė I, Bifet A, Pechenizkiy M, Bouchachia A (2014) A survey on concept drift adaptation. ACM Computing Surveys 46(4):1-37. https://doi.org/10.1145/2523813
41. Stempfle L, Matsson A, Mwai N, Johansson FD (2025) Prediction Models That Learn to Avoid Missing Values. arXiv:2505.03393
42. Grinsztajn L, Oyallon E, Varoquaux G (2022) Why do tree-based models still outperform deep learning on tabular data? arXiv:2207.08815
43. Shwartz-Ziv R, Armon A (2022) Tabular data: Deep learning is not all you need. Information Fusion 81:84-90. https://doi.org/10.1016/j.inffus.2021.11.011
44. Gorishniy Y, Rubachev I, Khrulkov V, Babenko A (2021) Revisiting Deep Learning Models for Tabular Data. arXiv:2106.11959
45. Hollmann N, Müller S, Purucker L, et al. (2025) Accurate predictions on small data with a tabular foundation model. Nature 637(8045):319-326. https://doi.org/10.1038/s41586-024-08328-6
46. Gardner J, Popovic Z, Schmidt L (2023) Benchmarking Distribution Shift in Tabular Data with TableShift. arXiv:2312.07577
47. Rubachev I, Kartashev N, Gorishniy Y, Babenko A (2024) TabReD: Analyzing Pitfalls and Filling the Gaps in Tabular Deep Learning Benchmarks. arXiv:2406.19380
48. Tranchellini F, Farag Y, Jutzeler C, Meegahapola L (2026) Evaluating deep learning sepsis prediction models in ICUs under distribution shift: a multi-centre retrospective cohort study. npj Digital Medicine 9:306. https://doi.org/10.1038/s41746-026-02364-4
49. Lasko TA, Strobl EV, Stead WW (2023) Why Do Probabilistic Clinical Models Fail To Transport Between Sites? arXiv:2311.04787
50. Jeanselme V, Martin G, Sperrin M, Peek N, Tom B, Barrett J (2025) Prediction of Survival Outcomes under Clinical Presence Shift: A Joint Neural Network Architecture. arXiv:2508.05472
51. Benjamini Y, Hochberg Y (1995) Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology 57(1):289-300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
52. Wilcoxon F (1945) Individual Comparisons by Ranking Methods. Biometrics Bulletin 1(6):80. https://doi.org/10.2307/3001968
53. Holm S (1979) A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics 6:65-70
54. Goldberger AL, Amaral LAN, Glass L, et al. (2000) PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals. Circulation 101(23). https://doi.org/10.1161/01.cir.101.23.e215
55. Detrano R, Janosi A, Steinbrunn W, et al. (1989) International application of a new probability algorithm for the diagnosis of coronary artery disease. The American Journal of Cardiology 64(5):304-310. https://doi.org/10.1016/0002-9149(89)90524-9
56. Zhang S, Guo B, Dong A, He J, Xu Z, Chen SX (2017) Cautionary tales on air-quality improvement in Beijing. Proceedings of the Royal Society A: Mathematical, Physical and Engineering Sciences 473(2205):20170457. https://doi.org/10.1098/rspa.2017.0457
57. Vanschoren J, van Rijn JN, Bischl B, Torgo L (2014) OpenML: networked science in machine learning. ACM SIGKDD Explorations Newsletter 15(2):49-60. https://doi.org/10.1145/2641190.2641198
58. Bischl B, Casalicchio G, Feurer M, et al. (2017) OpenML Benchmarking Suites. arXiv:1708.03731
59. Guo C, Pleiss G, Sun Y, Weinberger KQ (2017) On Calibration of Modern Neural Networks. arXiv:1706.04599
60. Pedregosa F, Varoquaux G, Gramfort A, et al. (2012) Scikit-learn: Machine Learning in Python. arXiv:1201.0490
61. Paszke A, Gross S, Massa F, et al. (2019) PyTorch: An Imperative Style, High-Performance Deep Learning Library. arXiv:1912.01703
62. Virtanen P, Gommers R, Oliphant TE, et al. (2020) SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17(3):261-272. https://doi.org/10.1038/s41592-019-0686-2
63. Demšar J (2006) Statistical Comparisons of Classifiers over Multiple Data Sets. Journal of Machine Learning Research 7(1):1-30