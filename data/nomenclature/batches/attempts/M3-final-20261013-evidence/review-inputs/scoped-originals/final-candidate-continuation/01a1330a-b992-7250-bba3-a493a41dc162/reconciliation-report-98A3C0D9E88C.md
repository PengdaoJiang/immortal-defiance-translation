# M3 mechanical combination reconciliation

Status: complete candidate for producer confirmation; not accepted, not formally written. The formal M1/M2 gate remains true and M3 remains false.

## Bound inputs and checks

- Accepted M2 snapshot: `423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53`; Chinese projection: `9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC`; 3,375 snapshot items.
- Locked input trees verified: FB 544 files, FN01 115 files, FN01 133 source locks, FN02 18 inputs + 19 source artifacts, FN03 30 inputs and 3 outputs. FD and FP reports were reused at their declared mechanical scopes. FN01/FN03 historical source lock entries were recorded but not replayed; the FN01/02 locked producer script hash differs from the current pipeline hash, so upstream outputs were reused and the current pipeline was used only for read-only M2 validation.
- Existing pipeline read-only validation: candidate Chinese projection matches the accepted snapshot. `validate_nomenclature` returned False with 757 errors, all 757 unknown `canonical_owner_id` references from preserved M3 candidate fields absent from the current termbase; the itemized list is `build/candidate-validator-errors.jsonl`. `validate_m2_nomenclature_snapshot` returned False because it requires `chinese_research_complete` from that same report; its exact error is in `build/m2-snapshot-validator-errors.jsonl`. The direct candidate projection hash matches accepted M2; formal M1/M2 acceptance remains unchanged. No `m3-assemble` or formal write ran.

## Combination

- Candidate contains 3,375 current M2 item rows and all 3,355 active M3 members across 18 groups. The 37 reserved active items `NOM-003359`–`NOM-003395` were added using current formal Chinese fields and their exact existing owner selection; the 20 retired rows remain present outside active membership.
- The 8,008 existing dossier-history rows `DOS-000001`–`DOS-008008` were checked unchanged and retained. FN01's 3,355 unreceipted preparation rows `DOS-008009`–`DOS-011363` were appended without adding P/C/A receipts.
- `forms.tsv`, `chinese-origins.tsv`, and `name-analysis.tsv` are exact current formal M2 copies. The 13 current origin receipt links and 106 current NAME receipt links therefore follow the accepted chain. The 270 FB-only pinyin/strategy proposals are isolated in `materialization/m3-name-proposal-overlay.jsonl`; stale review receipt IDs were not carried.
- FN02's 30 after values were installed only after all exact carrier before-values matched. 22 selected REND rows were updated; 1 conditional-only REND link was removed from the active main while its prior REND candidate remains preserved as proposed history; 7 held/multi-form rows remain without selected REND. The nine no-delta dispatch controls remain unchanged.
- FN03's 21 source rows were appended as `ENPR-002741`–`ENPR-002761`, with a one-to-one local-key map. FP's independent report is attached as scope-limited evidence; this task did not accept the external conclusions.
- The 6,459 FN01 unrouted source records are all retained byte-for-byte with an exact package route index. 2012 rows have structured or exact-key item links; 4447 remain package-level, shared, bounded, or explicitly excluded records. The 175 NIE use bindings all matched their locked after-consumer rows on source file, line, anchor, span, and surface. No association was inferred from English wording.
- The candidate diff contains 79 added or modified paths. Four owner-category holds, owner field proposals, category/phonology/type/lifecycle holds, ENT-0348 holds, and source-side historical projections remain inherited unchanged.

## Remaining independent work

The candidate still needs the exact literary producer confirmation and the separate counter-review and adjudication chain required for M3. Four owner-category interfaces remain unresolved; the seven inherited single-field expression holds and the technical FR type/digit candidate remain as held. Some raw after records have no structured single-item key; their full payload, exact source selector, source package, and bounded disposition are in `materialization/actual-use-routing-index.jsonl` for local P handling. No whole-package rereview is requested by this mechanical report.

Output candidate: `candidate-combination/`
Candidate file lock: `A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911`
Task identity: `01a1330a-b992-7250-bba3-a493a41dc162` (read from this job's unique `thread.started`; not a receipt or signature).
