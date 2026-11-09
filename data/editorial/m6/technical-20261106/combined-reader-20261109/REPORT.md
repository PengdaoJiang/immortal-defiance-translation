# Combined reader candidate: technical delivery

Scope: additive narrow final-A reader plus one-or-two-component provenance. Repository
baseline inspected: `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`. All authored files
are in this separate candidate directory. No repository files, frozen evidence,
formal units, runtime, receipts, continuation, Git objects/index/refs or remote
state were written by this task.

## Deliverables

- `combined_adjudication.py`: pure preparation helper. Parent may copy it into
  `scripts/optimized_translation/` after independent review.
- `entry-dispatch.patch`: small optional normal-entry dispatch patch. Old single-A
  helper remains unchanged; new format calls the additive reader with the exact
  externally authenticated source index. The normal entry still calls existing
  scoped pipeline QA and existing plan-bound tree preparation afterwards.
- `test_combined_adjudication.py`: 56 small synthetic tests.
- `test_existing_single_protocols.py`: 2 synthetic V08/V12-style branch tests.
- `CONTRACT.md`, `combined-A-example.json`, `combined-A-inputs-example.json`:
  explicit factual contract and clearly marked illustrative placeholders, not
  sign-offs or evidence. The actual A must supply its own work and confirmation.

## Verified behavior

- At most two explicit frozen producer deltas; each component retains its exact
  producer, counter, own P delta and accepted `/changes/N` provenance. No merged
  delta, copied whole-unit payload in A, reassignment or re-signature.
- Actual old/local `files`/`outputs` variants and observed V05
  `counter_task_id` are supported. Conflicting identity aliases are rejected.
  Null future C/A fields on a P stay null and confer no approval.
- Each real P/C/A chain has three distinct identities. An actual role may be
  reused across components without requiring invented additional people.
- P/C roots and their own direct output artifacts are verified. The C input
  manifest must explicitly bind the exact selected P output root. The observed
  V05 C `input_freeze_ref`, when present, must agree too.
- Selected `direct_P_C_inputs` rows must occur with exact byte identities in the
  corresponding role's frozen input manifest. Unselected historical paths are
  never opened. Selected paths are tested before reads, rather than treating
  arbitrary A-supplied paths as verified role inputs.
- A outputs, exact current target bases, both admitted source original edges and
  explicit current interface edges are bound into the plan. Existing global
  source uncertainty and legitimate alternatives are not cleared by empty local
  candidate blocker lists.
- Only `translation/en/units/SU-NNNNNN.json` bases and segment en/notes changes
  are allowed. Complete component selection, no duplicates or overlap, exact
  target/source IDs, source paragraph/unit/patch identities and typed before
  content are checked. Notes retain missing/null/empty distinctions through the
  existing canonical content operation helper.
- Legacy V02 hashes absent from P deltas are mechanically derived from the
  authenticated selected source rows. Explicit hashes and observed nested V05
  `source` text/selector/hash/patch and `target_baseline` identities must agree.
- Unknown source index identities, changed direct inputs, author confirmation
  gaps, unfinished A, blocking A requirements and externally hashed plan
  tampering are rejected. Git remains sole literary authority. No native calls,
  projection updates or UNKNOWN-to-approval conversion occur.

## V03 follow-up and unsupported V04 boundary

The observed V03 root/delta `task_id` spelling is supported without changing the
frozen original. A single actual P/C component is valid. Each paragraph_id,
source selector, source line, critical text/hash and patch IDs must match the
selected source row and current base source binding. The original has no TID;
the reader derives that exact unchanged current base segment's TID after
verifying source correspondence. Conflicting explicit TIDs or ID lists reject.

V03's exact target descriptor reader/revision/path/bytes/SHA is checked against
A's explicit **current** target base. The observed reader must be `git-show` and
the revision a full commit-shaped identity. It is retained as provenance only.
The reader never opens or requires that old Git object, even if unreachable.
Plan `historical_target_provenance` records original descriptor, current Git base
identity and historical_object_read=false. Tests forbid any old Git call and
check both unavailable old revisions and repeated descriptors.

Unimplemented V04 source_anchors/per-change base_git_revision/base_file_* fields
are explicitly rejected, with negative tests, rather than silently accepted.
V04 adaptation is not included or claimed in this version. The contract now
consistently says exactly one or two actual components. The entry patch is
unchanged and supports the same format for the single-component V03 A.

## Tests actually run

From this candidate directory, with bytecode writing disabled:

1. `PYTHONPATH=../latest-main/scripts/optimized_translation python -B -m unittest -v test_combined_adjudication test_existing_single_protocols`
   PASS, 58 tests. See `tests.log`.
2. Existing `test_content_changes.py`: PASS, 11 tests. See
   `existing-content-tests.log`.
3. Existing `test_notes_adjudication.py`: PASS, 5 tests. See
   `existing-notes-tests.log`.
4. Candidate Python syntax and patched entry syntax: PASS.

Total: 74 tests passed. The synthetic fixtures run the actual existing
`scoped_source.read`, including selected range/content hashes and source-basis
checks, using a deliberately synthetic external index pin/basis in tests only.
They do not replace that reader with a permissive mock. A corrupted worktree
source range and mismatched admission/index both reject. Historical sentinel
paths fail if read and were not touched.

The actual external `pinned-source-index-v2.json` SHA was independently checked
as `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`.
Read-only structural inspection covered the actual V02/V05 variants and V03
original P/C/delta identity fields. One bounded V03 source record was inspected
for its source_line field. This is not literary reading or new acceptance.

## Not run / limits

No actual combined final-A preparation, scoped whole-candidate pipeline QA or
Git tree creation was run: the actual final As and a parent-created exact commit
holding their frozen artifacts are still required. No full-corpus/cold import,
recursive history revalidation, native rebuild/replay or remote action was run.
The entry dispatch patch is supplied and syntax checked, not applied. Parent
must review/integrate the code, commit the exact current frozen artifacts under
its sole formal authority, then run ordinary prepare/QA against that commit and
retain the external plan hashes. Technical success does not accept or install
any literary candidate.

This is a narrow observed-protocol reader, not a general schema resolver. It
supports segment en/notes and at most two exact delta components; binding,
source, title/unit-note schema evolution and arbitrary inherited path migration
remain outside it. Scope completeness and the A's actual literary reading and
dispositions remain facts of the selected originals, not conclusions created by
software booleans. Plan recheck reuses the existing bounded current Git identity
check and independently retained plan SHA.

## Code identities

- combined_adjudication.py:
  `0b2ffdc7351b048d5d020efb785b925def563e9ed34e7f34e409b66cf1150d9b`
- test_combined_adjudication.py:
  `3bfcc1e49f794e29235fb3b07f38db76aea89b31e7c589643bded814738e7754`
- test_existing_single_protocols.py:
  `2f38c837b847536a38b8c277262b717428b54ce6b756b863ee4baf6491b748d3`
- entry-dispatch.patch:
  `aac29f1ee88f8d90c1de1beda3402233e83e4743a86cbbc5ec03c2ec136f70e8`
