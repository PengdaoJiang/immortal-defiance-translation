# Independent technical review: V13 flat anchor compatibility

**PASS, restricted to the exact technical candidate below.** No blocking code defect found. This is not literary approval, actual P/C/A reception, permission to apply, or evidence of installation. The formal writer remains `/root/continue_m6_correction`.

Reviewer: `/root/continue_m6_correction/review_v13_anchor_compatibility`, distinct from candidate author `/root/continue_m6_correction/prepare_v13_anchor_compatibility`. No helper was spawned or contacted.

## Exact review identity

- Fixed checkout HEAD and observed HEAD throughout both review invocations: `e87ecafe2c00697d2f956533750a9a41609488f2`.
- Active `scripts/optimized_translation/combined_adjudication.py`: 71,422 bytes; SHA-256 `034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2`. Its current bytes equal the explicitly pinned HEAD blob.
- Reviewed candidate `data/editorial/m6/technical-20261106/v13-flat-anchor-compatibility-candidate-20261111/combined_adjudication.py`: 74,278 bytes; SHA-256 `8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde`.
- Candidate patch in that same directory: 3,839 bytes; SHA-256 `99bf45f64167b552d5ff5963f3889468da0cd80a8bb062d6b5bb6395f470fd10`.
- All nine candidate child files declared by its identity manifest, and the three declared frozen input identities, were independently matched by byte length and SHA-256. The author manifest's historical HEAD observations were not replaced or re-signed. This review separately binds the unchanged active code to the fixed current review HEAD.

## Code judgment

I read the repository AGENTS rules, relevant optimized-entry guidance, candidate patch and full surrounding admission, identity, role, source-binding and content-application code. The patch reconstructs exactly from active and candidate bytes: one file, 50 additions, zero deletions. Read-only `git apply --check` passed; nothing was applied.

An independent AST comparison removes only the new `_flat_patch_view` definition and its one call immediately after `_nested_base_view`; the complete remaining module AST is identical to active. All existing role roots, selected direct evidence, P/C/A independence, accepted-pointer coverage, current target basis, source selection, before/after application, note semantics and plan construction therefore retain their code. No original gate was replaced with the adapter's type check.

The new function has no I/O or mutation. It returns an in-memory dictionary with the sole added `patch_ids` key. It enters only for the missing flat spelling with `source_patch_ids`, at least one recognized flat base field, and no canonical `patch_ids`, `base_target` or `source_anchors`. Once entered, the complete source/target/base group is mandatory. Recognized source/target aliases and extra `base_*` identities reject; revision provenance, target path/blob/bytes/SHA and source paragraph/line/hash/patch types are checked, with booleans excluded from integer fields. Duplicate or empty patch IDs reject. Source patch order and exact identity are subsequently authenticated against the selected paragraph.

Existing canonical, matching dual-patch spelling, nested, V04 and base-free readers bypass this new interpretation. This is deliberate preservation, not a new claim that all older mixed shapes are forbidden. The existing source checks still reject contradictory canonical/legacy patch assertions. Nested normalization already supplies canonical patch IDs, so the new call leaves its result alone. A unit hash alone still cannot replace the required paragraph hash on the new flat route. Historical base revisions remain provenance; this patch adds no historical Git read or restoration.

## Evidence read and bounded independent checks

I read the author's report, test source, original 12-method/82-subcase result with its one instrumentation failure, correction record, and successful one-method correction. That evidence is useful but is not relabeled as one clean aggregate invocation. The production candidate was unchanged by that correction.

The actual V13 P `changes.json` was used only as a metadata document: 11,423 bytes; SHA-256 `23b843a9bfb3ebe7ed9c393ecbc62ab4fa086d870789f40e688cf9310c207735`. All five records contain the complete observed flat group and `source_patch_ids: []`, with neither `patch_ids` nor `base_target`. Each new view equals the original plus `patch_ids: []`, with the original dictionary unchanged. No actual source-container or actual target document was opened to exercise these records, and no literary judgment was made about their text.

The independent `reviewer_tests.py` imports only the repository's reusable, explicitly fake one-unit/two-paragraph fixture, not the author's test module or any test suite. The additional checks intentionally use a nonempty ordered synthetic patch list, an unavailable historical revision, and adversarial cases close to the new branch:

- Active/candidate/patch identities, nine locked children, three scoped frozen inputs, exact patch reconstruction, AST minimality and non-applying patch check.
- Five real metadata views only.
- Old reader rejects the missing spelling; candidate accepts it with the same normalized changes, role IDs, target output bytes and source-read size as the old canonical route. Exact original delta evidence remains in the plan; fake originals remain byte-for-byte unchanged.
- Reordered nonempty patch list, unit hash masquerading as paragraph hash, wrong source line and wrong paragraph binding reject.
- Missing legacy patch key/blob/revision and mixed `base_commit`, `target`, or `source_ids` reject.
- Canonical, source-anchor and base-free helper inputs bypass unchanged; the nested view remains identical and is not reinterpreted.
- Spoofed C-to-P identity, pending A hold, duplicate accepted pointer, incorrect current target SHA and incorrect current Git blob reject.
- No historical Git calls, recursive history reads or whole admitted-container Snapshot reads occurred in the successful synthetic route. Synthetic selected-range files were tiny local fixture inputs, not repository source containers.

## Review-fixture correction, preserved rather than hidden

The first review invocation passed the identity/minimality method and the actual-five metadata method. The other five methods encountered 13 instances of one fixture-construction error **before any prepare call**: I changed fake paragraph patch IDs after the reusable fixture had sealed its synthetic admission, then called its guarded evidence method against that stale synthetic identity. The production guard correctly rejected this.

The fix recomputes the tiny synthetic paragraph identity before resealing its fake index/admission. No production guard or candidate was changed. Only the five affected methods were then run: 5/5 passed, 13 subcases, 18 tiny synthetic prepare calls, zero failures/errors, about 0.048 seconds including runner overhead. The two already-passing methods were not repeated. Across the two invocations, all seven intended methods have successful coverage; there was no all-seven clean invocation. Raw initial failure, exact original test-source identity, cause, correction and selected successful result remain in this review directory.

## Limits and next permitted use

This result supports only the reviewed compatibility patch. It does not establish that the actual final V13 chain will pass real preparation or scoped QA, that its full subject/scope assertions are satisfied by real selected files, or that its literary candidate should be installed. Those facts remain with their actual domain originals and the sole formal writer's authorized next step. The synthetic role/acceptance cases and unchanged-code proof do not substitute for real chain authentication.

No actual prepare, formal QA, real source-container read, sourcehash, cold admission, full-suite run, history replay, native operation, formal reception, installation, active-code change, old-original change, commit, upload or publication was performed. Review-owned files and temporary fixture writes stayed under this review directory; fixture temporary files were removed. No new full-book object, corpus copy or persistent coordination mechanism was introduced.

The exact reviewed files and test artifacts are locked in the adjacent `identity.json`. Apply only this exact candidate if the parent chooses to proceed; a materially changed candidate requires a new scoped review.
