# Candidate root-only write path

`write_steps.py` implements the existing reception, not a new acceptance layer.
It is candidate technical code awaiting the root's independent review. Nothing
executes on import. This technical task has not run any formal write operation.

The sole authorized root supplies exact objects and actual role/receipt IDs.
The writer allocates no IDs, writes no literary judgment, creates no task, and
does not commit or push. All four operations require an independently selected
request SHA, the actual sole-writer task ID, and explicit `--execute`:

```text
python -B data/editorial/m7/technical/final-reception/write_steps.py execute --request ACTUAL_DOMAIN_REQUEST.json --request-sha256 EXACT_REQUEST_SHA --writer-task-id ACTUAL_ROOT_TASK_ID --execute
```

This is an invocation envelope like the project's existing reception requests,
not a lifecycle registry or coordination service. All persisted paths are
repository-relative. Required common fields are exactly:

```json
{
  "operation": "install-successor",
  "writer_task_id": "ACTUAL_ROOT_TASK_ID",
  "expected_head": "ACTUAL_CURRENT_COMMIT",
  "execution_entry": {"path": "docs/workflow/continuation-20260919.md", "sha256": "EXACT_COMMITTED_ENTRY_SHA"},
  "code": [
    {"path": "scripts/novel_pipeline.py", "sha256": "EXACT_CURRENT_SHA"},
    {"path": "data/editorial/m7/technical/final-reception/check_current.py", "sha256": "EXACT_CURRENT_SHA"},
    {"path": "data/editorial/m7/technical/final-reception/write_steps.py", "sha256": "EXACT_CURRENT_SHA"}
  ],
  "before": {},
  "result_path": "data/editorial/m7/ACTUAL_SCOPE/ACTUAL_NEW_RESULT.json",
  "current_successors": [],
  "inputs": {}
}
```

The displayed uppercase labels are placeholders, never receipt/role identities
or runnable pins. `before` maps **every and only** output path to its actual
uppercase current SHA256, or `null` if absent. The result path must be new; it
cannot overwrite an original. Every input reference has `path` and exact
`sha256`, optionally `bytes`. A formal invocation pins the freshly selected
`expected_head` and the **existing** execution entry at that commit. Its current
section must name the same actual M7 writer as the explicit caller and request.
The exact committed entry and current physical bytes must agree. The short
transaction checks HEAD/authority before backups, after backups, after validators,
after its result write, and at completion. No permanent actor/host is hardcoded.
An unrelated commit before a formal attempt requires a fresh narrow request,
not historical literary re-review. The Python entry optionally accepts an
unchanged guarded `prepared=` object to avoid repeating the same preparation
when only this request/HEAD is refreshed. Changed relevant inputs still refuse.

## 1. Install explicitly selected accepted en groups

`current_successors` is the ordered list of already installed accepted groups
(initially `[]`). `inputs` has exactly `groups`, a nonempty list of *new* accepted
groups. Each new group has exactly these fields:

```text
delta               exact accepted proposed-changes.json reference
receipt_candidate   exact actual three-row TSV reference for this group
receipts            three real *_receipt_id fields and producer dossier_path
role_locks          producer, counter-reviewer, adjudicator: exact freeze refs
```

The existing generic pipeline receipt merger prepares the append in memory.
The existing selected-output/subject/independence validator validates each
group's actual M7 scope, three receipts and exact delta subject before mutation.
Frozen role roots, outputs and P -> C -> A correspondence are read per group.
The initially accepted two-operation chain remains unchanged; a later separately
adjudicated delta retains its own chain. An unadjudicated third operation is not
an input. No TID or number of operations is hardcoded.

Groups may use the precise M6 base or a known prefix produced by the explicitly
selected earlier groups. Every declared base-file hash and source anchor must
match that exact state. The complete union is simulated from the selected M6
members. Overlapping en targets, unknown prefixes, changed non-en fields and
unlisted current differences refuse. Original full-volume responsibility is
checked by restoring the exact M6 documents in memory, not rereading/re-signing
whole volumes. Source/research, metadata and existing notes remain unchanged.

There are no input or output whole-unit mirrors. For each exact base file, the
writer asserts that the complete JSON string token encoding the accepted
`before` occurs once, replaces that token once, and asserts
`parse(after_bytes) == existing_apply_content_changes(base, accepted_delta)`.
Every other original byte, including line endings, is preserved. Unsupported
encoding or repeated token refuses. The fixed baseline plus accepted delta
deterministically regenerates the bytes without a new storage dependency.

The transaction outputs are exactly the affected formal unit paths, the official
registry and the new result. In-transaction readback runs the actual existing
scoped unit QA and verifies every selected accepted local chain plus
all complete inherited M6 package subjects. It is not M7 MASTER acceptance.
This step must precede any canonical master freeze.

After successful installation, later requests carry that same group in
`current_successors`, with its exact delta, receipt binding and role roots:

```text
[{"delta": SAME_EXACT_DELTA_REF, "receipts": SAME_ACTUAL_RECEIPT_BINDING, "role_locks": SAME_REAL_ROOTS}]
```

This does not resubmit or re-sign the chain. It explicitly selects its existing
formal responsibilities for the current-target reader. Multiple new triples can
be appended in one transaction, or independent groups can be installed in order.

## 2. Render and freeze canonical artifacts/checksums

`inputs` has exactly:

```text
selection            exact genuinely finalized whole-book selection reference
selection_evidence   nonempty exact necessary already-adjudicated originals
artifact_paths       exact canonical artifact paths returned by current renderer
```

The root must supply the actual fully adjudicated scope, not this preparation,
an empty list, a draft, or a fabricated `whole-book` flag. No additional reader-
apparatus acceptance layer is introduced. This operation makes no new literary
disposition, and final QA must examine the actual originals and limitations.

Only the root's provided exact selection is installed; partial selection fails.
The original renderer produces canonical bytes and the machine checksum record.
The existing canonical validator and an independent fresh in-memory render then
compare the actual installed files. The result records actual source/target
identities, counts, current approval checks, file hashes and canonical equality.
It remains explicitly *not* final-QA or MASTER approval.

`before` contains selection, checksum control, every declared canonical output,
and the new result. This initial freeze path requires `build/master` to be empty
and every canonical file absent; it never deletes unrelated files or regenerates
an accepted/in-review master. This also avoids placing the existing transaction
helper's side-by-side rollback backups inside a directory whose canonical
validator correctly requires an exact recursive file set. Subsequent canonical
rebuild verification is read-only. A failed initial freeze restores all original
controls and removes only its newly created exact outputs.

Every selected external note origin in `placements[].source` is pinned and
watched, in addition to the explicit literary evidence. No global path lookup or
old job-tree replay occurs.

The render-specific witness also follows the current exporter's ordered
`placements[].parts[*].source` representation (at least two parts), validates
each source with the exporter's existing source validator, and guards every
exact origin hash. Source traversal now uses the exporter's one shared
`_master_placement_inputs(row)` iterator, including lookup-only `original`
sources, rather than another adapter-maintained source-field list.
Single-source placement remains supported. `origin_marker`
is not interpreted or rewritten by this adapter; the actual exporter handles
the existing marker protocol. Shared `master_note_text.py` and the offline
reader script are guarded from preparation through rendering/readback. This
adds no literary gate and does not change the core writer bytes.

`test_render_witness.py` adds seven passing isolated tests: single source, every
ordered-part origin, later-part hash refusal, invalid part-list refusal,
unchanged `origin_marker=False`, shared semantic-script drift, and lookup-only
original-file drift refusal without modifying the placement. No actual
selection, final A, master or approval is produced by these witness tests.

## 3. Receive actual final-QA control and its three receipts

`inputs` is exactly `{control: EXACT_APPROVED_FINAL_QA_REF,
receipt_candidate: EXACT_THREE_ROW_REF}`. The control is written by its real
P/C/A, not synthesized by the tool. `before` contains only `final-qa.json`, the
registry, and the new result.

Preflight checks its actual `M7/MASTER` chain and canonical governed subject.
After atomic installation, the real P's input manifest is checked against its
receipt `input_sha256`, exact source/current target, selection, checksum and
issue originals. Canonical bytes are re-read/rebuilt; the existing
`validate_local_master_artifacts` must return complete with all six checks and
the actual accepted QA chain. No MASTER gate decision is changed.

## 4. Receive actual MASTER control, separate receipts and gate

`inputs` is exactly `{control: EXACT_APPROVED_MASTER_REF,
receipt_candidate: EXACT_SEPARATE_THREE_ROW_REF, gate: EXACT_ROOT_GATE_REF}`.
`before` contains only `book-master-approval.json`, registry, delivery gate and
new result.

Complete actual final QA is required first. Gate changes are restricted to the
existing `local_master_accepted` decision and its one lock group; the original
validator checks the required exact three control locks. In the transaction,
`verify_final` checks distinct QA/MASTER receipt/output originals, both actual
producer input manifests (MASTER additionally binds approved final QA), fresh
canonical bytes, original final-QA and delivery validators, and the existing M7
milestone computation. The actual row must be `accepted`, not an invented PASS.

## Transaction/readback semantics

The existing `m5_bounded_freeze.output_transaction` makes all backups before
writes and independently restores all outputs on an exception. Input CAS and
immutable read guards are checked before and after backup preparation. All
writes use the existing fsync/replace byte writer.

The old guard is not blindly reset. Immutable inputs retain their original
signatures. Only explicitly declared mutable outputs leave that set; successful
outputs are bound to the **known expected new bytes**. On rollback, `os.replace`
legitimately changes their inode/signature, so restored outputs are bound to the
**known expected old hashes**, while all other inputs retain their original
signatures. Unexpected self/output/input drift is rejected. A cleanup failure
after commit is reported as `COMMITTED_BUT_BACKUP_CLEANUP_FAILED`, not falsely
reported as rollback; other incomplete recovery preserves the inherited backups
and reports `TRANSACTION_RECOVERY_REQUIRED`.

The compact in-transaction result retains the exact request, formal HEAD and
authorization-entry pins, code pins, output
hashes, old hashes, actual machine facts and a read-set digest—not another full
2,079-unit/whole-chain mirror. It is evidence of the actual operation, not an
independent literary verdict. Separate readback is available:

```text
python -B data/editorial/m7/technical/final-reception/write_steps.py verify-result --result ACTUAL_RESULT_PATH --result-sha256 EXACT_RETURNED_SHA --rebuild
```

It verifies exact current output bytes; with `--rebuild` it reconstructs the
actual corpus/current approval basis and canonical files through the original
validators. Historical output drift is refused rather than serving an old
result as current. A later legitimate registry append naturally makes an older
receipt-install result no longer an exact *current registry* result; its actual
history is retained, not rewritten or recursively made into a new dependency.

The exception rollback path is tested. Process death/power-loss recovery,
platform-wide filesystem guarantees and any real formal write were **not**
tested or certified by this preparation.

## Actual preparation checks, 2026-11-14

- `test_write_steps.py`: 14 isolated mechanics/authority/composition tests pass—expected poststate
  success, derived output success, prestate CAS rejection, exact output-set
  rejection/rollback, validator-failure rollback, unexpected output drift,
  byte-preserving replacement and repeated-token refusal; actual-entry caller
  rejection; formal short-window drift rollback; independent same-M6 en groups,
  a known-prefix group, overlapping-group refusal and unknown-prefix refusal.
  No synthetic literary
  tasks or formal receipts are created. The first rollback run exposed stale
  old inode signatures after successful byte restoration; the controlled old-
  hash rollback rebinding fixed this actual test failure, not the validator.
- Existing `test_adapter.py`: all 6 tests still pass.
- `preflight_successor.py` completed read-only against the actual selected
  receipt candidate SHA
  `0F53051FB0EBB4EC9E865ECB5C072351A2253173B4EC77C6508AF2623A2FED07`
  and actual final A freeze SHA
  `DE772B0A9B5EC14667BC4C75BFFBE6B0769379FA7431294CFF27B17FE36B4658`.
  The existing validator accepted the actual 0007/0008/0009 chain and exact
  `11FC8FFC...02BC7` subject. All three real freeze roots/outputs matched.
  The two uniquely asserted byte-preserving payloads were:

  | Formal object | Bytes | Exact after SHA256 |
  | --- | ---: | --- |
  | `SU-000920.json` | 19,239 | `64912248F193455A2EC62DCF4E24130B2F02B65422F0983C72ED9AB489C9CB57` |
  | `SU-001761.json` | 18,729 | `7CF9F4B5A7A6EDBB913355329A8DF68CC436B0A6A3535C29490EB7E9F05C1F50` |

  Official registry stayed exactly
  `26BE461205E6BFD65A060AF271D1B4A073E36266A148A565EE227C1B7123E67D`.
  The focused new preflight did not repeat source QA; the execution path still
  requires the full exact source reader and installed 116-paragraph scoped QA.

- The generalized version was subsequently run with `--source-and-compose`:
  the complete retained 2,079-unit/120,697-paragraph corpus and the original
  two operations' actual source IDs/lines/hashes were checked. The generic
  selected-group composer and actual receipt-union preflight both succeeded.
  Its exact prospective target tree was
  `2FDC1168B4BDE8F52F06AD1340D38C934DAA7A6FA3E42687FF01C42A226EDAC3`.
  The same after-file hashes above were reproduced byte-for-byte; registry and
  formal files were unchanged. This was **one** actual accepted group; the
  multi-group/prefix success tests were isolated mechanics tests, not an actual
  third literary chain or a formal installation.

No real canonical selection, final-QA/MASTER roles, real write transaction,
final-candidate rendering or M7 acceptance was manufactured or installed.
