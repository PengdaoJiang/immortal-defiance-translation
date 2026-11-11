# V13 flat source-patch spelling: technical candidate

Author: `/root/continue_m6_correction/prepare_v13_anchor_compatibility`.
Formal writer remains `/root/continue_m6_correction`.
Status: candidate only. An actual independent technical review and the parent's decision are still required before application. This is neither literary P/C/A nor approval, reception or installation.

## Exact identities and change

- Assigned starting HEAD: `5966ee5bd85ee9765b7941f85cbea89a5aee46fc`.
- Delivery-observed HEAD: `893f09c00b1230a390e42bbbeee59f46cc02a2d7`. The parent confirmed this concurrent movement is known, for other work; no history replay or rebase was performed.
- Active `scripts/optimized_translation/combined_adjudication.py` before and after: 71,422 bytes, SHA-256 `034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2`.
- Candidate `combined_adjudication.py`: 74,278 bytes, SHA-256 `8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde`.
- `candidate.patch`: 3,839 bytes, SHA-256 `99bf45f64167b552d5ff5963f3889468da0cd80a8bb062d6b5bb6395f470fd10`; exactly 50 insertions and zero deletions in one active-file target. `git apply --check` passed, without applying it.
- Full artifact identities and the exact scoped frozen-input identities are in `identity.json`.

The candidate adds `_flat_patch_view` (49 lines) and one call immediately after the existing `_nested_base_view`. Only the returned in-memory dictionary gains `patch_ids: source_patch_ids`. It does not edit the frozen delta or its original spelling, hashes, paths, pointers or role IDs.

## Accepted gap and strict boundary

I inspected the actual five whole-volume P changes. Each has the complete flat paragraph/line/hash/target/base-revision/blob/bytes/SHA group, `source_patch_ids: []`, and neither `patch_ids` nor `base_target`. The original nested reader returns these unchanged, and the existing flat completeness gate then rejects the missing canonical spelling.

The new branch only runs when `source_patch_ids` is present, at least one recognized flat base identity field is present, and `base_target`, `source_anchors` and canonical `patch_ids` are absent. It requires the complete observed group, rejects additional source/target identity aliases and unsupported `base_*` fields, checks exact containers and scalar types, rejects boolean integers, malformed IDs/hashes, duplicate or empty patch IDs, and requires the change revision to match the delta revision.

Existing canonical flat, matching canonical/legacy dual patch spelling, nested, V04 and base-free legacy readers retain their existing behavior. This is deliberate, agreed with the parent: the patch does not impose a new global alias ban. A conflicting canonical/legacy patch alias still fails the existing source checks. The new branch does not accept partial or mixed variants of its own protocol; unknown shapes gain no new fallback or inference.

The existing complete-anchor gate and all later checks remain byte-for-byte unchanged: current A/P target-base bytes and SHA, current Git blob, exact target/source IDs, authenticated selected source paragraph/line/hash/patches, optional source-unit/critical-text identities, before/after and operation semantics, exact P/C/A locks and role independence, and complete accepted-pointer coverage. Historical revisions remain provenance, never an instruction to open old target objects. No responsibility, coverage, historical-target, native or source admission rule changes.

## Bounded proof and its limitation

`focused_tests.py` was run once as one bounded group: 12 test methods, 82 subcases, 38 tiny synthetic prepare calls, about 0.10 seconds. It did not run the old test suite. The five actual changes were used only for metadata normalization, with their frozen file identity pinned; they were never passed to real prepare or authenticated against actual source or target files.

The run covered actual five metadata shapes; baseline rejection and candidate acceptance of the synthetic gap; exact baseline/candidate plans and patches for canonical flat, matching dual aliases, nested, V04 and legacy neighbors; every required missing key; bad patch/base/source types; mixed and unknown identity aliases; bad source/target correspondence; wrong current file/SHA/blob/revision; conflicting patch aliases; role independence; complete pointer coverage; and before/operation rejection.

The first run had one test-instrumentation failure: test_02's read-path assertion included source evidence reads made while building the synthetic fixture. The production result and other 11 methods passed. I added a `read_paths.clear()` immediately before observing prepare, matching the existing nested-fixture technique. The candidate production code was unchanged. Only test_02 was rerun: 1/1 passed, two tiny synthetic prepare calls, about 0.006 seconds. The initial failure, exact cause and corrective result remain in `test-initial-results.*`, `test-correction.json` and `test-correction-results.*`. There was no second full-group run, and this report does not claim one all-green aggregate invocation.

## Not performed

No actual combined prepare, actual source-container read, formal QA, whole-scope sourcehash/cold admission, historical mirror, native build or mutation, formal reception/installation, literary judgment, old-original change, active-script change, commit or upload. No helper was spawned or contacted. All authored files and fixture temporary files stayed under this candidate directory; temporary fixture files were removed. P root, changes and A root still match their original scoped identities. The P root is 7,831 bytes (`91377d...b79956`); `changes.json` is separately 11,423 bytes (`23b843...07735`).

Remaining risk: this proves the narrow reader compatibility and affected synthetic boundaries only. It does not establish that the actual frozen P/C/A chain will pass real prepare or that any real candidate is ready for installation. Independent review and the formal writer retain those decisions.
