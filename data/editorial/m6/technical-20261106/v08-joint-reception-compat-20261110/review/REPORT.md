# V08 SU907–922 joint-note/title receiver: independent technical review

## Decision

**APPROVE EXACT PINS, TECHNICAL ONLY. No revision requested.**

Reviewer: `/root/continue_m6_reading/review_v08_joint_reception`.
Sole formal outlet: `/root/continue_m6_reading`.

This approves the proposed receiver and its associated pure test artifact at the
identities below. It neither supplies literary C/A nor accepts, prepares, runs
formal QA on, or installs the real candidate. Actual complete independent C/A
and the existing one scoped QA remain necessary. No simulated real A was made.

## Exact reviewed identities

- Proposed receiver: 36,125 bytes, SHA256
  `6a71f2322c2a5f734653d5d891d6a630123f3e3ed9095789595aee25beb56d79`.
- Baseline external receiver: 32,996 bytes, SHA256
  `fe48d105fe388b3bfb3e0aa099ec507c78d565e5d7f48c08a5b86773de25fcd3`.
- Receiver patch SHA256:
  `b54001b95655898995fb0b88d1cc3301a43cd965c018235494fe4ead50dbf0f4`.
- Proposed `scripts/optimized_translation/test_note_reception.py`: 24,437 bytes,
  SHA256 `c03fc416f26170eac1ba4d3759666d43295a25df725bb1ca1ffdac068ed51ef2`.
- Combined reader unchanged:
  `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`.
- Scoped source reader unchanged:
  `73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3`.
- Bridge unchanged:
  `b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf`.

All nine author-manifest entries were independently checked for byte count and
SHA256. Both supplied patches exactly equal a freshly generated unified diff
against their stated baselines; no Git patch application was needed. The
combined/source/bridge worktree bytes also equal their selected Git bytes at
`41548298b4cc0b9d231711d9b5584b7ba5484ae0`.

The observation run saw HEAD
`854e8dbb005a9c7945475d525d6fd5325dbd0bf9`. Other scopes may advance it. All
16 selected current target files still exactly matched the selected snapshot
and observed HEAD. This review does not authorize later preparation against a
stale global HEAD. Existing preflight requires the actual current HEAD and
complete rebind at the time of use.

## Reviewed behavior and failure paths

1. **Bounded selection.** The only literal map additions are V08 907–922,
   previous 906; V04 289–304, previous 288; V06 538–553, previous 537. All 16
   previous maps are retained. The extra V04/V06 maps remain en-only. Existing
   V06 522–537 retains its exact one-title contract.
2. **One explicit note.** Only V08 accepts the exact selection
   `[{"path":"translation/en/units/SU-000914.json","pointer":"/segments/53/notes"}]`
   with `notes_additions=1` and one title. Other scopes reject the extra selector,
   a title field outside the established title scope, or nonzero note additions.
   A changed/extra selector, duplicate operation, noncanonical index, nearby
   paragraph, existing-key add, replace/remove, null or whitespace-only new note
   fails. The selected full note's hash, old missing key, and new present string
   are checked; the omission of that operation also fails.
3. **Whole-unit preservation.** Census inverts only accepted operations, then
   compares the entire unit. English before/after hashes are explicit. Existing
   complete notes, missing/null/empty key states, unit notes, titles, source/TID
   binding, segment order, presentation, other keys and draft status remain
   protected. New-note count is separate from en count and from changed files.
4. **Joint full English is retained.** The real first-frozen typed-note row has
   the complete unchanged en before/after and full new note in its inseparable
   documentary carrier. This is not the former en-no-op draft. Its retained en
   exactly equals the whole current target base. The existing reader requires
   all 14 body-delta pointers once, exact P/C input edges and bases, and explicit
   title selection with C's direct title edge. A cannot select only en, omit the
   note, or omit the declared title. The mechanical reader does not interpret
   prose conditions as literary approval: C/A must actually judge the complete
   combined carrier and its stated limits.
5. **Existing guards are inherited.** Independent AST comparison found every
   other receiver function, including the entire preflight, unchanged. Global
   contracts other than the three SLICES additions are unchanged. Exact current
   root/roles/source/pipeline/plan rebind, complete payload write-set identities,
   prepared tree and current worktree checks therefore remain. No broader
   adapter or combined-reader dialect was introduced.
6. **One QA, one file-set writer.** QA counts note and en paragraph operations
   separately from titles: 14 paragraph operations, 1 title, 15 total anchors.
   The changed install function retains every executable statement except
   explanatory proof/record text. It still consumes one payload per path and
   invokes the existing atomic file-set installer once, with no new QA call.
   A new independent synthetic case put en, note and title changes in one unit:
   all three shared one complete unit payload, with the note carrier's own en
   unchanged. No real installation was exercised.
7. **No stronger atomicity claim.** Ordinary-Exception exact-byte rollback is
   inherited. KeyboardInterrupt/crash/power-loss multi-file atomicity is not
   established. INTENT and RESULT remain outside that transaction; uncertain
   outcomes must be inspected before retry. Native remains not current and
   note additions remain unsupported there.

## Real-P structural observation, not a prepare or literary review

The root
`data/editorial/m6/v08/read-907-922-continuation-20261110/output-locks.json`
is exactly 7,875 bytes, SHA256
`7ff29d3cd7bea3bf9aa4882153e35518b8f01e0d0988628bc3e144f0ccd687fa`,
Git blob `dbf8d473f579e67c6f78d2c6a5300d6f2808dad0`. All four frozen children
were checked against the root and selected Git bytes, without changing them.

A separate standard-library, in-memory structural reconstruction from those
real P bytes checked all 14 body rows, the one title row, exact before values,
whole-unit base byte counts/hash/blob, target/source IDs, declared hashes and
the complete note carrier. It created no A, plan, QA, Git tree or target file.
If the actual final A accepts that complete candidate, the mechanical counts are:

- 16 units; 908 paragraphs; 10 changed target files.
- 13 en changes; 895 unchanged en paragraphs; 1 complete new note; 1 title.
- Before: 906 missing note keys and 2 present complete notes.
- After: 905 preserved missing + 2 preserved present + 1 new note = 908.
- 15 normalized operations = 14 paragraph operations + 1 title.

The inverse reconstructed every whole original unit exactly. Source ranges were
not reread: the author's already pinned bounded source observation and unchanged
source-reader identity were reused. This is not a bilingual full reading claim
or a new source/QA result.

## Verification actually performed and reused

**New independent execution:** 13 tests passed in `test-independent.log`, using
invented source/prose/role labels only and existing pure in-memory preparation
support. The cases cover same-unit payload coalescing; note/title omission;
resealed duplicate-note operations; old null/empty/same-string notes; empty and
Unicode-whitespace notes; malformed/nearby selectors; whole-unit extra-key,
source-ID and segment-order changes; a drifted full target base; note target and
source binding; boolean/missing QA counts; exact scope fields; and complete AST
comparison of unchanged guards/installer execution. Filesystem-writing and
standard tempfile helpers were patched to raise during these probes, so an
accidental switch to the disk fixture or installer could not write.

**New independent exact-byte audit:** `EXACT_INPUT_AUDIT.json` and
`exact-input-audit.log` retain the precise identities and conditional census.
All proposal artifacts, patches, real P root/children and scoped target bases
passed. No project imports were needed for that audit.

**Reused, not rerun:** the author's exact 39 passing focused tests: 13 new note
cases, 23 existing title/en-only cases, and 3 existing note/source cases.
Their retained logs and all relevant current reader pins were checked. Existing
support files were observed at SHA256
`667ce3440436467da2218a38ec059cd81570d19d334af68b7972869effa44b29`
(`test_title_reception.py`) and
`36e179688c6d6d6b27cd9d36ca6763bf722ee8af770c71d08b0b651e69e14449`
(`test_combined_adjudication.py`).

The author disclosed that its first three old tests briefly used the existing
Fixture's default `[historical staging path omitted]` directories and automatic cleanup, then reran those
same methods with existing pure `in_memory_prepare`. The final retained result
is pure. This was not a denied-read or security access event, and provides no
basis to inspect unrelated paths or expand this review.

Every project-import launch in this review used `python -B -X pycache_prefix`
with a freshly generated absolute `[historical staging path omitted]` prefix checked absent beforehand.
No cache directory was created or deleted. All review outputs, scripts and
logs are confined to this new review directory.

**Not performed:** full suite, real completed A inspection, real CLI preflight,
real prepare, formal scoped QA, real install/rollback, crash injection, native
build/sync, cold/full-book validation, all-history replay, or literary C/A.
The new product test takes explicit repository/receiver arguments and belongs
under the existing scripts test directory; retaining it does not require a
permanent proposal/H runtime dependency.

## Remaining boundary

There is no technical blocker for the exact reviewed proposal. The actual
literary chain is still pending independently. The formal parent alone decides
whether and when to retain/apply these exact bytes, then uses the real final A
and actual current identities through the unchanged guarded reception path.

This reviewer did not modify the proposal, formal repository, source, locks,
code, status, receipts, Git/index/ref state, or native state. No commit, upload,
helper spawn, peer contact or cache deletion occurred.
