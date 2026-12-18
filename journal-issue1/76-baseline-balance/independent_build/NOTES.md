# Independent second build of study 76 stage 1 (aggregate-only notes)

Built from PROTOCOL.md (Data and sample, Strata) and the 17 Dec 2026 AACT snapshot only; nothing under code/, data/, results/, pilot/, tests/ was opened until the final comparison.
Script: `build_second.py` (DuckDB, pipe-delimited, quote `"`). Reads extracted files from a scratch dir; writes per-table working rows only to a scratch dir (deleted afterwards). Comparison script was a throwaway in scratch and is not part of the deliverable; its aggregate output is `build_comparison.json`.

## My choices where the protocol is open
- Study: INTERVENTIONAL, design allocation RANDOMIZED (main) / NON_RANDOMIZED (pos), model PARALLEL, `results_first_posted_date` non-empty, exactly 2 `design_groups` rows (any type), exactly 2 baseline result_groups after removing "Total/Overall..." groups and groups described "Total of all reporting groups".
- Table: baseline_measurements rows with units = Participants and param_type COUNT_OF_PARTICIPANTS, grouped by (nct, title, classification); categories need a count in both groups; non-integer/negative values drop the table; a repeated category in one group drops the table; every category count must be <= that group's overall baseline_counts denominator (both groups); then all-zero categories are dropped; then >= 2 categories; duplicate = same trial, identical multiset of (a,b) pairs (order-insensitive, first kept).
- Cluster/crossover: regex on titles, brief summary, detailed description (cluster randomi*/controlled/trial/RCT/design/level, "randomised by/at ... village/school/clinic/site...", crossover/cross-over).
- Group titles: design-group and baseline-group titles; regex for sex words, cohort/stratum, age words (children/adults/older/elderly/young/paediatric...), age ranges, race words (black/white/asian/hispanic...). Deliberately broad.
- Stratification: `stratif|minimi[sz]|(balanced|matched) (for|by)` over titles, summaries, detailed description, design-group titles/descriptions (outcome text NOT searched). Table family (sex/age/race/region) from title+class; family tables are blocked only if a family word is within 160 characters of a trigger, other tables by any trigger.
- Sponsor/phase/masking/base_eq_started were computed for my own use but not compared except base_eq_started (derived from milestones STARTED vs baseline denominator, groups paired by order).
- Not done: no statistics, no mid-p, no negative-control or synthetic-null stratum, no outcome-text search.

## Result of the comparison (main = RANDOMIZED, hash buckets 2-9; see build_comparison.json)
The comparison file stores both main and pos; theirs-side numbers are given raw and after normalising their file to my definition (drop all-zero categories, require >= 2 non-empty).
- Their stored tables keep all-zero categories (21,640 of 47,435 main tables contain one) and 8,060 tables have < 2 non-empty categories. Without that normalisation 13,164 shared keys look discordant in counts; after normalising, all shared tables have identical counts (38,136 of 38,570 mine; 0 same-key/different-count).
- After normalising: theirs 39,375 tables / 18,870 trials; mine 38,570 / 18,602. Trials both 18,478, only mine 124, only theirs 392. Tables identical 38,136, only mine 434, only theirs 1,239. Positive control analogously: mine 2,179 / 1,076, theirs 2,478 / 1,202, identical 2,171.

## Reasons for discordance (main, tables)
Only theirs (1,239): group-title wording (my regex is broader: adults/children/older/young/white etc. exclude whole trials) 821; my duplicate rule is order-insensitive, theirs seems order-sensitive (0 ordered duplicates remain in theirs) 326; my repeated-category-in-a-group rule 51; my stratification rule (family-window / wider text) 34; cluster/crossover wording 7.
Only mine (434): 315 tables in the 124 trials absent from theirs and 119 tables missing within shared trials. I cannot attribute these without reading their code; plausible causes are a stricter exclusion on their side (wider cluster/crossover/stratification text, e.g. outcome text, or their group-title rules), a different denominator or results-posted definition. By family, the 434 are race 153, sex 133, other 106, age 39, region 3. Not resolved.
Their `strat_any` flag is retained on tables in their file (2,554 of the normalised main tables), i.e. their file carries stratification-wording tables as flagged rows rather than only the family-aware exclusion; not comparable one-to-one with my exclusion.
base_eq_started agrees on 34,797 of 37,341 comparable tables; the main disagreement is mine False vs theirs True (2,508), probably my pairing of participant-flow groups or period handling.
Family labels differ (my own regex), only ~54% agree; family was not part of table identity.
