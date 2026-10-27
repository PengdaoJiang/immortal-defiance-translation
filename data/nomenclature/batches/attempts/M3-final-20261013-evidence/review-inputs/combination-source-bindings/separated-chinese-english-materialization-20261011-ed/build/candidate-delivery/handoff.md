# Job 03 candidate handoff

This is one reproducible, job-local M3 English materialization candidate based on locked DV v7. It is not formally accepted and does not issue or imitate P/C/A receipts.

## Identity and input locks

- This run's thread identity came from the first `thread.started` event in `build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/stdout.jsonl`: `01a129cb-121f-7ab2-9271-874d26d35abd`; first-line SHA-256 `21686F3D38B52C685BCA3A13E8CC76CE70F3027C6F2A6FF6FB203A90038AAC24`.
- DV v7 delivery, handoff, input locks, reproducer and all 138 output hashes were verified by `build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/materialize_candidate.py`.
- Current official source remains B571 (`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`); D9A4 (`D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`) is a source candidate only.
- The named DX P handoff is retained as a reference; EB counter-review is in progress and was not consumed. No M1/M2 successor acceptance or digest is asserted.

## Materialized scope

- Selected English main forms: 3318 / 3318 active objects; retired rows preserved: 20.
- Existing package A membership links: 3318 rows; M2 dossier links: 6432.
- 0079: 84 new REND rows, revised proposal REND-003601, 28 term owners; actual-use map 9666 rows and projected occurrence-item links 9666 rows.
- 0080: 252 name-analysis rows projected; use-delta 487 rows and coverage 553 rows linked.
- Rendering linkage: 727 exact/explicit rows; 2591 unresolved formal row links. See `candidate/materialization/rendering-linkage-gaps.tsv` and `single-field-limits.tsv`.
- 0080 projection gap NOM-001452 keeps the exact selected form `Great Heavenly Venerable Song Tian`; REND-003252 and REND-003253 remain as shortlisted/rejected alternatives. No REND row was invented.
- Candidate source registry: 837 rows; all 822 official rows are the exact decoded prefix and exact raw-byte prefix is `True`. No source metadata was edited.
- Open masks: 33 effective records; NOM-000952's former Loss mask is superseded only by the final local realms A.

## Table differences from DV v7

- `nomenclature/items.tsv`: 3338 → 3338 rows; added 0, removed 0, changed existing 28.
- `nomenclature/rendering-candidates.tsv`: 3625 → 3710 rows; added 85, removed 0, changed existing 0.
- `termbase/terms.tsv`: 760 → 788 rows; added 28, removed 0, changed existing 0.

Detailed row-level changes are in `candidate/materialization/table-differences.json`; selected forms and exact source locators are in `candidate/nomenclature/english-selection-projection.tsv`.

## Validation

The standard nomenclature and termbase validators were run against this unaccepted candidate and current B571 input. Their complete output is in `candidate/materialization/validation.json`; the concise report is in `candidate/materialization/validation-summary.md`. Validator findings remain visible and have not been repaired by invented literary choices or receipts.
- Nomenclature validator errors: 18; termbase validator errors: 29. The report includes the inherited manifest/receipt findings, the 0079 proposed-term status findings, the retained 0080 projection gaps, and the pre-existing source-attachment discrepancy.

## Reproduction

Run `build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/materialize_candidate.py` from this job directory after removing only its prior own output directory `build/candidate-delivery`. It rechecks every locked input and writes only under this job's `build/` directory.
Script SHA-256: `1759D2BCAE836FAF8EC82F87A07543D3C3E4153E47ECE7C049866F170BBEE1EC`.
