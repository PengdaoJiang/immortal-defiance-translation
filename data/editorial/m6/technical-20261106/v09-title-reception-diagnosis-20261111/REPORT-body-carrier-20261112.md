# V09 body-carrier diagnosis after the actual first prepare rejection

2026-11-12. Code/worktree basis: `b527a9f99e7a7d256dc92d28a1b224d4d35ae5bb`.
Technical reader: `/root/continue_m6_correction/resolve_v09_title_reception`.

## Correction and result

The previous REPORT.md recommendation to reuse OLD/changes.json directly was incomplete: field-for-field equality with P41 did not prove canonical readability. I had not inspected the old body record schema sufficiently. This report records that mistake and the corrective rule: inspect every payload shape and downstream binding requirement before recommending reuse. Old report and all frozen literary/view files are unchanged.

Parent reports the first real prepare rejected `_nested_base_view` at combined_adjudication.py:367, with no output directory, QA0 and formal writes0. I did not rerun it. All 40 body records share exactly the same nine-key old shape; they are not the observed V13 nested-base protocol even though they contain `base_target`. No core change is required. Original P should personally generate, inspect and freeze one new mechanically equivalent **body** carrier and a new P root. Reuse the already separate, unchanged title carrier, original P input and literary report. Same C and same A each freeze root/input successors, inheriting their actual literary judgments. Minimum six new author files: P2 + C2 + A2. No new literary candidate or 1413-paragraph reread.

## Complete mapping specification for P

OLD = `data/editorial/m6/v09/read-1419-1442-continued-20261111`.
Old carrier: `OLD/changes.json`, 70689 bytes, SHA256 `1db01893c30111df05f4c6dc74bc5b89f555c4cc13ab26197339667bc715f007`.
Proposed new P directory: `data/editorial/m6/v09/read-1419-1442-body-reception-view-20261112`.
New `changes.json` envelope: `schema_version: 1`, `role: "producer"`, `producer_task_id: "/root/continue_m6_correction/produce_v09_1419_1442"`, optional matching `task_id`, `base_git_revision: "7d2f9a1e42e27d8126013465e827077ed905b1da"`, integer `change_count: 40`, and `changes` in unchanged original order. Root/envelope provenance identifies the exact old carrier and `/changes/i` mapping, not a new source judgment.

For every old object c at index i, new object n uses:

| New field | Exact origin / requirement |
|---|---|
| change_id, path, target_segment_id, before, after, reasons | c's corresponding value, unchanged including reasons array and strings |
| pointer | c.json_pointer |
| source_unit_id | c.source_anchor.source_unit_id |
| source_paragraph_ids | c.source_anchor.source_paragraph_ids; exactly one ID |
| source_critical_sha256 | c.source_anchor.source_critical_sha256s[0]; **paragraph** hash, preserve value/case |
| patch_ids | c.source_anchor.source_patch_ids; all 40 are empty arrays, verified against paragraph records |
| source_line | Actual authenticated paragraph record source_line; complete table below |
| base_git_revision | c.base_target.commit, also equal to carrier envelope revision |
| base_git_blob | c.base_target.git_blob |
| base_file_bytes | c.base_target.bytes (integer) |
| base_file_sha256 | c.base_target.sha256 |
| before_utf8_sha256, after_utf8_sha256 | SHA256 of exact UTF-8 before/after string, no trim/newline/Unicode normalization |

This yields 18 fields per recommended body object. Omit old `base_target`, `source_anchor`, `json_pointer` from n, having preserved all their information in the mapped fields. Do not introduce `source_anchors`, `sourceIDs`, `source_ids`, `paragraph_id`, `source`, `target`, `field`, `base_commit`, or `source_patch_ids` aliases. No title or note object belongs in this 40-array. Keep the old reason array; do not rewrite it into new prose.

The two UTF-8 hashes are **optional** for body acceptance, unlike the separate title's required hashes. Including them is useful explicit mechanical evidence. Both accepted body spellings (`*_utf8_sha256` and `*_sha256`) are checked if present; incorrect/null hashes fail for English (L893–898). Do not add duplicate alias spellings. `op`, `before_present`, `after_present` are unnecessary: for en L874–881 builds exact replacement with both present=true; if supplied they must be replace/true/true. `reason`/`reasons` has no body schema restriction in this reader, but preserving original `reasons` is necessary to preserve literary reasoning. Do not confuse the independent title's strict `reason` field with the body schema.

## Full-path code review, not just the first rejecting branch

All references: `scripts/optimized_translation/combined_adjudication.py`.

- L354–408: `_nested_base_view` is triggered by `base_target`; old objects lack its complete top-level source ID/line/hash/patch/revision group. Flattening/removing base_target bypasses this wrong-shape trigger without relaxing it.
- L410–458: `_flat_patch_view` only normalizes a source_patch_ids variant. Use canonical patch_ids so this extra alias conversion is not needed.
- L701–717: exact own P output and P task identity, revision provenance, declared count if supplied, and complete 0..39 selection once. Do not declare 41 for this body file.
- L729–741: complete flat set is source_paragraph_ids/source_critical_sha256/source_line/patch_ids/target_segment_id/base_git_revision/base_git_blob/base_file_bytes/base_file_sha256. Top-level base revision equals delta envelope; only known base_file_* names are allowed. Mapping supplies the whole set.
- L742–749: target allowlist, canonical pointer (not json_pointer), uniqueness/non-overlap.
- L805–846: pointer bounds; current target segment ID and single paragraph IDs; paragraph unit; actual source line and patches; current base bytes/SHA and Git blob. Mapping binds them explicitly.
- L859–870: paragraph critical hash (a unit hash is not a substitute on this route), optional source_unit_critical_sha256 if present, source patch alias if present, unit ID. Mapping uses paragraph hash and canonical patch_ids; omits extra unit-hash/patch aliases.
- L874–898: exact nonempty-difference string replacement, current before-value application and any provided UTF-8 digest checks. Source strings, English strings and reasons are not regenerated.
- L899–901: normalized provenance derives IDs/hash/pointer/operation from those authenticated fields, including base revision. No core schema additions or change of native mutation eligibility is proposed.

## Bounded mapping evidence

Authenticated the external 539241-byte pinned index SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`. Compared its two source Git identities and source guards to HEAD, without hashing either entire source file. For each affected unit, checked that its paragraph offset/length/row-count/hash equals OLD/input-locks.json#/source_access/selected_range_locks/paragraphs/<unit>. Sought and read only 13 paragraph byte ranges, totaling **505090 bytes**, and checked each range hash and unit identity. Source-units content was not read.

For all 40 selected paragraphs, verified ID/unit, original paragraph critical hash, actual SHA256 of zh_critical, patch array and actual source_line. For all 40 body changes, also verified base_target.commit against delta revision, base path/bytes/hash against original input bases, current target bytes/hash/Git blob, matching HEAD target blob, exact segment/source IDs, current before text, changed after string and uniqueness. The source_line values below are from authenticated JSONL records, not inferred from paragraph numbering or headings.

Constructed the proposed mapping **in memory only**, including both UTF-8 hashes, then inverted it and asserted equality to every entire original change object (all nine original fields). Therefore no original field was omitted or changed. Whole-list canonical equality witness: SHA256 of `json.dumps(old_changes, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")` = **f0ef99e9951a0d742080022bed1a0a0fdadfef21157213ad3eb23bec5055abfa**. This is an equivalence witness, not a canonical reader/QA result. P must generate its own carrier and personally confirm the final bytes.

| Original/new index | Source paragraph | Pointer | source_line |
|---|---|---|---|
| 0 | SU-001423-P0004 | /segments/3/en | 87551 |
| 1 | SU-001424-P0027 | /segments/26/en | 87635 |
| 2 | SU-001424-P0036 | /segments/35/en | 87644 |
| 3 | SU-001424-P0038 | /segments/37/en | 87646 |
| 4 | SU-001424-P0042 | /segments/41/en | 87650 |
| 5 | SU-001424-P0055 | /segments/54/en | 87663 |
| 6 | SU-001425-P0006 | /segments/5/en | 87674 |
| 7 | SU-001425-P0007 | /segments/6/en | 87675 |
| 8 | SU-001425-P0022 | /segments/21/en | 87690 |
| 9 | SU-001425-P0035 | /segments/34/en | 87703 |
| 10 | SU-001425-P0048 | /segments/47/en | 87716 |
| 11 | SU-001426-P0002 | /segments/1/en | 87729 |
| 12 | SU-001426-P0040 | /segments/39/en | 87767 |
| 13 | SU-001426-P0041 | /segments/40/en | 87768 |
| 14 | SU-001426-P0054 | /segments/53/en | 87781 |
| 15 | SU-001426-P0060 | /segments/59/en | 87787 |
| 16 | SU-001427-P0027 | /segments/26/en | 87818 |
| 17 | SU-001427-P0032 | /segments/31/en | 87823 |
| 18 | SU-001428-P0030 | /segments/29/en | 87887 |
| 19 | SU-001428-P0048 | /segments/47/en | 87905 |
| 20 | SU-001430-P0026 | /segments/25/en | 87996 |
| 21 | SU-001430-P0040 | /segments/39/en | 88010 |
| 22 | SU-001430-P0052 | /segments/51/en | 88022 |
| 23 | SU-001431-P0013 | /segments/12/en | 88047 |
| 24 | SU-001431-P0033 | /segments/32/en | 88067 |
| 25 | SU-001431-P0037 | /segments/36/en | 88071 |
| 26 | SU-001432-P0014 | /segments/13/en | 88097 |
| 27 | SU-001432-P0018 | /segments/17/en | 88101 |
| 28 | SU-001432-P0019 | /segments/18/en | 88102 |
| 29 | SU-001432-P0020 | /segments/19/en | 88103 |
| 30 | SU-001433-P0049 | /segments/48/en | 88195 |
| 31 | SU-001433-P0050 | /segments/49/en | 88196 |
| 32 | SU-001433-P0051 | /segments/50/en | 88197 |
| 33 | SU-001434-P0014 | /segments/13/en | 88217 |
| 34 | SU-001434-P0019 | /segments/18/en | 88222 |
| 35 | SU-001434-P0020 | /segments/19/en | 88223 |
| 36 | SU-001434-P0021 | /segments/20/en | 88224 |
| 37 | SU-001434-P0029 | /segments/28/en | 88232 |
| 38 | SU-001439-P0055 | /segments/54/en | 88557 |
| 39 | SU-001442-P0052 | /segments/51/en | 88764 |

Each row remains at `/changes/<index>` in the new body carrier. path is the matching source-unit target JSON; target_segment_id, all base identities and all strings are copied as specified, not reconstructed from this table.

## Exact P/C/A successor edges

P creates only new changes.json and output-locks.json in the proposed new directory. New root lists four own children: new body carrier; unchanged `OLD/input-locks.json`; unchanged `read-1419-1442-followup-title-20261111/producer-reading.md`; unchanged `read-1419-1442-reception-view-20261111/title-change.json` (all under data/editorial/m6/v09). Set `candidate.change_file` to new body row, `candidate.title_change_file` to the exact existing title row. Preserve old P41 and old reception-view root as provenance, not as additional application components. Candidate remains 40en+1title, 1373 retained body paragraphs, 24 units/1413 paragraphs, all notes unchanged. New body is an equivalent carrier, not an additional 40 changes.

C should create `counter-1419-1442-body-reception-view-20261112/{input-locks.json,output-locks.json}` under the same V09 domain. New own input directly lists new P root and all four selected P children, plus exact prior C/P-view references. New C root binds producer_output_lock to new P root, outputs only new input plus unchanged final-title counter-review.md and reading-scope.md. Existing aliases, if any, must all bind the new P root. Same C confirms 40 inverse mappings, unchanged title and inherited judgment; no old frozen file edited.

A should create `adjudication-1419-1442-body-reception-view-20261112/{input-locks.json,output-locks.json}`. Same actual A may reuse already frozen `adjudication-1419-1442-continued-20261111/{adjudication.md,reading-scope.md}` as two own outputs, plus new input as the third. New root must explicitly explain that these reports retain their historical selected-file references, while the new root/input alone select the equivalent final carriers; inherit original actual reading and judgment without claiming another first literary adjudication. Include actual A confirmation of the representation successor. If A finds a report cannot be accurately inherited under that explanation, it may write a small new report instead, but no wholesale reread is justified by mechanical equivalence.

Update candidate component's producer_output_lock, counter_output_lock and change_file to final new rows; keep the same distinct actual role IDs, component identity, accepted_change_pointers /changes/0..39 and exact existing title_change_file with accepted_title_change_pointers [/changes/0]. New A input's canonical direct_P_C_inputs entry must select final rows actually present in each final P/C input; update counter_inputs old-root/body rows to the new ones, preserve needed inherited rows, title, source inputs and 24 bases. Keep existing canonical route, no flat-chain/six-child claims. Update any duplicate explicit selections/representation_sources or mark old rows solely historical, so no stale selected edge survives. All content hashes/bytes are computed from authors' final files; never use this report to invent them.

## Limits

Only this new diagnosis report is a repository write. No carrier/view was generated on behalf of P/C/A; original and frozen files and core unchanged. No prepare, canonical-reader run, QA, test suite, source rebuild, full-source scan/hash, commit, upload or literature decision. A temporary internal mapping summary was removed after report creation. Above checks cover every old body record's representation and current selected anchors, not all downstream packaging or final future runtime acceptance. Parent's out0/QA0/formal-write0 remains the recorded failure state; no retry occurred here.
