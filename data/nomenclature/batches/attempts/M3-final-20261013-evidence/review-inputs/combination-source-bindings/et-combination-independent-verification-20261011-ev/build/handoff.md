# M3 final English candidate combination — job-02

Status: complete mechanical combination for literary P confirmation; not accepted, not a formal write, and no task identity or receipt is asserted.

## Scope and stable IDs

- Combined English scope: 3,318 ED03 active objects plus the 37 reserved NOM-003359–NOM-003395 organization additions; the 20 ED03 retired destinations are preserved.
- The candidate has 2,621 new local rendering rows with stable proposed IDs REND-004349–REND-006969. The seven single-field holds have no REND ID until P confirms exact forms.
- EN03 local owner keys map to 521 stable candidate TERM IDs TERM-0789–TERM-1309. The 85 unresolved owner-table routes remain without IDs; 132 of the 521 term categories and all 521 pinyin fields remain blank where the locked P/A handoff did not provide them.
- Existing ED03/REND/TERM/FORM/NAME/ENPR/ENT histories are retained. No ENPR rows were created from the 65 organization N2 source keys. No formal data/ row was written.

## Actual selected values and use payloads

`nomenclature/english-main-selections.tsv` gives every combined main value, current candidate REND link, owner link, exact source locator, and held/conditional state. `materialization/english-main-selection-deltas.jsonl` records every effective value that differs from ED03 or is newly reserved. `materialization/english-main-selections-with-source-payloads.jsonl` attaches the locked selection records. `materialization/actual-use-payloads.jsonl` carries full per-record payloads, while `evidence/streams/EN01` through `EN04` preserve the complete locked handoff outputs and natural package data. The ED03 base candidate is retained byte-for-byte under `evidence/ED03-base/candidate`.

The current EN01 after payloads are materialized directly under `packages/0080`, `packages/organizations`, and `packages/titles`. This includes 252 0080 NAME rows checked against their carried values, 487 adjudicated use deltas, 553 coverage rows, organization after maps and the five-span handoff, 425 inherited title-use deltas, 260 DaoMo title uses, and the title interface's 25 operations, 110 bindings and 287 uses.

The seven BX interface fields are connected to the 0079 package in `packages/0079/cross-package-fields-after.jsonl` and the actual 94-row `packages/0079/main-selections-after.tsv`. NOM-001389 uses `Heavenly Venerable’s Nie Trials`; the old REND-004319 row is retained but is no longer its exact selected main. NOM-001390 uses `the grounds of the Heavenly Venerable’s Nie Trials`, with `the grounds of the Nie Trials` retained as a local short form. The full 175-place use payload, the Nie/DaSi title records, 0079 realms/spirit operations, organization spans, DaoMo/title updates, 0080 NAME/use/coverage payloads, and the remaining package after-values are retained in their route outputs.

The 0079 realm operation/mirror records and 9,666 effective-use rows are exposed under `packages/0079`; use and item projections carry the post-combination English and REND ID where an item is explicit. The 175 places uses are linked by their locked full noun construction to 98 NOM-001389 and 77 NOM-001390 records in `packages/places/nie-trial-uses-after-combination.jsonl`. The 501 context, 16,231 linked and 2,810 supplemental species-use records are exposed under `packages/species` and remain attached to their exact anchors and conditions.

NOM-003126 is combined as `the Temple of the Green Demon Scorpion`, taken from the locked EN04 places P line 441 and explicitly adopted by places A. `the Green Demon Temple` remains a local, conditional short form. The EN04 projection without its articles is preserved only as input history. NOM-001452 links to REND-004264; NOM-001107 is `Mirror of Deadly Thunder`; the 383P77 结期 bound and four DaoMo bounded uncertainties remain unchanged.

## Pending representation and version limits

- The 28 inherited TERM rows with status `proposed` are represented as `provisional` only in this review candidate, with an exact status-only change list in `termbase/term-status-representation-proposal.tsv`. This is pending P confirmation and does not mark a term approved.
- `SRC-M3-0079-FGS-GLOSSARY-2015` metadata and limits are unchanged. The actual PDF page verification and screenshot were not received; see `materialization/source-representation-hold.jsonl`.
- The EN04 digest written in this dispatch is 63 hexadecimal characters and cannot be a SHA-256. The actual `handoff-locks.json` digest is `BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C`; the handoff's embedded base/input/output hashes and its separate handoff/focused-check hashes all verified.
- The candidate termbase owner rows preserve supplied Chinese/English/category/scope fields. Pinyin is not inferred; blank owner categories and pinyin are listed in `materialization/pending-term-fields.tsv` and `materialization/owner-category-holds.tsv`.
- Current M1 is D9A4. The Chinese M2 producer subject 2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC is still awaiting independent review. English P/C/A sources retain their historical B571/D82B witness; no future M2 digest is installed. No Chinese projection, NAME Chinese field, FORM-000554 successor, or N0 content was changed.
- The current task did not receive EN04's independent verification report. Its producer lock and focused check were verified; independent verification remains outstanding.

## Reproduction

From this job directory run `python build/combine_candidate.py`. It verifies the ED03, EN01–EN04, 37-ID reservation, and D9A4 M2 candidate locks before writing only under this job's `build/candidate-combination/`. `output-locks.json` hashes the generated candidate files except itself. This script does not run `m3-assemble`, the standard acceptance pipeline, tests, or any formal writer.
