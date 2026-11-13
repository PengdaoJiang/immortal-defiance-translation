# Final three whole-volume wrapper: producer candidate

Producer `/root/resume_translation_work/review_v10_whole_scope`, 2026-11-13. **Frozen for independent review, not activated or literary-approved.** No real prepare/apply/QA, actual source/target reading, historical sweep, commit/upload or new worker was performed.

## Exact base and change

Read-only base `H/volume-scope-candidate-20261110/receive_volume.py`:141826B, SHA256 `4f276cf979094115e3c34038cf680c772d46a446d805f9cbc631b41045ebd94a`, matching the independently admitted V10-only wrapper.

Candidate `receive_volume.py`:147073B, SHA256 `35765c26bb80b5574fdb87d9f2cd95fb5cba02939654742d291b1b62e169accc`. Exact unified diff is `DIFF.patch`. No production wrapper or main scripts were changed.

Only existing `configure` and `census` functions change; one pure `census_existing_note` helper and two fixed maps are added. Every other function is AST-identical, including actual role/read/freeze evidence checks, combined reader invocation, source membership and original volume-plan checks, retained installed-after/supersession/joint-note logic, single final scoped QA, apply guards, source-index/code identities, status/package invariants, original allowed formal payload set and rollback. The old census body remains byte-equivalent after removing only the new dispatch. No PROJECT/M7 permission or path is added.

## Underlying notes support already exists

Current `scripts/optimized_translation/combined_adjudication.py:895–912` already accepts explicit typed segment-note operations, applies them through the existing content operation validator, authenticates before/after/presence/source and normalized hashes, and emits `field_kind='notes'`. Source anchor checks and real P/C/A remain upstream. Therefore this candidate does NOT modify or reimplement that reader.

The old whole wrapper intentionally accepted EN-only in its census. The candidate extends that one boundary, only for the two named existing note carriers. It does not permit general note edits, unit.notes changes, note add/delete, or missing/null coercions.

## New scopes and required contract fields

- V09: exact SU001123–001467,345units/19134paragraphs; EN-only. Existing seven count keys remain exact; a note count/operation is refused.
- V11: exact SU001604–001784,181units/9999paragraphs. Counts additionally require `changed_segment_notes: 1`. Only `translation/en/units/SU-001768.json`, `/segments/7/notes`, target `SU-001768-T0008`, source `SU-001768-P0008` may replace an existing complete segment-note string.
- V12: exact SU001785–001991,207units/11717paragraphs. Counts additionally require `changed_segment_notes: 1`. Only `translation/en/units/SU-001787.json`, `/segments/11/notes`, target `SU-001787-T0012`, source `SU-001787-P0012` may do the same.

The fixed new whole scope map checks the entire ordered unit list and exact unit/paragraph counts during configure, not merely its endpoints. Original real source-range reads/volume plan checks remain required during an eventually authorized actual run. Old scopes retain their existing acceptance rules and count schema.

`changed_en` remains EN-only. The new note counter is separate and must be exactly1, not bool, absent, zero or multiple. `changed_unit_files` and staged payload membership use the union of changed EN/note carriers, counted once per file. A legitimate note-only candidate would use changed_en0/note1/changed_files1; it does not get forced to manufacture an EN change. No contract claims a currently unfinished literary role is complete.

## Note census guarantee

Each accepted plan row must be a replace with before_present=True and after_present=True. Note rows must exactly match the fixed path/pointer/target/source tuple; actual old/new fields must both exist and be strings. Full UTF8 before/after hashes bind the entire note, not a snippet or appended tail. The census restores accepted changed EN/note values in a deep copy and requires the entire resulting unit equals its original baseline, preserving every other key, title, complete unit note, segment note, source/TID/order and lifecycle value. Missing and empty-string notes remain distinct. Extra/omitted/duplicate plan rows, unknown payloads, incorrect per-field counts or altered other carriers fail.

The original whole receiver later checks complete paragraph one-to-one order and invokes the existing pipeline's approved scoped QA exactly once. This candidate's tests do not substitute for that actual run. Nor does a complete-string hash judge the note's literary adequacy: the real independent final A must accept the complete after and its meaning.

## Tests performed

`python -B -X pycache_prefix=[historical staging path omitted] -m unittest test_scope_notes.py -v`

16isolated test methods passed, with multiple negative subcases. They AST-extract only configure/check_row/strict_count/census primitives from the exact code, never import the project or execute real prepare/apply/QA. Fixtures are synthetic contract shapes and tiny invented segment strings; no actual novel lines or target files were read.

Coverage: all three exact new scopes; shifted range and wrong paragraph count rejection; old V02 contract equivalence; exact note-count schema and distinct role identities; each permitted note+EN replacement; note add/delete/null and empty-vs-missing distinction; wrong pointer/target/source/hash/type; changes to another note/unit note/title/status/source binding; unselected/duplicate/no-op notes and wrong payload/counts; V09 EN-only rejection; unchanged AST of every other function and exact retention of old census body.

An independent reviewer may rerun from this directory using a **different fresh external pycache path**, e.g.:
`python -B -X pycache_prefix=[historical staging path omitted]<fresh-id> -m unittest test_scope_notes.py -v`

## Not proved or altered

- No future V09/V11/V12 P/C/A or contract has been pre-signed. Actual A may still require a different final candidate; an unsupported role/delta/anchor dialect must stop and receive its own narrow review rather than bypassing an existing guard.
- Existing retained-after, joint EN+note preservation and explicit supersession checks are deliberately unchanged. If a proposed note replacement conflicts with an already mandatory jointly retained note, this candidate does NOT silently waive that condition. The actual final A and existing evidence rules must resolve it; a genuine unsupported retention dialect would require a separately justified adaptation.
- Existing unit.notes presence rules remain unchanged (including the earlier V13-only missing-unit-note exception). No assumption about unseen target files was used to loosen them.
- Synthetic notes/census tests are not an integration run of the whole combined reader, actual single QA, installation or crash recovery. Existing ordinary in-process rollback is inherited, not upgraded into crash-atomic multi-file behavior.
- Scope/count compatibility is only for the exact newly named ranges and two note addresses. No arbitrary volume, PROJECT, metadata, title, source repair, note add/delete or M7 behavior is enabled.

Only files in this authorized producer directory were written. The candidate is now held stable for another real task's independent review.
