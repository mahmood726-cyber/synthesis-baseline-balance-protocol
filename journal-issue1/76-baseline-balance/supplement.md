# Supplement: departures, additional tables, second-program checks and STROBE checklist

## S1. Departures, additions and checks by second programs

No frozen file was changed and no technical fix was needed; the main run was made once, unchanged, on 18 December 2026 after the public tag was confirmed (DEVIATIONS.md). Added afterwards, post hoc: the splits by lead sponsor class, table size and completeness, the count of trials with a gross table and of tables below 0.000001, the figures, and the second programs.

**Second program for the statistics** (a separate AI instance, protocol text and the table file only, told not to open the study code; isolation by instruction, not enforced). It chose its own interval formulas where the protocol is silent and used no stage-1 filtering. It was not asked to run the synthetic null.

| Stratum | Tables, study | Tables, second | Gross O, study | Gross O, second | Moderate O, study | Moderate O, second | Ratio, study | Ratio, second | Verdicts |
|---|---|---|---|---|---|---|---|---|---|
| Main | 39339 | 39375 | 135 | 134 | 1595 | 1585 | 0.92 | 0.92 | same |
| Positive control | 2413 | 2478 | 78 | 77 | 226 | 227 | 2.32 | 2.33 | same |
| Negative control | 4352 | 4352 | 3 | 3 | 158 | 159 | 0.76 | 0.77 | same |

The second program kept 36 more main tables than the study. In each, one arm had no participant in any category, which the study code drops and the protocol does not mention. Such a table has one possible outcome given its margins, so its mid-p is 0.5 by definition and it adds no observed or expected count at any threshold; it changes the table count (the denominator of the rate) by 0.09%. It also took exact expectations for tables with four or more categories where enumeration was feasible; the main gross and moderate results were unchanged by that choice (134 against 2.67; ratio 0.92). Its trials with two or more tables below 0.01 matched (39 against 3.28), and its ratio of moderate ratios (baseline numbers differ over equal) was 1.00 (0.88 to 1.13).

**Second program for the table-building stage** (a separate AI instance, protocol text and the AACT snapshot only; it compared its output with the study's table file only at the end, and reported counts only). Its choices where the protocol is open differed (broader wording rules for group titles, order-insensitive duplicates, stricter category repeats). Main sample, after putting the study's file in the same form (all-zero categories dropped, at least two categories): the study file had 39,375 tables from 18,870 trials, the second build 38,570 from 18,602. They share 18,478 trials and 38,136 tables with identical counts; no shared table had different counts. Of the 1,239 tables only in the study file, 821 are in trials the second build excluded on group-title wording, 326 are duplicates by its order-insensitive rule, 51 repeat a category within a group, 34 are stratification wording and 7 cluster or crossover wording. Of the 434 tables only in the second build, 315 are in 124 trials absent from the study file and 119 are missing within shared trials; the reason is not resolved. The non-randomised stratum agreed similarly (2,171 shared tables; 2,478 against 2,179). The differences concern a few percent of tables, mostly from wording rules that the protocol leaves open. Their effect was measured afterwards (post hoc) by running the study's statistics on the second build's main-sample tables (code/posthoc_stage1.py, results/posthoc_stage1.json):

| Tables | N | Gross O / E (excess per 1,000, 95% interval) | Moderate O / E (ratio, 95% interval) |
|---|---|---|---|
| Second build, all usable | 38542 | 148 / 2.61 (3.8, 3.0 to 4.6) | 1571 / 1699.2 (0.92, 0.88 to 0.97) |
| Shared by both builds | 38125 | 136 / 2.58 (3.5, 2.8 to 4.3) | 1546 / 1679.9 (0.92, 0.87 to 0.97) |
| Only in the second build | 417 | 12 / 0.03 | 25 / 19.4 |
| Only in the study file | 905 | 0 / 0.06 | 42 / 40.0 |
| Study file, same matching | 39030 | 134 / 2.65 (3.4, 2.7 to 4.1) | 1592 / 1719.3 (0.93, 0.88 to 0.97) |

Tables were matched by their counts within a trial, which merges identical tables repeated in a trial (309 in the study file); this is why the last row has 39,030 tables and 134 gross tables, not 39,339 and 135. The verdicts are the same on every build; the study's table construction is not responsible for the excess. The second build's per-table rows are not published (they carry registry identifiers).

## S2. Observed and expected tables by mid-p threshold (O / E, ratio)

| Stratum | below 0.05 | below 0.01 | below 0.001 | below 0.0001 | below 0.000001 |
|---|---|---|---|---|---|
| Main | 1730 / 1727.9 (1.00) | 502 / 319.2 (1.57) | 201 / 29.2 (6.89) | 135 / 2.6 (50.96) | 99 / 0.018 (5577) |
| Positive control | 304 / 97.7 (3.11) | 164 / 17.3 (9.51) | 107 / 1.5 (73.25) | 78 / 0.124 (628.69) | 61 / 0.001 (78239) |
| Negative control | 161 / 208.0 (0.77) | 36 / 40.7 (0.88) | 7 / 4.0 (1.77) | 3 / 0.383 (7.83) | 3 / 0.003 (1049) |
| Synthetic null | 1663 / 1727.9 (0.96) | 291 / 319.2 (0.91) | 25 / 29.2 (0.86) | 2 / 2.6 (0.75) | 1 / 0.018 (56.33) |

Each cell: observed tables / expected tables (ratio).

## S3. Pilot split (20% of studies; used only to develop the code and margins)

| Stratum | Tables | Trials | Gross O | Gross E | Moderate O | Moderate E | Moderate ratio (95% interval) |
|---|---|---|---|---|---|---|---|
| Randomised | 9398 | 4564 | 27 | 0.63 | 375 | 414.3 | 0.91 (0.82 to 1.00) |
| Non-randomised | 535 | 278 | 13 | 0.03 | 49 | 21.5 | 2.28 (1.72 to 3.02) |
| Negative control | 955 | 474 | 0 | 0.08 | 40 | 45.7 | 0.87 (0.64 to 1.19) |
| Synthetic null | 9398 | 4564 | 2 | 0.63 | 425 | 414.3 | 1.03 (0.93 to 1.13) |

## S4. Sensitivity and moderate-window ratio by variable family (main sample)

| Analysis | Gross O / E (excess per 1,000) | Moderate O / E (ratio, 95% interval) |
|---|---|---|
| Exact-expectation tables only | 94 / 2.07 (2.8) | 1258 / 1386.4 (0.91, 0.86 to 0.96) |
| No stratification wording anywhere in the text | 131 / 2.48 (3.5) | 1490 / 1612.6 (0.92, 0.88 to 0.97) |
| Sex | 37 / 1.23 (2.1) | 677 / 775.4 (0.87, 0.81 to 0.94) |
| Age | 16 / 0.22 (4.0) | 175 / 159.0 (1.10, 0.95 to 1.28) |
| Race or ethnicity | 53 / 0.82 (3.8) | 535 / 574.4 (0.93, 0.85 to 1.02) |
| Region or site | 1 / 0.02 (4.6) | 11 / 10.2 (1.08, 0.60 to 1.94) |
| Other variables | 28 / 0.36 (6.4) | 197 / 206.2 (0.96, 0.82 to 1.11) |

## S5. STROBE checklist (cross-sectional studies)

| Item | Recommendation | Where |
|---|---|---|
| 1a, 1b | Design in title or abstract; informative structured abstract | Title ("registry-wide screen"), Abstract |
| 2 | Background and rationale | Background |
| 3 | Objectives and prespecified hypotheses | Background (final paragraph); Methods, estimands |
| 4 | Key elements of design | Methods, Protocol, timing |
| 5 | Setting, locations, relevant dates | Methods, Data and sample (snapshot 17 December 2026; protocol 18 December 2026) |
| 6 | Eligibility criteria, sources and selection | Methods, Data and sample |
| 7 | Variables: outcomes, exposures, confounders, effect modifiers | Methods, Statistics (mid-p, thresholds, strata) |
| 8 | Data sources and measurement | Methods, Data and sample; Statistics |
| 9 | Bias | Methods (controls, text-flag exclusions); Limitations |
| 10 | Study size | Results, Sample (no sampling beyond the hash split; no power calculation for effect; precision in protocol) |
| 11 | Quantitative variables | Methods, Statistics |
| 12a-e | Statistical methods, subgroups, missing data, sensitivity | Methods, Statistics; Supplement S4 (missing data: tables with fewer than two non-empty categories were not usable) |
| 13 | Participants at each stage | Results, Sample (tables and trials by stratum); the stage-1 flow is not in the saved results; S1 gives the second build's table counts |
| 14 | Descriptive data | Results, Table 1 |
| 15 | Outcome data | Results, Tables 2 to 4 |
| 16 | Main results, estimates and precision | Results, Co-primary estimands |
| 17 | Other analyses | Results, Gross excess by subgroup; Supplement S2 to S4 |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Discussion, Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Limitations (posted results only; dated snapshot) |
| 22 | Funding | Declarations (owner to confirm) |
