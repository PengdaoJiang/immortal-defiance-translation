# Narrow combined A contract

Examples: `combined-A-example.json` (final output-locks) and
`combined-A-inputs-example.json` (its one locked input manifest). They are
illustrations with explicit placeholders, not evidence, not valid input and not
prefilled author attestations. V05 uses its actual analogous old6/local1 paths
and role IDs. Never copy or rewrite the P payloads or frozen P/C originals.

Final output-lock `/format` is exactly `combined-final-adjudication/v1`.
`/status` is exactly either:

- `completed-final-literary-adjudication; exact selected candidate accepted; not installed`
- `final-A-accepted-exact-candidate-with-stated-limits-ready-for-root-formal-reception`

Only the actual A records its own `/author_confirmation/confirmed_by`,
`complete_effective_assigned_P_C_chain_read: true` and
`actual_final_literary_adjudication: true` after personally doing the work.
These fields record the A's statements, not conclusions of this reader.
If unfinished, keep its real status and requirements; the reader must refuse it.

`/candidate/components` names exactly one or two actual P/C pairs.
V03 uses one actual pair and its original17 delta, without fabricating another
source; V02/V05 use the two actual original/local pairs. Each references the
original P output root, C output root and P changes.json by exact byte identity,
and selects each `/changes/N` exactly once. The C locked input manifest must
name the exact selected P output root. P/C `files` and `outputs` lists are both
supported without rewriting them. Null future C/A fields on P are not approval
and do not affect reading the actual frozen producer's identity.

The observed V05 C spelling `counter_task_id` is read as its actual C identity;
conflicting aliases are rejected. `files` and `outputs` are both accepted.
Nested V05 change `source` and `target_baseline` fields are explicitly checked.
The helper accepts exactly one or two components, with distinct P/C/A IDs within each
real chain. It does not invent extra people when an actual role is validly reused.

The A input manifest directly records `target_bases`, both authenticated
`source_inputs`, `interfaces` and `direct_P_C_inputs`. Each selected row in the
latter must occur in that component's corresponding locked role input manifest.
For old C, its exact P input-lock row is a valid selected direct input. This does
not recursively promote the P's historical inputs into current requirements.
Current source/interface/base identities remain independently explicit in A.

The zero counters and empty `/candidate/pending_requirements` and
`/candidate/unresolved_holds` mean only that this exact candidate has no blocking
A requirements. They do not waive inherited source uncertainty, notes,
disclosure limits or legitimate competing renderings. The actual readable A
must retain and explicitly dispose of all relevant limits and prior objections.

Ordinary prepare requires the exact already authenticated
`pinned-source-index-v2.json` SHA256
`9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`.
Old changes omit paragraph hashes. The reader mechanically binds their exact
source IDs to selected authenticated source rows; explicit hashes, where
present, must agree. It never edits P or invents a literary judgment.

## Observed V03 original reader

V03 delta/root `task_id` denotes its actual producer. Original changes use
`paragraph_id` and a `source` selector rather than a source-ID list, and have no
explicit target-segment ID. The reader requires the same actual paragraph ID in
the selected source record, explicit selector and current target segment, then
derives the unchanged TID from that exact current base segment. Explicit TID or
additional source-ID fields, when supplied, must agree. Source line, text,
critical hash and patch IDs are checked; unsupported extra source-reader fields
are rejected.

The observed `target` dictionary has exactly `reader: "git-show"`, `revision`
(a full 40-character commit identity), `path`, `bytes` and `sha256`. Its path,
bytes and hash must match A's explicit current `target_bases` and current Git
blob. The old reader/revision remain historical provenance, not executable
instructions or runtime dependencies. No old Git object is required or read;
`historical_target_provenance` records the exact original descriptor, current
base evidence and `historical_object_read: false`.

## Observed V04 original and local source/base reader

V04 retains the actual original16/local1 P/C components. Changes use a string
`target`, `sourceIDs`, and exactly one `source_anchors` row with exactly
`source_paragraph_id`, `source_line`, `critical_sha256` and `patch_ids`.
Every value must agree with the one selected source paragraph and current
segment binding. Extra anchor fields, no/multiple anchors and conflicts reject.

The complete observed group `source_anchors`, `base_git_revision`,
`base_file_bytes` and `base_file_sha256` is required together. The per-change
revision must be a full commit-shaped identity and equal that exact delta's
root revision. It is retained solely as provenance. Bytes/hash must equal A's
explicit current base, already verified against the current Git blob. Old Git
objects remain unnecessary and unread. Unknown `base_file_*` identity fields
are rejected rather than ignored.

Where the local P explicitly includes `zh_critical`, `before_utf8_sha256` or
`after_utf8_sha256`, those values must match the selected source text and exact
before/after UTF-8 bytes. Existing paragraph/unit-hash checks remain in force.
The normalized change records `base_git_revision_provenance` and
`historical_base_object_read: false`, without changing either frozen P delta.
