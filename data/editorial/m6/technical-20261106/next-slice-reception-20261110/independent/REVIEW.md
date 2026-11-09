# Independent next-slice reception review

## Decision

**One P2 finding: the original launch does not authenticate the executing cached Python code.** Do not rely on `-B`/`sys.dont_write_bytecode` alone. The smallest reproduced mitigation is a fresh Python process with bytecode writing disabled and a verified nonexistent external `pycache_prefix` selected before any project import, retained through the later pipeline import. No helper/project edit, cache deletion, permission change or global setting is needed for that launch constraint. Re-run the actual externally pinned check under that constraint before installation.

The helper's remaining bounded reception logic has no identified installation blocker in this review. This is conditional technical review, not literary acceptance, an actual successful final-A preflight, or authorization for installation.

## Reviewed identities

Home: `[historical staging path omitted]`.

- Helper `receive_next_slice_20261110.py`: SHA256 `3fa798e4cc865a6e2d230342a3ca4cf450980be2e1c9c7c4a3264613a794eff4`.
- Author tests `test_receive_next_slice_20261110.py`: SHA256 `f694ce026fa366dbe4f8db6567fa90b7c6e49f4aa2cd01908417962c680e132e`.
- Manifest `receive-next-slice-artifact-sha256-20261110.txt`: SHA256 `1601bd3ec40721902d61ffa0cade1f5b72cd00bae79035b1ffd8982bb0b9cb24`.
- Every one of the manifest's five artifact rows passes `sha256sum -c`.
- Initial read-only project observation: HEAD `9e0f06d725e13e3d09f9963933c8a3cacdbf0f85`, clean tracked worktree/index, current actual cumulative summary **315 units / 18101 paragraphs / 404 en changes / 1 complete-note addition**.
- The authorized parent advanced the project during the review. The final complete bounded test run began and ended at HEAD `539a417d5e2e5ac51d5c77f6b0cf654404b48475`, clean tracked worktree/index. Its index SHA256 and complete `show-ref` SHA256 were unchanged. Exact values are in `test-results.json`.

Read the current AGENTS, optimized entry/combined-A contracts, complete helper and tests, and the relevant `Snapshot`, source-reader, recheck, entry authentication, prepared-tree and atomic writer implementations. Did not read the whole historical record or scan/revalidate the literary corpus.

## Finding F1: cached code can bypass the source-only correspondence check (P2)

Locations:

- `receive_next_slice_20261110.py:20–24`: disables bytecode **writing**, then imports project modules normally.
- `receive_next_slice_20261110.py:226`: compares the pinned preparation's pipeline-code record with `verify_pipeline`.
- `receive_next_slice_20261110.py:291`: imports `scripts.novel_pipeline` normally at installation time.
- `latest-main/scripts/optimized_translation/entry.py:13–20`: `verify_pipeline` hashes the current `.py` files and checks their tree membership. It does not establish which `.pyc` bodies Python already executed.

Python's `-B` and `sys.dont_write_bytecode = True` do not disable reading a timestamp/size-valid existing `.pyc`. Existing cache directories are present in the actual checkout. No claim is made that any real cache is wrong or hostile.

The bounded benign reproduction copied the **exact helper bytes** into a disposable synthetic layout beneath this review directory. A trusted synthetic `mainline_bridge.py` declared `ORIGIN = "authenticated source"`. A matching-header cache declared only the harmless alternate marker `ORIGIN = "unauthenticated cached code"`. No other action was in that compiled body. Loading the exact helper in a fresh `python -B` subprocess produced the alternate marker while `dont_write_bytecode` was true and trusted source bytes remained unchanged. Source-only hash checks cannot distinguish that execution from the source body. This is relevant to both the initial project imports and the later normal pipeline import.

Reproduction and mitigation: `test_independent_review.py:222–257`, test `test_source_only_authentication_does_not_prevent_cached_code_execution`.

The same untouched synthetic helper invoked in a fresh process with `-B -X pycache_prefix=<verified nonexistent external prefix>` produced **authenticated source**, ignored the old cache, and left that prefix nonexistent. Selecting an empty fresh prefix before imports and keeping bytecode writing disabled is therefore the smallest tested process-local fix. The prefix must remain fresh through the entire check/install process. Existing caches need not be touched. This review does not require a broader interpreter or security refactor.

## Confirmed reception properties

- Exact expected HEAD; tracked/index clean-state checks; safe Git environment without replacement objects; explicit fresh external output/preparation destinations; no pre-existing reception addresses (`helper:206–217`).
- External SHA256 pins for PREPARED, QA, plan, actual scope and totals; strict JSON duplicate/nonfinite rejection; exact current final-A evidence correspondence and actual role-ID list (`49–94`, `218–230`).
- Complete actual adapter rebind compared canonically against every plan field except the strictly typed variable observation fields `read_bytes` and `prepare_seconds` (`190–197`, `231–232`). Payload write set, all payload bytes/current-base blobs, prepared-tree change paths and payload blobs are checked (`233–251`).
- Full ordered eight-unit inverse preservation. Every semantic field outside the exact accepted en pointers must be identical. Segment-note absence/presence and complete existing note values, full unit notes, title/source/TID/presentation/status and segment-array structure are preserved. Extra en changes, duplicate/missing operations, out-of-scope operations and status promotion reject (`97–134`). The adapter rebound payload comparison is essential: census by itself checks the pointer set and preservation, not literary approval of replacement strings.
- Scope counts are derived from the checked before/after inputs rather than frozen P proposal constants. All scope/QA/totals counts reject bools, floats, strings and nulls. QA covers all eight ordered units, positive exact paragraph censuses, complete translated draft units, zero errors/warnings, and literal boolean validation-only/nonapproval flags (`72–94`, `137–157`, `244–245`).
- The actual current summary is checked by a pinned continuation identity and one primary summary, all four current totals and its rounded full-book percentage. Only the selected uncounted rolling boundary is replaced. The other slice, V04 limitations and all nonselected text are preserved. Both synthetic installation orders and actual current315 pure-string updates pass (`160–187`). No proposal was treated as final accepted evidence.
- Only explicit `install` writes project payloads. It rechecks HEAD, exact plan, scoped current bytes, clean tracked/index prestate and fresh reception destinations immediately before the existing writer. Verification checks exact installed bytes, all eight semantic unit states, protected originals and all unexpected tracked changes (`265–300`). The write map cannot include other units, M5/governance/source/metadata/code edits.
- No helper staging, ref updates, commits, native synchronization, cold/fullbook admission/QA, publication, remote operations or permission changes are present. Default `check` adds no writer call. Its stale-HEAD runtime failure was verified with no operation directory or project/index/ref changes.

## Existing writer and recovery boundaries

`latest-main/scripts/novel_pipeline.py:20544–20582` is the existing file-set writer, reached through `20678–20683`. On ordinary exceptions, including verifier failure and a failure partway through replacements, tests confirm restoration of existing bytes, removal of newly installed files, and removal of temporary files.

It is not a multi-file filesystem transaction. Specifically:

1. The handler at `20572` catches `Exception`, not `BaseException`. A synthetic `KeyboardInterrupt` injected before the second replace left the first file updated and the second file original. This is a cancellation/termination boundary, not an ordinary-exception rollback guarantee. No real file was interrupted.
2. Parent directories created by the writer may remain empty after rollback.
3. Helper `289–290` creates the external operation directory and writes INTENT before handoff/install; those remain on a subsequent failure. Existing operation/reception addresses require inspection rather than blind retry.
4. RESULT is written at `303`, after the formal payload transaction succeeded. Failure writing RESULT would not roll the formal payloads back. Inspect exact current files and INTENT before deciding whether reception occurred.
5. The helper does not roll back independent concurrent writers' nonpayload changes or provide crash/power-loss recovery. Its sole-writer assumptions remain necessary.

These are existing operational boundaries, not a request to change the writer in this scope. Avoid cancellation during replacement and inspect uncertain outcomes explicitly.

## Tests and limitations

Final bounded run: **28 tests passed: 15 unchanged author tests plus 13 independent tests**, including subcases covering both slices and all their scoped units. `test-results.log` and `test-results.json` retain results. The unchanged author tempfile test was redirected into this review directory; all test writes stayed here. The helper and project were not edited.

Independent additions cover all-unit inverse mutations, every relevant QA boolean, missing/duplicate file coverage, current actual315 totals and exact nonselected-text preservation, plan observation-field exclusions, duplicate/nonfinite JSON, path/symlink rejection, actual stale-HEAD check-mode failure, existing writer success/ordinary rollback/interruption boundaries, write-call confinement, and the benign cache mismatch plus its fresh-prefix mitigation.

No real final A was invented, altered or treated as accepted by these tests. No entry prepare, scoped validator, corpus QA, cold check, source build, formal helper installation, Git mutator, native operation, remote operation or M7 work ran. Parent later reported a successful actual V03 check, but that was not run or independently certified here. A real final-A end-to-end check under the fresh-prefix launch constraint remains the parent's step, with the exact retained current pins and unchanged prestate.
