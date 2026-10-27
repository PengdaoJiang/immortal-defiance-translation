# FS01 transfer verification (independent mechanical scope)

Status: scoped transfer checks passed. This report is not a literary acceptance, M3 receipt, or whole-project QA.

## Frozen scope and result

- FS01 task identity: `01a1330a-b992-7250-bba3-a493a41dc162`; the outer lock and candidate-combination lock match the supplied frozen SHA-256 values (`83EBDBDE582E6DBED405C5043C088D36056CB94A9CB4C81851EB24A043BD91EE` and `A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911`). The outer manifest declares 618 outputs; this audit rechecks only the listed directly relevant files.
- All 6,459 FN01 unrouted records are byte-identical in FS01. The route index has one unique key for every row and carries the exact originating source path, file hash, record number, route, FB aggregate line, and canonical payload hash. The sidecar records raw FB line hashes, line-addressable origin JSONL hashes, and canonical source-record hashes.
- Each of the 6,459 source records matches both its original line in the locked FB `actual-use-payloads.jsonl` aggregate and its `record_number` row in the exact origin file; all 15 origin-file hashes match the values repeated in those records. No English string was used to infer an item link.
- Recomputed routing: 2,012 rows have item links supported by structured source fields, exact local-key mapping, exact structured NOM/FORM line keys, or exact joins; 4,447 remain package-level/shared/excluded/other with their retained disposition and evidence. Per-package and disposition summaries agree with their row-level counts.
- All 175 NIE bindings uniquely join to the copied after-consumer data using the complete source file, line, anchor, span, and surface key; the linked item and precise after-consumer reference match.

## Named transfer checks

- The 270 NAME proposal-overlay rows recompute exactly from the FB candidate and current formal NAME rows. The candidate `forms.tsv`, `chinese-origins.tsv`, and `name-analysis.tsv` are byte-identical to formal current tables; all M2 fields in each candidate item row equal the current formal values.
- The 30 locked FN02 after records match the FS01 selection and conditional projections exactly. The earlier independent FN02 report and its lock are reused; before-value review and literary choices are not repeated here. NOM-002732 has no active main-to-REND link, while REND-006384 remains proposed history identical to the FB row.
- FN03's 21 rows are preserved exactly in provenance and appended to ENPR with only IDs changed to ENPR-002741–ENPR-002761. The one-to-one map hashes each exact source row; status and source-date fields are unchanged.
- There are eight no-REND main-selection rows: the seven inherited blanks plus NOM-002732's conditional-only detachment. REND-006384 remains in the candidate history as proposed.

## Boundaries

This is a deterministic transfer audit only. It does not choose or approve English wording, reassess P/C/A reasoning, install a formal candidate, or certify full 3,355-member M3 QA. The previously reported mixed candidate-nomenclature/formal-termbase validation diagnostic is outside this bounded transfer check and is not treated here as an M2 failure. The subsequent native final candidate was not inspected.

Reproduction: run `python verify_fs01_transfer.py` from this directory. `mechanical-checks.json`, `input-locks.json`, and `source-record-line-hashes.jsonl` provide the detailed machine-readable result and exact evidence.
