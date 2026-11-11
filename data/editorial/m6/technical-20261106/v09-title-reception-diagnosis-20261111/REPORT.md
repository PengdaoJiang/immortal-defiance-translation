# V09 title reception: bounded read-only diagnosis

Date: 2026-11-11. Reader: `/root/continue_m6_correction/resolve_v09_title_reception`.
Assigned code basis: `e34961d18d731d7b67434475d263f05a58c38651`. Parent remains the only formal writer.

## Finding

No core change is necessary. The existing canonical reader cannot select only indices 0–39 from the cumulative P41 file, nor read its inline title through a JSON locator. Reuse the original exact P40 file as the body carrier, and let the same real P freeze a new reception root plus a separate title carrier. The same real C needs a new root **and a small new input manifest**, not merely a root-only view. All frozen originals remain untouched. Same A continues its existing actual reading and makes its first final freeze against the final representation; no repeat 1413-paragraph pass follows from repackaging.

Minimum new P/C files: **P 2 + C 2 = 4**. This is smaller than producing a second copy of the 40 body records. A's first-freeze outputs are additional, not counted as P/C packaging files.

I parsed the exact old and new change files: old has 40 records, new has 41, and old `/changes` equals new `/changes/0..39` field-for-field and in order. This is a structural comparison, not literary review or a runtime reception test. P successor root is exactly 6604 bytes / `fd4794d45afffad2b03952ebfe31010cc70e1572619ae16ebcedf3031a35a3b0`; final C root is exactly 4732 bytes / `d2555ccf2c79531f60bda2a10d52aa89864e30279cdb25363ad15fea033bf288`.

## Why same-file selection and C root-only fail

All line numbers below refer to `scripts/optimized_translation/combined_adjudication.py`.

- L701–717 load the complete `component.change_file`, require it in P's frozen outputs, and require `accepted_change_pointers` to cover **every** array element once. The actual all-record constraint is **L717** (not L712). L744 permits segment English or `/notes`, not a title.
- L493–508 require P root `candidate.title_change_file`, exactly one own output ending `/title-change.json`, a path distinct from the body delta, exact C direct selection, and A `accepted_title_change_pointers == ["/changes/0"]`. A JSON locator appended to `change_file`/`title_change_file` cannot replace this: these are full-file identity rows; L509 reads the whole document and L514 requires one change.
- No `changes_locators` key is interpreted in this module or `mainline_bridge.py`. A descriptive `changes_locators` annotation cannot change the above acceptance contract. Use the existing explicit fields, not a new alias.
- L96–114 read exactly one own output ending `/input-locks.json`; L117–123 only accept selected rows already physically present in that manifest. They do not recursively open a referenced manifest to discover new rows.
- L85–93 bind every explicit C upstream-root alias to the selected P root; L689–690 also require that exact P root to occur in C's own input manifest. The current final C input names the old P41 root and children, not the new reception root/title. Changing only C root cannot satisfy L690 or L507. Minimum is C root + new small input manifest. No core expansion is justified to save that small file.
- L683–688 require P and C each to have exactly three children for the special two-roots/six-children or flat-chain route. The proposed P has four children. Use ordinary canonical `direct_P_C_inputs`; do not use those special routes or the role-group route, whose manifest-role restrictions differ.

## Concrete author handoff

Paths below are repository-relative. Let:

- OLD = `data/editorial/m6/v09/read-1419-1442-continued-20261111`
- P41 = `data/editorial/m6/v09/read-1419-1442-followup-title-20261111`
- C41 = `data/editorial/m6/v09/counter-1419-1442-final-title-20261111`
- PV = `data/editorial/m6/v09/read-1419-1442-reception-view-20261111` (proposed new directory)
- CV = `data/editorial/m6/v09/counter-1419-1442-reception-view-20261111` (proposed new directory)

Each identity row means `{path, bytes, sha256}` from the exact final bytes. Optional Git provenance must be accurate; do not invent a future commit/blob.

### Same real P: exactly two new files

Author is `/root/continue_m6_correction/produce_v09_1419_1442`.

1. `PV/title-change.json` has envelope `schema_version: 1`, `role: "producer"`, `producer_task_id` (and optional matching `task_id`), `base_git_revision: "7d2f9a1e42e27d8126013465e827077ed905b1da"`, and `changes: [TITLE]`. TITLE is a mechanical projection of **P41/changes.json#/changes/40**, preserving all values verbatim, using exactly these 18 fields:

   `path`, `pointer`, `source_unit_id`, `source_heading_anchor`, `source_line`, `source_title_zh`, `heading_critical`, `source_anchor_sha256`, `source_unit_critical_sha256`, `base_git_revision`, `base_file_bytes`, `base_file_sha256`, `base_git_blob`, `before`, `after`, `before_utf8_sha256`, `after_utf8_sha256`, `reason`.

   Do not copy the inline-only keys `change_id`, `field_kind`, `target`, `source_ids`, `source_critical_sha256`, `op`, `operation`, `before_present`, `after_present` into TITLE. Preserve the change ID and original pointer as envelope/root provenance if desired. Optional `patch_ids` is allowed by L522 but is unnecessary here; do not invent it. The before/after remain `Tender Vows, Mortal Peril` and `Words of Love, an Ordeal of Slaughter`. Source unit is `SU-001428`, heading anchor `SU-001428#heading`, line 87857, source title `情语、杀劫`, heading `第1439章 情语、杀劫`.

2. `PV/output-locks.json` is a new same-author reception-view root, not a replacement signature on P41. It binds `producer_task_id` to the real P; `outputs` consists of these four own outputs, each once:
   - `OLD/changes.json`, 70689 bytes, SHA256 `1db01893c30111df05f4c6dc74bc5b89f555c4cc13ab26197339667bc715f007`.
   - `OLD/input-locks.json`, 75265 bytes, SHA256 `552ba7b0287a0254a33af288f92a6df245ef566597408483b1ea94bf35734c87`.
   - `P41/producer-reading.md`, 4493 bytes, SHA256 `2959fe385067e9cb13b5ef243de984cc4448e07bd725959cafca88124ed7fc41`.
   - New `PV/title-change.json`.

   `candidate.change_file` identifies OLD/changes.json; `candidate.title_change_file` identifies PV/title-change.json. Explicitly state these two payloads together are exactly P41's 40en+1title, applied once over the same 24 original bases, not stacked with P41. OLD's old envelope phrase “titles ... unchanged” describes that original body-only payload, not the combined view. Identify exact P41 root/changes/input and original P root as provenance, preserving the title rationale, effective support and original reading/limitations. Own new author confirmation concerns mechanical equivalence and final view bytes only; it must not rewrite the historical literary freeze or claim a new 1413 pass.

   Reusing OLD/input-locks is deliberate: its `/target_bases` contains all 24 exact bases and `/source_inputs` contains the authenticated source containers. P41/input-locks only has one base and no direct source-container rows, so reusing that manifest alone would fail L525–527. Do not list both input-locks files as outputs: L103–104 require exactly one. The old P41 manifest remains an exact provenance reference, not an erased dependency.

### Same real C: exactly two new files

Author is `/root/continue_m6_correction/review_v09_1419_1442`.

1. `CV/input-locks.json`: small manifest naming the real P/C identities; exact new PV root and all four PV children as identity rows; exact C41 root and its original input/report/scope as inherited evidence; exact original P41 root/changes as equivalence authority. Arrays such as `producer_artifacts` and `inherited_final_C` are ordinary containers traversed by `collect_rows`; use explicit rows, not prose-only pointers. No full manifest or report copy is required.
2. `CV/output-locks.json`: real `counter_reviewer_task_id`, real `producer_task_id`, and `producer_output_lock` equal to the new PV root row. If other upstream aliases (`input_freeze_ref`, `exact_producer_root`, `P_root`) are included they must identify the same new root. `outputs` contains new CV/input-locks.json plus original C41/counter-review.md and C41/reading-scope.md. Any `input_lock` must match the new own input row. Record actual same-C confirmation that the partition and all retained values match the accepted P41 40+1 candidate, inheriting final C's 0 holds and unchanged literary judgments. Do not re-sign or rewrite C41 reports.

C reviews the new representation and equivalence, not another entire 1413-paragraph literary pass. A C-root statement alone cannot substitute for the new input rows.

### Same real A: first final freeze, canonical route

Author remains `/root/continue_m6_correction/adjudicate_v09_1419_1442`. Use the existing one-component canonical route:

- A root `format: "combined-final-adjudication/v1"`; supported final status, e.g. `completed-final-literary-adjudication; exact selected candidate accepted; not installed`.
- `author_confirmation.confirmed_by` is actual A; `actual_final_literary_adjudication: true`; `complete_effective_assigned_P_C_chain_read: true` only after actually reading the final views. **Omit** `complete_effective_P_C_two_roots_and_six_children_personally_read` entirely, even if false, because its presence selects the restricted route (L619).
- `candidate.components[0]`: unique `component_id`, real P/C IDs, `producer_output_lock` = new PV root, `counter_output_lock` = new CV root, `change_file` = exact OLD/changes.json, `accepted_change_pointers` = all `/changes/0` through `/changes/39`, `title_change_file` = new PV/title-change.json, `accepted_title_change_pointers` = `["/changes/0"]`.
- A `candidate`: `new_mandatory_revisions`, `new_local_holds`, `extra_English_edits` all integer 0; `pending_requirements` and `unresolved_holds` both empty. Preserve actual 40en+1title / 1373 retained / 1413 total / 24 units and note-state dispositions in A's readable reasoning.
- A input `target_bases` = exact OLD/input-locks.json#/target_bases (24 rows); `source_inputs` = that manifest's `/source_inputs` (two exact admitted source files); `interfaces` = actual applicable selected interface rows, not invented scope.
- A input `direct_P_C_inputs` = a one-entry list with `component_id`, `producer_inputs`, `counter_inputs` (no `role` key). `producer_inputs` selects explicit rows physically present in OLD/input-locks, at minimum all 24 `/target_bases` plus `/source_inputs`, and any other actual necessary direct inputs already there. In particular source units are `data/source/history/source-units-8E0A7047DCB2.jsonl`, 1370066 bytes, SHA256 `8e0a7047dcb2b6a968360736c9c8f6b8f2ce8a27a87b0ecb0be37d7a449e6141`.
- `counter_inputs` selects the exact new PV root and its four child rows physically present in new CV/input-locks, plus needed inherited rows. The title row must appear here, per L507. Do not rely on recursively opening a manifest reference.
- Do not add A input keys `complete_locked_P_C_chain` or `target_inputs`: either selects flat-chain processing (L630). Keep exact inherited P41/C41/support reading provenance in other ordinary fields and the readable A report. A must preserve the actual complete effective chain, not merely claim four new metadata files replace it.
- A root still needs at least three own outputs, exactly one `/input-locks.json`, and no self-row (L620–622). Existing already-planned first-freeze report/scope/input can satisfy this; do not create duplicate historical chains.

## Concrete precedents and limits

Read actual `data/editorial/m6/v07/read-692-707-continuation-20261110/title-change.json`: its single SU704 record supplies exactly the 18-field title shape above; its root selects four children and declares `candidate.title_change_file`.

Also inspected actual V12 `read-1857-1880-reception-view-20261111/output-locks.json` and `adjudication-1857-1880-reception-view-20261111/output-locks.json`: the latter selects separate body/title files with the exact component fields above. That V12 root reuses original report/input, and documents the separate-title projection. V09 can additionally avoid V12's copied body file because an exact 40-record original already exists. I did **not** independently verify V07/V12's successful runtime or installed state; they are actual retained examples, not a claimed execution proof.

No canonical reader, QA, prepare, test suite, source-range read, full-source hash, commit, upload, core edit, literature edit, new author artifact or subagent spawn was run. Only this report is written. Existing body equality and two supplied root hashes were checked with bounded local reads. Current target/source/Git identities, final new file hashes and final full canonical reception remain unverified here; they belong to the authorized normal reception after the actual authors freeze their views. This diagnosis is not technical PASS or literary acceptance.
