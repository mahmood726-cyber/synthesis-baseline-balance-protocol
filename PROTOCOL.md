# Study 76: do randomised-trial baseline tables on ClinicalTrials.gov contain more grossly or moderately unbalanced categorical variables than chance allows?

AI-drafted protocol, 18 December 2026. Redesign of parked study 69 (sex only; 130 expected extreme tables, so "inconclusive" by power).
It is a screen of registry entries in aggregate. It cannot show misconduct, no trial is named or listed, and no result is read as
evidence about any single trial. Nothing has been published or sent.

## Question
Among randomised, parallel, two-arm interventional studies with posted results, is the number of categorical baseline variables whose
arm-by-category table is unbalanced larger than the number expected if allocation were random, and does the excess look like
transcription error, post-randomisation exclusion, or non-random allocation?

## Data and sample
Local AACT flat-file snapshot of 17 December 2026 (ClinicalTrials.gov), no network. Code: `code/build.py` (definition of eligibility).
Hash split on the registry identifier: `sha256("study76|"+id)` first 8 hex digits mod 10; buckets 0-1 = pilot (20%), 2-9 = main sample (80%).
The pilot was the only place the code and margins were developed. The main sample has not been run.

Included study: interventional; allocation RANDOMIZED; model PARALLEL; exactly two arm groups and two baseline groups (excluding "Total");
results posted. Included table: one baseline measure (title x class) reported as participant counts for both groups, at least 2 categories
with non-negative integers present in both groups, category counts not exceeding the group baseline denominator (excludes multi-select),
participant units; duplicate count tables within a trial dropped; all-zero categories dropped; table needs at least two non-empty categories.
Excluded: title/description wording of cluster randomisation or crossover; group titles naming a sex, age group, race or cohort/stratum;
tables whose variable family (sex, age, race/ethnicity, region/site) is named within 160 characters of "stratif*", "minimi*", "balanced/matched
for/by" in registry text; for other variables any such wording anywhere in the text.
Test unit: the table (2 x k, k categories). Observed value: mid-p value (probability ordering, P(prob < observed) + half P(prob = observed),
margins fixed). Expected value per table: exact null probability that mid-p < alpha, by full enumeration for k <= 3 (mid-p of every
possible table, hypergeometric weights; exact), Monte Carlo (20,000 multivariate-hypergeometric draws, fixed seed per table, same ordering
statistic) for k >= 4 or very large tables. Handling of discreteness is therefore per table, not a nominal alpha. Sensitivity: exact tables only.

## Strata (all fixed before the main run)
- **Main**: all included tables above.
- **Positive control**: same rules but allocation NON_RANDOMIZED (parallel, two arms). Expect gross and moderate excess.
- **Negative control** (subset of main): lead sponsor class INDUSTRY, masking DOUBLE/TRIPLE/QUADRUPLE, phase PHASE3, baseline N equal to
  participants started in both arms. It is the stratum with the least opportunity for exclusion or non-random allocation; it is not a guaranteed null.
- **Synthetic null** (pipeline control): each main table replaced by a draw from its own null (margins fixed), then the full pipeline. Expected ratio 1.

## Estimands (two co-primary, no pooled verdict)
1. **Gross tail rate.** delta_tail = (O - E) / T, O = tables with mid-p < 1e-4, E = sum of exact null probabilities of that event, T = tables.
   Interval: exact Poisson limits on O, widened by the trial-clustered dispersion (>= 1), E taken as known. Margin: 0.001 (1 gross table per
   1,000). "Excess" if the lower limit > 0.001; "consistent with chance" if the upper limit < 0.001; otherwise "inconclusive".
2. **Body ratio.** R_body = O / E for tables with 1e-4 <= mid-p < 0.05 (same tables, E from the exact window probabilities). Interval:
   cluster-robust (trial-level) standard error on the ratio, never narrower than Poisson. Margin M = 1.15. "Excess" if lower limit > 1.15;
   "consistent with chance" if upper limit < 1.15; otherwise "inconclusive". A ratio below 1 is reported as such (stratified or minimised
   allocation not stated in the registry text lowers it).
The verdicts are reportable only if the positive control shows an excess in both estimands and the synthetic null is consistent with chance.
If the negative control shows an excess in either, no excess in main is attributed to allocation; this is stated either way.

## Mechanism signatures (pre-specified, descriptive, no verdict, no multiplicity adjustment)
| Mechanism | Expected signature | Measured by |
|---|---|---|
| Transcription or entry error | gross tail, isolated (other tables of the trial unremarkable), same rate whether or not baseline N equals N started | tail rate; share of tail tables with every other table at mid-p >= 0.05; tail rate by baseline-N-equals-started |
| Post-randomisation exclusion | body shift, higher where baseline N differs from N started, not in the tail | ratio of R_body (N differs) to R_body (N equal) |
| Non-random allocation | excess in both tail and body, several tables in one trial extreme | positive-control profile; trials with >= 2 tables at mid-p < 0.01 versus expected under independence |
The main profile is compared with the positive-control and synthetic-null profiles; it is not decomposed by a model.
Other descriptive splits: alpha = 0.05, 0.01, 0.001, 1e-4, 1e-6; variable family; exact tables only; no stratification wording at all;
under 100 versus 100 or more participants; industry versus other lead sponsors.

## Expected precision and power (pilot/design.json; computed from expected counts only)
Main sample approx. 37,600 tables; expected tail count about 2.5 (null); expected body count about 1,660. Body margin chosen by rule:
the smallest of (1.10, 1.15, ..., 1.50) giving >= 90% probability of "consistent with chance" when the true ratio is 1 under
dispersion 2 (pessimistic, not estimated from any outcome) -> 1.15. Simulated verdict probabilities for the body (dispersion 2):
true ratio 1.0: consistent 0.99; 1.1: inconclusive 0.71; 1.2: excess 0.27; 1.3: excess 0.98; 1.5: excess 1.0.
Tail (Poisson, noise floor about 2.5 gross tables): true excess rate 0: consistent 1.00; 0.0005: consistent 0.91; 0.001: inconclusive 0.96;
0.002: excess 1.00. The tail margin was fixed as a round figure well above the null noise (about 38 tables against a null expectation of 2.5).
So the study can distinguish "no excess" from "excess >= 30% of the body" and "no gross tables" from "2 per 1,000", and cannot resolve
ratios of 1.1-1.2 or gross rates of 0.5-1.5 per 1,000.

## Design history (disclosed)
The body margin 1.15 follows from a rule applied to expected counts. An earlier single-estimand design (ratio at alpha 0.01, margin 1.3 by the
same rule) was replaced after the pilot split showed that the alpha 0.01 ratio mixed a gross tail with a body deficit. The tail/body split,
the window 1e-4 to 0.05 and the tail margin were therefore chosen after the pilot-split outcome had been seen (pilot only; the main sample
was not read). Pilot (n 9,398 tables, 4,564 trials): tail 27 observed v 0.63 expected; body 375 v 414 (0.905, 0.82-1.00); positive control tail
13 v 0.03, body 49 v 21.5 (2.28); negative control body 40 v 45.7, tail 0 v 0.08 (too small to judge); synthetic null tail 2 v 0.63, body 425 v 414.
A referee may judge the estimands pilot-informed; the main-sample margins and rules are not altered after this freeze.

## Limits
1. Only studies with posted results (about 60% of registered trials publish results; not "all trials").
2. A tail excess cannot be attributed: parsing of registry categories, arm/baseline group mismatches, sites with different mixes, entry error,
   non-random allocation recorded as randomised. No individual check of any trial is made or reported.
3. Cluster, crossover and stratification are found from registry text only; missed cases would create an excess in either estimand; unreported minimisation lowers the body ratio.
4. Tables within a trial are dependent (cluster-robust errors used); race and ethnicity tables overlap.
5. Monte Carlo expectation for k >= 4 is consistent, not exact; exact-only sensitivity reported.
6. Baseline counts are those analysed, not those randomised; the exclusion signature relies on matching baseline N to participants started.
7. The snapshot is dated; results are not an estimate for trials registered later.

## Prior work (searched 18 December 2026: web, PubMed; OSF and Google Scholar not searchable here, Embase not searched)
No registry-wide screen of categorical baseline tables was found. Nearest: Carlisle (Anaesthesia 2017; 5,087 journal trials, continuous
variables); Barnett (F1000Research 2023, doi:10.12688/f1000research.123002.2; dispersion in 2,245 PMC trials); Bolland (J Clin Epidemiol 2023,
doi:10.1016/j.jclinepi.2022.12.018; Royal Society Open Science 2025, doi:10.1098/rsos.240170; categorical baseline variables); Tausk (arXiv:2209.00131; Carlisle's method is wrong for
dichotomous variables unless discreteness is handled, which is why this protocol uses per-table mid-p and exact expected counts); Sherry et al. 2023 (PMC11512581; significance testing of baselines in ClinicalTrials.gov cancer trials, a different question).

## Run and reporting
`python code/run.py main` once, after the hashes verify (the code refuses otherwise). Aggregates only go to results/results.json.
Per-table rows stay in data/ and are never published. Any change after freezing goes into DEVIATIONS.md.
Reproduce stage 1 with extracted AACT files: `python code/run.py build --aact DIR --aact-tables DIR`.
