# Unbalanced categorical baseline tables in randomised trials with results posted on ClinicalTrials.gov: a registry-wide screen

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** In randomised trials, baseline differences between arms arise by chance, so their distribution is known. Too many large differences can come from non-random allocation, data errors or how results are recorded. We asked whether ClinicalTrials.gov baseline tables contain more unbalanced categorical variables than chance allows. Aggregate screen; no trial is judged.

**Methods.** Randomised, parallel, two-arm interventional studies with posted results (snapshot of 17 December 2026); main sample, 80% of studies by registry-identifier hash. Each table gave a mid-p value (margins fixed) and exact null probabilities. Two co-primary estimands were fixed in a public protocol before the main run: excess of grossly unbalanced tables (mid-p below 0.0001) per 1,000 tables, margin 1; and the observed to expected ratio for moderately unbalanced tables (0.0001 to below 0.05), margin 1.15. Controls: non-randomised studies, an industry phase 3 masked subset, a synthetic null. The gross and moderate split, its window and the tail margin were set after the pilot split (20% of studies) had been seen.

**Results.** There were 39,339 tables from 18,846 trials. Gross imbalance was found in 135 tables (116 trials) against 2.65 expected: an excess of 3.4 per 1,000 tables (95% interval 2.7 to 4.1), above the margin. Moderate imbalance was not in excess: 1595 against 1725 expected, ratio 0.92 (0.88 to 0.97). Non-randomised studies showed excess in both estimands (78 gross tables against 0.12; ratio 2.32); the synthetic null showed none; the negative control was inconclusive for gross tables (3 against 0.38) with ratio 0.76. Descriptively, the gross excess was larger for non-industry sponsors (4.6 against 1.4 per 1,000) and in tables with 1000 or more participants (21.1); and 21 trials had tables below 0.01 in two or more variable families against 2.0 expected. Second programs for the statistics and for table construction agreed (134 and 148 gross tables; ratio 0.92).

**Conclusions.** The registry holds a small excess of grossly unbalanced baseline tables, about 3 in 1,000 and in 0.6% of trials, and no excess of moderate imbalance. Gross imbalance clustered within trials and in large non-industry trials; cause cannot be inferred and no trial was examined.

**Keywords:** Registries; Randomized Controlled Trials as Topic; Baseline Characteristics; ClinicalTrials.gov; Data Accuracy; Meta-research

## Background

Randomisation makes differences between arms at baseline a matter of chance, which is why testing them is of little use for judging a single trial [1,2], and why reporting guidelines advise against it [3]. In aggregate the same fact is useful. If allocation was random and baseline tables are correct, the p-values of baseline comparisons across many trials follow a known distribution. A departure can arise from non-random allocation, from errors in transcribing or tabulating baseline data, from excluding participants after randomisation, or from the way results are recorded. Comparing baseline data between arms has long been used to look for fabricated data [13], and Carlisle applied this idea to continuous variables in 5,087 journal trials [4] and to individual patient data submitted to one journal [14]. For categorical variables the discreteness of counts has to be handled explicitly, and a method that ignores it gives wrong p-values [5]. Bolland and colleagues examined categorical baseline variables in trials with and without integrity concerns [6,7], Barnett examined over- and under-dispersion of baseline tables [8], and Sherry and colleagues described significance testing of baseline covariates in cancer trials on ClinicalTrials.gov [9], a different question.

On 18 December 2026 we searched PubMed and the web and found no registry-wide screen of categorical baseline tables (OSF and Google Scholar could not be searched and Embase was not searched; we read abstracts and summaries, not all full texts, so this does not show that none exists). A registry covers trials that never reach a journal, and allows a stratum of non-randomised studies to serve as a positive control. We asked, among randomised, parallel, two-arm studies with posted results, whether the number of categorical baseline tables that are unbalanced exceeds what random allocation would give, and whether the excess looks like entry error, post-randomisation exclusion or non-random allocation. We make no statement about any individual trial, and no trial is named or listed.

## Methods

### Protocol, timing and what was fixed when

The protocol, code and pilot results, with their SHA-256 hashes, were published in a public repository (https://github.com/mahmood726-cyber/synthesis-baseline-balance-protocol, tag v1.0; the commit is timestamped 18 December 2026 09:53:17 UTC). The main-sample analysis was run once, unchanged, after the tag was confirmed on the remote; its results file was written at 09:58 the same day. The study is not registered. Reporting follows STROBE [12] (Supplement S5).

The study redesigns an earlier, parked sex-only version, which had too few expected extreme tables to be conclusive. Two parts of the design were chosen after the pilot split (20% of studies, used only to develop code and margins) had been seen, so the estimands are pilot-informed. An earlier single-estimand design, the ratio of observed to expected tables at a threshold of 0.01 with margin 1.3, was replaced because in the pilot split that ratio mixed a gross tail with a moderate deficit. The split into a gross tail (mid-p below 0.0001) and a moderate window (0.0001 to below 0.05), the window itself and the tail margin of 1 per 1,000 tables were therefore set after the pilot split's outcome was seen. The moderate-window margin (1.15) was set by a rule applied to expected counts. The main sample had not been read. The pilot split gave 27 gross tables against 0.63 expected and a moderate ratio of 0.905 (0.82 to 1.00). The pilot split had already shown the gross excess, so the main sample replicates a pilot finding in a disjoint set of studies; it does not detect it afresh. The same registry snapshot supplies both splits, so the main sample is not an independent population. The two verdicts do not depend on the pilot-informed margins: the gross interval (lower limit 2.7 per 1,000) lies above every margin up to 2.7, and the moderate interval (upper limit 0.97) lies below 1.

### Data and sample

We used the local AACT flat-file snapshot of ClinicalTrials.gov of 17 December 2026; no network was used for the analysis. A study went to the pilot split (20%) or the main sample (80%) by the first eight hexadecimal digits of the SHA-256 of "study76|" and its identifier, modulo 10. Included studies were interventional, randomised, parallel, with exactly two arm groups and two baseline groups (excluding "Total") and posted results. Included tables were one baseline measure reported as participant counts for both groups, with at least two categories of non-negative integers present in both groups, category counts not exceeding the group's baseline denominator (which excludes multiple-response variables), participant units, duplicates within a trial dropped, all-zero categories dropped, and at least two non-empty categories. We excluded studies whose title or description described cluster randomisation or crossover, groups whose titles named a sex, age group, race or cohort, and tables whose variable family (sex, age, race or ethnicity, region or site) was named within 160 characters of stratification, minimisation or balancing wording in registry text (for other variables, such wording anywhere in the text). Results are entered by sponsors and investigators, with review limited to apparent errors [10,11]. Registry text cannot show unreported stratification. The table was the unit of analysis; tables within a trial are dependent and the intervals allow for that.

### Statistics

For each table the observed value was the mid-p value, using probability ordering, P(probability less than observed) plus half P(equal), with margins fixed. The expected value was the exact null probability that the mid-p value falls below a threshold. For three or fewer categories the support was enumerated in full and the expectation is exact. For four or more categories, or very large tables, it was found by Monte Carlo (20,000 multivariate hypergeometric draws, a fixed seed per table). Discreteness is therefore handled table by table rather than by a nominal level [5].

**Co-primary estimands** (no pooled verdict). (1) Gross tail rate: (O − E)/T, where O is the number of tables with mid-p below 0.0001, E the sum of their exact null probabilities, and T the number of tables; limits were exact Poisson limits on O widened by the trial-clustered dispersion (at least 1), with E taken as known. The margin was 0.001. "Excess" meant a lower limit above 0.001; "consistent with chance" an upper limit below 0.001; otherwise "inconclusive". (2) Moderate-window ratio O/E for tables with mid-p from 0.0001 to below 0.05, with a cluster-robust (trial-level) standard error never narrower than Poisson, and a margin of 1.15 applied in the same way. The verdicts were reportable only if the positive control showed excess in both estimands and the synthetic null was consistent with chance; if the negative control showed excess in either, no excess in the main sample would be attributed to allocation.

**Controls.** Positive control: the same rules applied to non-randomised parallel two-arm studies. Negative control, a subset of the main sample: industry lead sponsor, double, triple or quadruple masking, phase 3, and baseline numbers equal to participants started in both arms, the stratum with least opportunity for exclusion or non-random allocation (not a guaranteed null). Synthetic null: each main table was replaced by a draw from its own null with margins fixed and the full pipeline run again; the expected ratio is 1.

**Mechanism signatures** were specified in advance as descriptive only, without a verdict or multiplicity adjustment: for entry error, an isolated gross tail at the same rate whether or not baseline numbers equal numbers started; for post-randomisation exclusion, a moderate shift higher where baseline numbers differ from numbers started; for non-random allocation, excess in both tail and moderate window and several extreme tables in one trial. The main profile was compared with the positive-control and synthetic-null profiles and not decomposed by a model.

**Post hoc additions** (labelled in Results): the gross rate by lead sponsor class, by table size and by whether the registry categories add up to each group's baseline number, the number of trials with a gross table, the number of tables below 0.000001, the analysis repeated on the second table build, a re-check of Monte Carlo tables with 4,000,000 draws, within-trial concordance counted by variable family, and the gross rate by sponsor class within size bands.

### Checks of the computation

A second program for the statistics was written by a separate AI instance from the protocol text, without using the study's code, which it was told not to open. Its isolation was by instruction, not enforced technically, and it is an instance of the same kind of model as the first. Supplement S1 gives its agreement with the study's results.

## Results

### Sample

The main sample had 39,339 tables from 18,846 trials (Table 1). The pilot split had 9,398 tables from 4,564 trials. Exact expectations were available for 32,493 tables (83%) and Monte Carlo expectations for 6,846. The positive-control stratum (non-randomised) had 2,413 tables from 1,173 trials, and the negative-control subset 4,352 tables from 2,034 trials.

**Table 1. Tables and trials by stratum and variable family.**

| Stratum | Tables | Trials | Sex | Age | Race or ethnicity | Region or site | Other |
|---|---|---|---|---|---|---|---|
| Main (randomised) | 39339 | 18846 | 17107 | 3963 | 13710 | 213 | 4346 |
| Positive control (non-randomised) | 2413 | 1173 | 1045 | 292 | 819 | 9 | 248 |
| Negative control (subset of main) | 4352 | 2034 | 1937 | 403 | 1548 | 45 | 419 |

### Co-primary estimands

Gross imbalance (mid-p below 0.0001) was found in 135 of 39,339 tables against 2.65 expected, an excess of 3.4 per 1,000 tables (95% interval 2.7 to 4.1). The lower limit is above the margin of 1 per 1,000, so by the frozen rule the verdict was "excess" (Table 2). The 135 tables were in 116 trials, 0.6% of the 18,846; 99 trials had one gross table, 16 had two and 1 had four. There were 99 tables below 0.000001 (86 trials) against 0.018 expected. The excess was present in exact-expectation tables alone (94 against 2.07 expected, 2.8 per 1,000, interval 2.3 to 3.5). It was present at every number of categories: 63 against 1.69 expected for two, 36 against 0.39 for three, and 36 against 0.58 for four or more. Of the 6,846 tables with a Monte Carlo expectation, 41 were gross; re-evaluated with 4,000,000 draws each, 40 remained below 0.0001 (the largest was 0.000107), and the null probability of a mid-p below 0.0001 in a random sample of 120 such tables averaged 0.000084 with 1,000,000 draws against 0.000080 as stored.

Moderate imbalance (0.0001 to below 0.05) was not in excess: 1595 tables against 1725.2 expected, ratio 0.92 (95% interval 0.88 to 0.97). The upper limit is below the margin of 1.15, so the verdict was "consistent with chance"; the ratio is below 1. At a threshold of 0.05 alone the ratio was 1.00 (1730 against 1727.9), because the gross excess offsets the moderate deficit, and at 0.01 it was 1.57 (502 against 319.2).

**Table 2. Co-primary estimands by stratum.**

| Stratum | Gross O | Gross E | Excess per 1,000 (95% interval) | Gross verdict | Moderate O | Moderate E | Ratio (95% interval) | Moderate verdict |
|---|---|---|---|---|---|---|---|---|
| Main | 135 | 2.65 | 3.4 (2.7 to 4.1) | excess | 1595 | 1725.2 | 0.92 (0.88 to 0.97) | consistent with chance |
| Positive control | 78 | 0.12 | 32.3 (24.2 to 41.9) | excess | 226 | 97.6 | 2.32 (2.03 to 2.64) | excess |
| Negative control | 3 | 0.38 | 0.6 (0.1 to 1.9) | inconclusive | 158 | 207.6 | 0.76 (0.65 to 0.89) | consistent with chance |
| Synthetic null | 2 | 2.65 | 0.0 (-0.1 to 0.1) | consistent with chance | 1661 | 1725.2 | 0.96 (0.92 to 1.01) | consistent with chance |

The controls behaved as the protocol required for the verdicts to be reportable: the positive control showed excess in both estimands and the synthetic null was consistent with chance in both. The negative control showed no excess in either, although its gross tail was too small to judge (3 observed, 0.38 expected); all 3 were below 0.000001, where 0.003 were expected (Supplement S2), so even this stratum is not free of extreme tables. The negative control's moderate ratio (0.76) and the main sample's (0.92) are both below 1, as would be expected if stratified or minimised allocation, unstated in registry text, narrows differences. The synthetic null's moderate ratio of 0.96 also lies below 1, within sampling error (standard error about 0.02).

![Observed to expected number of tables by mid-p threshold, for four strata, on a logarithmic scale. Non-randomised studies lie highest, from about 3 at 0.05 to about 78,000 at 1e-6; randomised studies in the main sample from about 1 at 0.05 to about 5,600 at 1e-6; the industry phase 3 masked subset below that; the synthetic null stays near 1 until the last threshold.](figures/figure1.png)

**Figure 1. Observed to expected number of tables below each mid-p threshold, by stratum.**

### Gross excess by subgroup

Table 3 and Figure 2 give the gross excess within subgroups (the family and baseline-number splits were pre-specified; the splits by sponsor, size and completeness were added post hoc). The excess was present in every variable family with an expected count above 0.1 table, from 2.1 per 1,000 for sex to 6.4 for other variables. Post hoc, it was 4.6 per 1,000 tables for lead sponsors other than industry (113 against 1.46) and 1.4 for industry (22 against 1.19). It rose with table size: 1.7 per 1,000 for under 100 participants (33 against 0.81), 3.0 for 100 to 999 (58 against 1.64) and 21.1 for 1000 or more (44 against 0.20, in 2078 tables). It was present whether the registry's categories added up to each group's baseline number (116 of 38,194 tables, against 2.57 expected) or did not (19 of 1145 tables, against 0.08).

**Table 3. Gross tables (mid-p below 0.0001) in the main sample, by subgroup.**

| Subgroup | Tables | O | E | Excess per 1,000 |
|---|---|---|---|---|
| Sex | 17107 | 37 | 1.23 | 2.1 |
| Age | 3963 | 16 | 0.22 | 4.0 |
| Race or ethnicity | 13710 | 53 | 0.82 | 3.8 |
| Other variables | 4346 | 28 | 0.36 | 6.4 |
| Region or site | 213 | 1 | 0.02 | 4.6 |
| Industry lead sponsor (post hoc) | 15141 | 22 | 1.19 | 1.4 |
| Other lead sponsor (post hoc) | 24198 | 113 | 1.46 | 4.6 |
| Under 100 participants (post hoc) | 18608 | 33 | 0.81 | 1.7 |
| 100 to 999 participants (post hoc) | 18653 | 58 | 1.64 | 3.0 |
| 1000 or more participants (post hoc) | 2078 | 44 | 0.20 | 21.1 |
| Baseline numbers equal numbers started | 30406 | 102 | 1.99 | 3.3 |
| Baseline numbers differ from numbers started | 8123 | 33 | 0.59 | 4.0 |

![Dot and interval chart of the excess number of gross tables per 1,000 tables, for the whole main sample and 11 subgroups. Almost every interval lies above zero and the margin of 1; the interval for tables with 1000 or more participants is about 15 to 28, far to the right of the others, which lie between about 1 and 9.](figures/figure2.png)

**Figure 2. Excess gross tables per 1,000 tables, by subgroup (exact Poisson limits).**

The 44 gross tables in tables of 1000 or more participants were in 29 of the 927 trials with such tables; 40 had a lead sponsor other than industry, 39 were below 0.000001 and 23 were race or ethnicity tables. Among the 855 large tables of non-industry sponsors 40 were gross, against 4 of 1,223 for industry (0.20 expected for all 2,078). The sponsor difference was not only a size effect: below 1000 participants, the excess was 3.1 per 1,000 for non-industry sponsors (73 against 1.38, in 23,343 tables) and 1.2 for industry (18 against 1.07, in 13,918). These splits are post hoc.

### Mechanism signatures (descriptive)

Table 4 sets the three pre-specified signatures against the controls. The gross excess was no different whether baseline numbers equalled numbers started (3.3 per 1,000) or differed (4.0), and the moderate ratio did not differ either (0.92 and 0.93; ratio of ratios 1.01, 95% interval 0.89 to 1.15), so the exclusion signature, a moderate shift where numbers differ, was not seen. Of the 114 gross tables in trials with two or more usable tables, 62 (54%) were isolated, meaning every other table of the trial had mid-p of 0.05 or more; in the positive control 33 of 71 (46%) were. Trials with two or more tables below 0.01 numbered 39 against 3.28 expected if tables were independent given their margins, a ratio of 11.9 (8.4 to 16.2); in the positive control 23 against 0.18. That count is inflated by overlapping tables: in 18 of the 39 trials all the low tables were in one variable family, 13 of them race or ethnicity, where several tables describe the same participants. Counting a trial only if tables in two or more variable families were below 0.01, there were 21 against 2.05 expected (a ratio of about 10); leaving race and ethnicity tables out, 11 against 1.57. These expectations take tables in different families as independent, but associated baseline variables can be unbalanced together by chance, so they are approximate. The main profile therefore combines a gross tail, partly isolated and partly accompanied by other extreme tables in the same trial, with no excess in the moderate window; the positive control has both tail and moderate excess. We did not model these patterns, and several mechanisms could produce the same profile.

**Table 4. Pre-specified mechanism signatures, main sample against controls.**

| Signature | Main | Positive control | Synthetic null |
|---|---|---|---|
| Gross tables isolated within their trial | 62 of 114 | 33 of 71 | 1 of 2 |
| Moderate ratio, baseline numbers differ from started | 0.93 (0.84 to 1.04) | 1.89 (1.36 to 2.62) | 0.89 (0.80 to 1.00) |
| Moderate ratio, baseline numbers equal started | 0.92 (0.87 to 0.98) | 2.39 (2.06 to 2.77) | 0.97 (0.92 to 1.03) |
| Trials with 2 or more tables below 0.01, observed against expected | 39 against 3.28 | 23 against 0.18 | 3 against 3.28 |

### Sensitivity to table construction (post hoc)

Table construction was repeated by a second program (Supplement S1) and the statistics were run on its main-sample tables with the study's own functions. On the second build (38,542 usable tables) the gross tail was 148 against 2.61 expected, 3.8 per 1,000 (3.0 to 4.6), and the moderate ratio 0.92 (0.88 to 0.97), 1571 against 1699.2; both verdicts were unchanged. On the 38,125 tables the two builds share, gross tables were 136 against 2.58 (3.5 per 1,000, 2.8 to 4.3) and the moderate ratio 0.92 (0.87 to 0.97). The 417 tables only in the second build included 12 gross tables (0.03 expected); the 905 only in the study file included none (0.06 expected). Differences in table construction therefore do not account for the excess, and the study's file, if anything, lacks some extreme tables that the second build kept. Tables were matched by their counts within a trial, which merges identical tables repeated in a trial (309 in the study file, one of them gross).

## Discussion

Among randomised, parallel, two-arm trials with posted results, ClinicalTrials.gov baseline tables for categorical variables contain a small excess of grossly unbalanced tables, about 3 in 1,000, found in 0.6% of trials, and no excess of moderately unbalanced ones, for which the ratio is below 1. The method behaved as designed in two of its three controls: it found large excess in non-randomised studies and none in a synthetic null. The third, a stratum chosen for least opportunity to depart from random allocation, had too few gross tables to judge (3 against 0.38), and all 3 were extreme (below 0.000001), so it does not show that careful data management removes them.

The gross excess is large in relative terms (135 tables against 2.65), but small in absolute terms, and it is not shown to arise from one cause. The positive control's profile, with excess throughout the range, is not the main sample's profile, so the gross tables in randomised trials are not a broad failure across trials: they come from a small number of trials. Those trials are partly clustered: about ten times as many trials as expected from independent tables had tables below 0.01 in two or more variable families (21 against 2.05), though the expectation is approximate and part of the unadjusted count comes from overlapping race and ethnicity tables. A cause that acts on a whole trial would produce clustering: a baseline group in the registry that is not the randomised arm, allocation that was not random in practice, or a unit of randomisation other than the participant that the registry text does not mention. So would a shared transcription or conversion problem. The gradient with size has a simple arithmetic reading: a very large trial shows a gross difference from a modest absolute departure that a small trial would not register. Its concentration in large non-industry trials (40 of the 44 gross large tables, 23 of them race or ethnicity) fits groups in the registry that are not the randomised arms, or allocation by cluster that registry text does not mention, but we did not test either. The industry phase 3 masked stratum, with the most formal data management, had 3 gross tables, too few to decide, and the gross rate was lower among industry lead sponsors than others. We did not test any of these accounts.

The absence of a moderate excess, with a deficit of 8%, can reflect stratification or minimisation that registry text does not mention, as well as ordinary variation; the synthetic null shows a gap of similar size (0.96) that sampling error accounts for. That baseline numbers equal to numbers started made no difference to the gross rate argues against post-randomisation exclusion as the main source, but baseline counts are those analysed, not those randomised, and the check relies on matching the baseline denominator to the first participant-flow count.

This does not show that any trial is wrong, that any result is unreliable, or that anyone acted improperly, and no individual trial was examined for this report. The screen cannot separate error from other causes, and the figures here are not an estimate of the proportion of trials with problems of any kind. For registries, the reading is narrower: a small proportion of posted baseline tables are so unbalanced that random allocation with correct tabulation does not explain them, and an automated screen of this kind can say where such tables are rare (industry phase 3) and where they cluster (large trials, non-industry sponsors) without saying why.

### Limitations

Only studies with posted results were examined, about 60% of registered trials, so the findings are not about all trials. A gross excess cannot be attributed: registry category parsing, arm and baseline-group mismatches, sites with different mixes, entry error and non-random allocation recorded as randomised all produce it, and no table was checked against its registry record in this analysis. A short reading check of an unlabelled sample, to estimate how often the parsed table departs from the registry display, was prepared for a person to carry out and is not part of these results. Cluster randomisation, crossover and stratification were found from registry text only; missed cases create excess in either estimand, whereas unreported minimisation lowers the moderate ratio. Tables within a trial are dependent; cluster-robust errors were used, and race and ethnicity tables overlap. The Monte Carlo expectation for four or more categories is consistent rather than exact; exact-expectation tables alone gave the same conclusion (2.8 per 1,000), and 40 of 41 gross Monte Carlo tables stayed below 0.0001 with 4,000,000 draws. The estimands were chosen after the pilot split had been seen, and the main sample comes from the same snapshot. The snapshot is dated and says nothing about trials registered later. The controls show that the method can find excess, not that it has found each case, and the negative control's gross tail was too small to judge. The second programs were written by AI instances of the same kind, from the same protocol, and could share a misreading of registry fields; two builds of the tables differed by a few percent of tables, and the conclusions held on both (post hoc). Counts of trials with several low tables treat variables as independent, which associated baseline variables are not. The post hoc subgroup splits (sponsor, size, completeness) were not adjusted for multiple comparisons. The search for earlier work used abstracts and summaries.

## Declarations

**Ethics.** The study used public registry records of studies, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** The registry data are public (ClinicalTrials.gov; the AACT snapshot of 17 December 2026). The frozen protocol, code and pilot results are at https://github.com/mahmood726-cyber/synthesis-baseline-balance-protocol. Aggregate results are in results/results.json and results/posthoc.json. The per-table file is not published: it carries registry identifiers, and publishing it would list the trials with the most unbalanced tables. [OWNER TO CONFIRM: public deposit of the aggregate results, added code and second program]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the protocol and code, ran the analysis, wrote the checks described above, searched for earlier work, drafted this manuscript and reviewed the draft. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Senn S. Testing for baseline balance in clinical trials. Stat Med. 1994;13(17):1715-26. PMID: 7997705. doi:10.1002/sim.4780131703
2. Roberts C, Torgerson DJ. Understanding controlled trials: baseline imbalance in randomised controlled trials. BMJ. 1999;319(7203):185. PMID: 10406763. doi:10.1136/bmj.319.7203.185
3. Schulz KF, Altman DG, Moher D. CONSORT 2010 statement: updated guidelines for reporting parallel group randomised trials. BMJ. 2010;340:c332. PMID: 20332509. doi:10.1136/bmj.c332
4. Carlisle JB. Data fabrication and other reasons for non-random sampling in 5087 randomised, controlled trials in anaesthetic and general medical journals. Anaesthesia. 2017;72(8):944-952. PMID: 28580651. doi:10.1111/anae.13938
5. Tausk DV. On the incorrect use of Carlisle's method for dichotomous variables. arXiv:2209.00131 (preprint, 2022). doi:10.48550/arXiv.2209.00131
6. Bolland MJ, Gamble GD, Avenell A, Cooper DJ, Grey A. Distributions of baseline categorical variables were different from the expected distributions in randomized trials with integrity concerns. J Clin Epidemiol. 2023;154:117-124. PMID: 36584733. doi:10.1016/j.jclinepi.2022.12.018
7. Bolland MJ, Avenell A, Grey A. Accuracy and distribution of baseline categorical variables and p-values in spine randomized controlled trials. R Soc Open Sci. 2025;12(1):240170. PMID: 39829675. doi:10.1098/rsos.240170
8. Barnett A. Automated detection of over- and under-dispersion in baseline tables in randomised controlled trials. F1000Res. 2022;11:783. PMID: 37360941. doi:10.12688/f1000research.123002.2
9. Sherry AD, Msaouel P, McCaw ZR, Abi Jaoude J, Hsu EJ, Kouzy R, et al. Prevalence and implications of significance testing for baseline covariate imbalance in randomised cancer clinical trials: The Table 1 Fallacy. Eur J Cancer. 2023;194:113357. PMID: 37827064. doi:10.1016/j.ejca.2023.113357
10. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database--update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065
11. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. PMID: 29802130. doi:10.1136/bmj.k1452
12. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
13. Al-Marzouki S, Evans S, Marshall T, Roberts I. Are these data real? Statistical methods for the detection of data fabrication in clinical trials. BMJ. 2005;331(7511):267-70. PMID: 16052019. doi:10.1136/bmj.331.7511.267
14. Carlisle JB. False individual patient data and zombie randomised controlled trials submitted to Anaesthesia. Anaesthesia. 2021;76(4):472-479. PMID: 33040331. doi:10.1111/anae.15263
