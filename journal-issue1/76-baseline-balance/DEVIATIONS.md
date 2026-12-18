# Deviations and additions, study 76 (18 December 2026)

## Frozen run
`python code/run.py main` was run once, unchanged, after the public tag v1.0 (commit 3db09c7, 18 December 2026 09:53:17 UTC) was confirmed on the remote. All eight frozen files match PROTOCOL.sha256, and the five code and protocol files fetched from the tag are byte-identical to the local ones. results/results.json was written at 09:58. No technical fix was needed. No frozen file was changed.

## Departures from the protocol: none

## Additions after the main results were seen (all post hoc, none changes a frozen result)
- code/posthoc.py -> results/posthoc.json: gross rate by lead sponsor class, table size and completeness (categories adding up to the group's baseline number); trials with a gross table; tables below 0.000001. Reuses the frozen analysis functions.
- code/figures.py (two figures), code/resolve_references.py, code/jats.py, code/make_docx.py, verify_numbers.py.
- independent/ (second program for stage 2) and independent_build/ (second program for stage 1), written by separate AI instances from the protocol text.
- A private reading check of an unlabelled sample (human_check/, not published), prepared for the owner to hand to a reader; no result from it is used in the article.

## Points where the protocol text and the files differ
- The protocol says the main sample has "approx. 37,600 tables"; the run found 39,339 (the design projection multiplied the pilot split by four). Not a deviation: the protocol labels it approximate and the expected counts scale with it.
- The protocol cites Barnett as F1000Research 2023; PubMed records the article as F1000Res 2022;11:783 (version 2 of the article carries the DOI given). The article cites the PubMed record.
- The protocol's pilot numbers (tail 27 v 0.63, body 375 v 414) are the saved pilot_results.json values.
- The second program for stage 2 kept 39,375 main tables (36 more than the study's 39,339); see Supplement S1.
