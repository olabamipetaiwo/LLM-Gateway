# Response to the Review

This document addresses the concerns in [review.md](review.md). It is a response draft and revision plan, not a record of completed manuscript revisions. The manuscript, analysis code, item-level predictions, segmentation masks, and run manifests were not available in this workspace. Numerical results mentioned by the reviewer therefore remain unverified. Proposed wording below should be reconciled with those materials before submission.

## Overall response

Thank you for recognizing the distinction between response sensitivity and task-relevant image dependence, the importance of answer-key provenance, and the value of same-patient longitudinal evaluation. The concerns identify three priorities: establish the alignment between displayed evidence, prompts, and proxy keys; make the statistical procedures and denominators reproducible; and narrow empirical conclusions to the models, items, and serving configurations actually evaluated.

The revised manuscript should distinguish findings supported by the existing outputs from questions requiring additional analysis. In particular, failure to detect donor tracking should not be presented as proof that a model cannot use images, and agreement with an automated key should not be presented as validated clinical interpretation.

## 1. Introduction, scope, and related work

### 1.1 Whole-slice swaps and anatomical confounding

**Response:** Whole-slice swaps change several visual properties at once. They can test association with the donor's key, but they cannot independently establish that the model reads the lesion rather than another correlated feature. A conditional label-association test does not eliminate this anatomical confounding.

**Proposed revision — Section II-b and Limitations:**

> Whole-slice substitution preserves an observed image and avoids lesion compositing, but changes anatomy, slice position, cavity appearance, and lesion features together. We interpret donor-key association as evidence at the level of the displayed image. Localized interventions would be needed to isolate lesion-specific dependence.

Discuss mask-based removal, inpainting, or lesion transplantation as complementary experiments. Such experiments need controls for editing artifacts and anatomical plausibility. Do not claim that localized experiments have been performed unless results are available.

### 1.2 Scope of the model comparison

**Response:** The evaluated suite should not stand in for all open-weight medical vision-language models. Model size, family, specialization, inference budget, and serving configuration are potential sources of variation.

**Required revision — Abstract, Introduction, Results, and Conclusion:** State the composition of the primary suite explicitly, separating the small medical model from the general-purpose models and separating primary runs from supplementary precision controls. Qualify conclusions as applying to the evaluated configurations. Describe the reference model as a positive control, without attributing the entire performance gap to proprietary versus open weights.

### 1.3 Why LUMIERE and whether other cohorts are suitable

**Response:** The manuscript needs a documented selection rationale, not a retrospective assertion that alternative cohorts are unsuitable.

**Required revision — Sections II-c and III-a/b:** Explain which requirements motivated selection: longitudinal identity links, appropriate imaging, segmentation availability, treatment timing, and expert ratings for the motivating audit. Check each requirement against the dataset documentation. Address the ADNI extension and MU-Glioma-Post separately, distinguishing suitability for the audit from suitability for downstream evaluation. The review's suggested explanations are hypotheses to verify, not established selection reasons.

If expansion is outside the study's scope, state that clearly and acknowledge the limits of a single-cohort evaluation. Describe what adaptation and independent validation would be needed to apply the pipeline elsewhere.

## 2. Answer keys and cohort construction

### 2.1 DSCR prompt–key alignment

**Response:** A prompt asking about any new enhancing lesion may not match a key that evaluates only one tracked component. This is a substantive validity concern that cannot be resolved by a wording clarification alone if the original prompts were ambiguous.

**Required work — Section III-B-c and Table I:**

1. Publish the exact prompts and representative rendered inputs used in the reported runs.
2. Audit the selected slices for multiple enhancing components and secondary measurable components. Report counts, detection rules, and limitations of mask-based auditing.
3. Identify items where an alternative lesion could change the answer under the prompt's literal wording.
4. Report a sensitivity analysis on a defensibly aligned subset, including exclusions and class balance.
5. If prompts or target markers are changed, rerun those conditions and label them as a revised evaluation. Do not apply a revised interpretation to old predictions silently.

**Proposed limitation:**

> DSCR evaluates an operational single-component proxy. Until target identity and prompt–key alignment are verified at item level, errors may reflect ambiguity in the target as well as visual or reasoning failures.

### 2.2 Unverified segmentation targets

**Response:** Automated segmentations provide reproducible proxy labels, but reproducibility does not establish clinical correctness. Agreement between segmentation pipelines would be useful evidence of robustness, not a substitute for expert validation.

**Required work — Sections III-A and III-B:** Confirm which pipeline generated the audit, slice selection, and each task key. Explain the actual selection rationale. Compare available pipelines on component selection, slice selection, measurements, and final keys. Report findings on the full cohort and the agreement subset, including changes in sample size and class composition.

Separate two sensitivity analyses: alternative keys on the original displayed images, and alternative slice selection with regenerated images. The latter requires new model predictions. If the second pipeline cannot be used, document the concrete compatibility or availability constraint.

### 2.3 Reproducible tracking, measurements, and thresholds

**Response:** The methods should specify the implemented rules without requiring readers to infer them from the repository.

**Required additions — Section III and a methods appendix:**

| Operation | Information to report from the implementation |
|---|---|
| Baseline target | Selection criterion, connected-component definition, and tie-breaking |
| Longitudinal matching | Coordinate system, distance or overlap metric, eligibility rules, and unmatched cases |
| Axial slice selection | Maximization rule, ties, and fallback when enhancement is absent |
| Diameter extraction | Geometric procedure, voxel spacing, units, and orientation |
| DSCR categories | Complete decision order and thresholds for every category, including zero baseline/nadir and abstentions |
| LIL regions | Midline and front-to-back midpoint definitions, orientation convention, and exclusion boundaries |
| Rule development | Changes made after examining expert agreement and when the rules were frozen |

Do not insert conventional clinical thresholds as if they were the implemented rules. Disclose any data-dependent rule development and distinguish that development from an independent validation.

### 2.4 Attrition, quotas, and image counts

**Response:** The reported patient and follow-up counts need a reproducible accounting of selection.

**Required addition — Section III-B-a and Table I:** Provide a flow table from the source cohort through audit eligibility, determinate follow-ups, boundary exclusions, stratum quotas, and final phase-specific cohorts. Distinguish patients from scans and follow-ups. Report the fixed quotas, seed, selection order, and overlapping exclusion criteria. Explain the missing PJRF item and all LIL exclusions from actual records rather than inferred reasons.

Report two-image and three-image DSCR counts and class distributions. These strata must match those used for donor assignment and permutation testing.

## 3. Statistical protocol

### 3.1 Constrained permutation sampling and calibration

**Response:** Satisfying assignment constraints does not establish uniform sampling or a calibrated test. The target null distribution, exchangeability assumptions, and sampling implementation require explicit justification.

**Required work — Section IV, E2, and Table VII:**

- Define the sampling unit, donor blocks, image-count strata, admissible assignments, and treatment of repeated labels and unequal block sizes.
- State how dead ends are handled, the number of draws, random seeds, test direction, treatment of ties, and Monte Carlo p-value calculation.
- Compare the sampler with exact enumeration on tractable cases. If replacing it, establish the replacement's target distribution. Rejection sampling requires a justified proposal; an MCMC sampler requires a stationary-distribution argument and convergence checks.
- Report null calibration with uncertainty and enough simulation repetitions for the precision claimed. Separate simulation repetitions from permutation draws within each test.
- Define every synthetic predictor, its class probabilities, fallback behavior, and the randomness across trials.
- Evaluate power over tracking strength and cohort size, both before and after the actual multiple-testing procedure.

Any reanalysis must report changes to p-values and conclusions. Label post hoc analyses explicitly.

### 3.2 Define donor gain and the permuted statistic

**Proposed notation, subject to implementation verification:** Let \(s_i\) and \(t_i\) be recipient \(i\)'s swapped-image and text-only predictions, and \(d_i\) its assigned donor key. Define

\[
g_i=\mathbf{1}[s_i=d_i]-\mathbf{1}[t_i=d_i],
\qquad G=\frac{100}{n}\sum_{i=1}^{n}g_i.
\]

Here \(G\) is a percentage-point difference. If the implemented test permutes this gain, its statistic is

\[
G^{(\pi)}=\frac{100}{n}\sum_{i=1}^{n}
\left(\mathbf{1}[s_i=d_i^{(\pi)}]-\mathbf{1}[t_i=d_i^{(\pi)}]\right),
\]

where \(d_i^{(\pi)}\) is generated by the specified admissible block assignment. If the implementation instead tests raw swapped-answer agreement, report that statistic separately. The two tests are not generally interchangeable.

### 3.3 Donor-paired subset and dependence

**Response:** The reduction from the full DSCR cohort to its donor-paired subset needs an explicit explanation. Donor reuse also creates potential dependence that recipient-level paired analyses may not capture.

**Required work — E2 and Tables III–V:**

- Record why each item lacked a donor and report included/excluded class counts within each image-count stratum. Do not present the review's inferred capacity explanation as confirmed.
- Specify how recipients were selected when donor capacity was insufficient.
- Compute image-versus-text answer-change rates on the full paired E1 cohort, or explicitly label and justify a separate subset analysis.
- Report donor reuse and the patient–donor assignment structure. Assess uncertainty using a method justified for that dependence structure; simple donor clustering may still miss dependence when patients appear as both recipients and donors.
- Distinguish original inference from any dependence-aware sensitivity analysis and report whether conclusions change.

### 3.4 Equivalence, power, and the AIA gate

**Response:** Small cohorts can support neither a precise equivalence conclusion nor a confident absence-of-effect claim in many configurations. Nonsignificance and equivalence must remain separate.

**Required work — E1:** State the interval method governing the operational gate, confidence level, bootstrap repetitions, and handling of sparse or degenerate pairs. Enumerate attainable paired outcomes at the actual sample sizes and show which intervals fit inside the prespecified margin. Verify the review's numerical examples using the implemented procedures rather than substituting a normal approximation.

Distinguish discordance in binary correctness from changes in answer labels: a model can change between two incorrect labels without producing a discordant correctness pair. Report both when interpreting output sensitivity. State that passing a basic sequence control does not validate DSCR answerability, while failing to clear a statistical gate does not prove complete absence of visual capability.

For Holm correction, simulate the full test family. The first-step threshold \(0.05/12\) is not the threshold applied to every ranked test.

### 3.5 E3: informative items and successful transitions

**Proposed definition, to verify against the analysis:** For model \(m\), let \(E\) be the intervention-eligible items, \(y_i^{new}\) the new rule target, and \(\hat y_{mi}^{true}\), \(\hat y_{mi}^{flip}\) the predictions before and after intervention. Define

\[
I_m=\{i\in E:\hat y_{mi}^{true}\ne y_i^{new}\},
\qquad R_m=\frac{\sum_{i\in I_m}\mathbf{1}[\hat y_{mi}^{flip}=y_i^{new}]}{|I_m|}.
\]

This measures transitions into the new target, not any answer change. Report a zero denominator as not applicable. Define eligibility separately for each intervention, and tabulate eligible items, already-matching items, informative items, successful transitions, and changes to another incorrect answer. If the existing implementation uses another definition, document it and distinguish any revised metric. Model-dependent denominators limit direct comparisons of these rates.

### 3.6 Precision and serving configuration

**Response:** Changing precision and serving engine together cannot isolate a precision effect.

**Required revision — Section IV-a:** Treat the existing comparison as a configuration sensitivity check. A stronger experiment would vary precision within a fixed serving setup while recording image processing, templates, tokenization, decoding, model revisions, and encoder settings. Matching input tensors and token IDs across engines would address input-processing differences but would not by itself remove all execution differences.

If matched runs are unavailable, retain the confounding limitation and avoid causal claims about quantization.

## 4. Results and interpretation

### 4.1 Explain the positive permutation baseline

**Response:** A constrained null need not have zero expected gain. Fixed predictions, unequal label frequencies, and assignment restrictions can produce positive expected agreement differences without donor-specific reading.

**Required revision — Worked example and Figure 2:** Show text-only, own-image, and swapped-image prediction counts on explicitly identified cohorts. Explain how those marginals interact with the admissible assignments. Verify the proposed PD-shift explanation from the predictions: low accuracy alone does not identify the predicted class distribution.

Report the observed gain, null mean, null interval, and permutation p-value together. Link the result to corrected power estimates. A failure to reject the null supports a statement about insufficient detected association under this test, not a categorical claim of no visual information use.

### 4.2 Complete the quantitative record

**Required tables — Results or Appendix:**

| Analysis | Required fields for every reported model and condition |
|---|---|
| E3 flips | Eligible, already-matching, informative, and successful-transition counts; rate and interval method |
| E4 context | True, wrong, and absent-context accuracy; paired differences and intervals |
| Stated-rule intervention | Baseline and intervention accuracy, denominators, paired differences, and intervals |
| Precision controls | AIA, LIL, and DSCR accuracy, E1 differences, E2 matches and gains, intervals, and test results |
| Reference-model DSCR | Primary-assignment permutation result, adjustment status, donor-key baseline, and any unperformed alternative assignments |

Use item-level outputs to calculate all entries. Do not reconstruct exact counts from rounded percentages. A subtraction of rounded values, such as the review's inferred baseline accuracy, can differ from the correctly rounded count-based result. Mark unrun conditions explicitly rather than leaving ambiguous blanks.

### 4.3 Model scale and reasoning budgets

**Required revision — Discussion and Limitations:** Report configured token limits, whether hidden reasoning is included, actual usage where available, and truncation counts. Explain that the comparison does not isolate visual encoding from inference budget, specialization, model capacity, or serving behavior.

An additional larger medical model could extend coverage, but it would not independently resolve every confound. If no additional model is evaluated, narrow the conclusion rather than imply broader coverage.

### 4.4 JSON recovery and scoring

**Response:** Invalid JSON and an unrecoverable answer are different events. Their effects must be reported separately by model and condition.

**Required audit — Methods and Limitations:** Tabulate total responses, valid JSON, successfully recovered answers, unrecovered responses, truncations, and final scoring treatment. Document the parser and fallback rules, including multiple or conflicting answer letters. Reconcile these counts with the run totals and check whether failures disproportionately affect text-only DSCR.

Replace the ambiguous recovery sentence with exact counts for each model. Do not state that formatting failures had no effect unless the audit supports that conclusion.

## 5. Editorial and reporting corrections

These are proposed edits; they have not been applied to a manuscript in this workspace.

| Location in review | Action |
|---|---|
| Page 2, segmentation citations | Use consistent bracketed reference numbers. |
| Page 2, image-ablation wording | Add the serial comma in “blank, shuffled, or mismatched images.” |
| Page 4, Table I | Match the typography of the sample-size header to adjacent headers. |
| Pages 5–9, reference-model identity | Check the exact requested and returned model identifiers, run date, endpoint, and effective generation settings against manifests. Do not replace the identifier based only on a presumed naming convention. |
| Page 5, donor-gain notation | Distinguish item-level differences from the reported mean in percentage points. |
| Page 5, Table II | Add a percent unit to chance values or the column header. |
| Page 6, Table III | Restore the missing interval-category symbol after confirming the intended category. |
| Page 7, association statistic | Define Cohen's kappa at first use. |
| Page 9, Tables IV–V | Use consistent own-key and donor-key headers, add the text-only donor-key baseline, and specify each denominator and paired comparison. |
| Page 9, Table VII caption | Replace the comma splice with a semicolon or separate sentences. |
| Page 10, References 12, 13, 19, and 20 | Verify and add venue, report source, DOI, preprint identifier, or stable source link as appropriate. |

## 6. Revision order and completion criteria

1. **Resolve validity and inference concerns:** audit DSCR alignment, key construction, donor assignment, parsing, and permutation implementation. Update conclusions if those checks change the evidence.
2. **Complete reproducibility and reporting:** add exact prompts, algorithm definitions, cohort accounting, model manifests, and complete result tables.
3. **Add feasible robustness analyses:** compare segmentation pipelines, assess dependence, evaluate corrected power, and run matched precision controls where available. Identify analyses requiring new images or model calls.
4. **Revise scope and presentation:** narrow generalizations, explain unresolved limitations, and apply editorial corrections.

Before submitting the response, replace each proposed action with either a verified result and manuscript location or a clear explanation of why the analysis remains unavailable and how the corresponding claim has been limited. No concern should be marked resolved solely because an experiment has been suggested.

Prioritize:

1. Resolve the DSCR prompt–key mismatch.
2. Validate the permutation procedure and segmentation-derived targets.
3. Supply missing results and clarify denominators.
4. Narrow claims about open-weight models.

**The practical verdict: promising paper, substantive fixes needed.** The official decision or reviewer recommendation score—not the length or tone of these comments—determines whether this Early Bird submission was accepted.
