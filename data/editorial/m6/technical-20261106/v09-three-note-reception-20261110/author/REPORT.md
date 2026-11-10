# V09 1147–1162 three-note receiver candidate

Status: technical candidate only, pending the sole outlet's independent technical review and installation. Sole formal outlet: `/root/advance_translation_m6`.

- Base: `../advance-following-outlet-reception-20261110/receive_rolling_slices.py`, 37729 bytes, SHA256 `05f7ced79af8743f760276a29cfebf1eec430ba4eb6a7ff1b41f894f35aee026`.
- Candidate: `receive_rolling_slices.py`, 39034 bytes, SHA256 `c1f6dfd7f8a015f5db193be74825d98f23e523e1841e0579eda1c30c1dbe3572`.
- Minimal delta: `receiver.patch`. Five bounded edits: one literal slice registration, exact contract-field selection, exact contract guard, new-scope inclusion in the note guard even for zero-note inputs, and exact census branch. Only `check_scope_input` and `census` change. Inverting these five edits recovers every base byte.

## Narrow scope

Registers only `v09-1147-1162`, volume `v09`, first 1147, last 1162, previous 1146. Requires zero en changes, no title-change field, and exactly the following three ordered missing-to-complete-string `notes` additions:

1. `translation/en/units/SU-001147.json`, `/segments/48/notes` (P49).
2. `translation/en/units/SU-001148.json`, `/segments/13/notes` (P14).
3. `translation/en/units/SU-001160.json`, `/segments/24/notes` (P25).

No note wording or other literary draft was inspected, embedded or frozen. Actual P is not yet frozen. If its eventual frozen output differs from this exact notes-only scope, report the mismatch to the sole outlet and adjust only through its authorized technical review. This candidate does not establish any literary acceptance or permanent literary input.

## Preserved boundaries

All 25 old `SLICES` mappings are unchanged. All other function source bytes are unchanged. Existing branches in the two changed functions restore byte-for-byte after removing only the new-scope edits. Existing `b.need` calls remain; only two new exact-scope guards are added (93 to 95).

In particular, actual P/C/A identity and evidence readers, source/code identities, before/after hashes and payload checks, exact current HEAD and clean-index checks, complete source/TID/presentation/draft preservation, QA counts and existing pipeline rebind remain unchanged. `preflight`, `validate_qa`, `checked_totals`, `install`, `main`, the parser and fresh external pycache guard are byte-identical. The ordinary-Exception evidence-handoff rollback boundary remains unchanged; no crash/KeyboardInterrupt/power-loss atomicity is claimed. The combined reader, bridge and entry module hashes are unchanged in `VALIDATION.json`.

## Independent synthetic validation

Run `test_three_note_boundaries.py` using `python -B -X pycache_prefix=[historical staging path omitted]<new-never-existing-path>`. This script imports the candidate only under that guard and verifies the prefix remains absent. No old cache is read, created or removed by this run.

Final result: 113 synthetic cases passed: 3 positive cases and 110 required rejections. The independently constructed fixture contains 16 units, 995 English segments and 16 titles, all unchanged, plus three synthetic complete note additions. It also preserves pre-existing missing/null/empty/list/object/string note presence and complete unit notes.

Coverage includes exact note count and address selection, ordered scope, zero-note bypass, wrong operations and presence flags, duplicate/missing operations, hashes, empty/null/non-string notes, pre-existing selected keys, unselected notes, English/title/source/TID/presentation/status changes, census mismatches, previous-1146 boundary and already-counted/ambiguous boundary rejection. `VALIDATION.json` contains exact case results and function identities. Old-scope runtime suites were not rerun; exact inverse-delta and source equality prove the unchanged old code paths instead.

The scope-contract tests deliberately compile only the real prefix before final-A reading. `final_a_lock` and `role_ids` are unread `None` placeholders. There is no A file, A identity, role assertion or fake approval. This is not a full receiver preflight result. The final-A and role tail is unchanged and must consume actual locked originals later.

Real P/C/A prepare = 0; real QA = 0; install = 0; fabricated A artifacts = 0. No formal source/prose/lock/receipt/state/entry/index/commit/native/remote writes. Files are retained only in this new external technical directory; the formal helper is not replaced. No generalized registry, new gate, whole-library expansion or new literary input was introduced.
