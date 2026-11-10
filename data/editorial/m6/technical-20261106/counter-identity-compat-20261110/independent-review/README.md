# Independent narrow review: frozen counter identity compatibility

Reviewer: `/root/continue_m6_translation/review_locked_counter_identity`.
Date: 2026-11-10 UTC.

## Result

PASS for the exact technical change below. No integration blocker found within the reviewed scope. The parent may integrate this candidate's narrow C-root identity compatibility change against the pinned base. This does not grant literary approval, confirm a real final A, certify actual preparation/scoped QA, or authorize installation.

Only this review directory was written. No candidate, repository file, frozen original, source/target, status/receipt, Git state/remote, or native state was modified. No delegation or peer exchange occurred.

## Exact reviewed identities

| File | Bytes | SHA256 |
| --- | ---: | --- |
| `counter-identity-compat-20261110/combined_adjudication.py` | 28254 | `d79ef45600a4ce75aa57fd5d70ced6326b656c5a99792c87e27770ff67869001` |
| `counter-identity-compat-20261110/combined_adjudication.patch` | 4437 | `46d6be4d846c6578a538a6b7f1eef68524bb49e559bb548ff358ebf4b6433130` |
| `latest-main/scripts/optimized_translation/combined_adjudication.py` | 26259 | `96d3898bc905b61fbe5b0d24235489dec82a2d31f309c5a727b053c7da06821a` |

The locally rederived unified diff is byte-identical to the submitted patch. The candidate and base identities were verified before import and again at the end of the test process.

## Review performed

Read `latest-main/AGENTS.md`, optimized entry README, `docs/workflow/optimized-translation.md`, the combined-A contract, the complete submitted diff, the candidate implementation and the relevant `Snapshot`, strict JSON and direct-row readers. Read the author's README, test source and real-root report. Did not rerun the author's 24-test suite or a whole repository suite.

The change leaves generic `_id` unchanged. `_role` invokes the new helper only for C roots. `_counter_lock_id` (candidate lines 55–71) recognizes `worker`/`producer` only when the exact schema and role are present, requires both exact task-shaped aliases and distinct P/C values, and requires every present canonical spelling to agree with the external component identity. Empty/null/conflicting canonical fields cannot be bypassed by a good alias. A malformed or unknown alias protocol cannot fall back to canonical fields.

`_counter_producer` (lines 74–79) independently binds the producer identity and checks both upstream-root spellings, if present, against the selected P root by path/bytes/SHA. The alias protocol requires `exact_producer_root`. The unchanged line 215 additionally requires that exact P root in the locked C input manifest. An explicit pointer is not a substitute for the locked input edge.

The existing nonempty externally selected P/C IDs and per-component three-distinct-P/C/A check remain before role loading (lines 207–215). The real final-A status/author statement, output hashes, selected direct edges, delta ownership, admitted source/base/anchor checks and exact target-before application remain active. No global identity normalization, source-index/pin relaxation, native access, or acceptance/install path was introduced.

Compatibility scope is precise: canonical readers retain their pre-existing schema behavior. This patch is not a new universal schema validator. Unknown schemas/roles cannot enable the new aliases; neither `worker` nor `producer` can supply a missing canonical producer/delta/adjudicator identity. Syntax alone is not proof of a task's real execution; the caller must still select the actual frozen component and final A through the existing formal outlet.

## Independent executed checks

`test_independent_identity.py`: **9/9 methods passed, 0.057 seconds**, first and only run. The methods contain a limited targeted matrix; these are not a second full protocol suite.

1. Read and hash the two real frozen roots and six locked children, exactly eight files totaling 216993 bytes. Parse both roots through the candidate reader. Check all four rows of C's `complete_locked_P_chain` against the selected exact P root and its three outputs, including full input-lock identity. Check canonical IDs in the real C input and the canonical P delta. Recheck all eight original files unchanged.
2. Differentially compare the pinned base and candidate on canonical synthetic inputs, both without an upstream pointer and with a matching pointer/uppercase hash. Entire plans and payloads agree except timing/read counters. Then test one alias component in either position with canonical `counter_task_id` or `task_id`; exact payloads, normalized provenance, unchanged fixture bytes and no-approval flags remain correct.
3. Reject unknown alias schema, inexact role, partial/null aliases and conflicting/null canonical fields even alongside valid canonical declarations.
4. Reject incorrect externally selected P/C IDs and every P=C, P=A or C=A collision.
5. Reject a conflicting second upstream pointer, a wrong P-root hash in the locked C input despite the correct explicit root pointer, and missing `exact_producer_root`.
6. Reject missing C-root identity despite correct IDs and a completion flag in the input manifest.
7. Reject aliases as replacements for generic IDs and producer-root, producer-delta or adjudicator IDs.
8. With alias identity checks satisfied, still reject unfinished A, false A confirmation, wrong source hash, wrong source line/anchor, stale target before-value and an unstated selected C input edge.
9. Assert exact isolated module paths and pinned code identities, `-B` active, and the external unique pycache prefix still absent at completion.

Synthetic tests reuse only the repository's small synthetic `Fixture`, not the author's added tests or real source/target content. No real final-A document was fabricated, selected or read. The actual P/C disk reader disallows all reads outside its eight-file allowlist and all Git operations. The real P delta's 25 changes were counted and identity-checked mechanically, not re-adjudicated.

## Loading and boundaries

The actual supplied guard is under the nested physical path `H/three-slice-reception-independent-review/reject_legacy_pyc.sh` relative to the outer integration directory. From that outer directory, the launch ran the guard against the absolute `latest-main` path, verified a new external `[historical staging path omitted]...` prefix did not exist, and started `python -B -X pycache_prefix=...`. `launch.txt` records the exact values. No cache was deleted or changed. Synthetic temporary files were confined to this review directory's own scratch subdirectory.

The real C root is 3326 bytes, SHA256 `5876b8a8a4dcd26de055639d87dfbb41494a7b00ac6909389dc95099384b91ee`, with exact schema `m6-independent-counter-review-output-locks-v1`, role `independent C`, worker `/root/continue_m6_translation/review_v06_continuous_slice`, and producer `/root/continue_m6_translation/produce_v06_continuous_slice`. Its exact P root is 5210 bytes, SHA256 `9aa5966154589bab03e6125d5e7710d21bac5d4f5e1eb65686af6b6591091294`.

The real read was disk-only, not a Git-tree authenticity claim. No real source/target files, old historical chain, real final A or source index were read. No real prepare, scoped/full QA, cold admission, source rebuild, native operation, installation, status/receipt write, Git command, remote operation or extra gate occurred. Real final A completion and the parent's later exact prepare/scoped QA remain pending outside this review.

## Artifacts

- `README.md`: complete review and limits.
- `test_independent_identity.py`: independent targeted tests.
- `targeted-checks.log`: executed passing test output.
- `REAL_LINK_CHECK.json`: eight exact real identities and C→P edge result.
- `CHECKS.json`: executed check summary and code pins.
- `launch.txt`: actual guard and fresh prefix.
- `rederived.patch`, `diff-validation.txt`: independent patch equality check.
- `ARTIFACTS.sha256`, `ARTIFACTS.bytes`: all final non-manifest deliverable identities.
