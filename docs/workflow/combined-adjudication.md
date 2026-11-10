# Narrow combined A contract

Examples: `combined-A-example.json` (final output-locks) and
`combined-A-inputs-example.json` (its one locked input manifest). They are
illustrations with explicit placeholders, not evidence, not valid input and not
prefilled author attestations. V05 uses its actual analogous old6/local1 paths
and role IDs. Never copy or rewrite the P payloads or frozen P/C originals.

Final output-lock `/format` is exactly `combined-final-adjudication/v1`.
`/status` is exactly one of:

- `completed-final-literary-adjudication; exact selected candidate accepted; not installed`
- `completed-final-literary-adjudication; exact selected whole-volume candidate accepted; not installed`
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

## Exact retention without invented text edits

## Minimal binding

An actual P may freeze `changes: []`. When `change_count` is present it must be
the integer `0`, not `false`, a string or another count. Its actual independent
C must read and lock the P's concrete retention judgment. A must finish its
own whole-assigned-slice adjudication, explicitly select that exact component,
and retain all applicable limits and actual dependent holds in the readable
domain originals. No role is fabricated or deleted to accommodate an empty
delta, and no English edit is needed merely to make the protocol nonempty.

Only a zero-change component adds this field to the existing final A:

```json
{
  "accepted_change_pointers": [],
  "retained_scope": {
    "target_bases": [
      {
        "path": "translation/en/units/SU-000162.json",
        "bytes": 123,
        "sha256": "<exact current file SHA256>"
      }
    ],
    "producer_retention_output": {
      "path": "data/editorial/<actual assigned scope>/<actual P>/report.md",
      "bytes": 456,
      "sha256": "<exact original P report SHA256>"
    }
  }
}
```

The placeholders are illustrative only. They are not an artifact or approval.
`retained_scope` has exactly those two fields. Its `target_bases` is a nonempty
list of exact current target-file rows, each also present in A's current
`target_bases` and that P's explicitly selected frozen direct inputs. Normal
row Git identities, when present, must also match the current snapshot.

`producer_retention_output` selects one nonempty original judgment carrier
already frozen in that P's own output lock. It cannot be its changes.json or
input-locks.json. The exact row must occur in C's frozen input manifest and in
A's `direct_P_C_inputs` selection for that C. No new field is required inside
an old P delta, and no old frozen P/C output is rewritten or re-signed. If a
frozen chain has no suitable carrier or exact current inputs, the reader stops;
it does not manufacture the evidence or silently broaden the chain.

The containing target-file list proves file identity and bounds mechanical
source/target access. It does **not** assert that P approved a whole chapter,
all its paragraphs, or all other conclusions in the file. A real conclusion
may concern just the complete SU-000162-P0057 carrier. Its exact literary
scope, reading, cultural dependency, retention rationale and P/C/A dispositions
remain in the actual readable domain originals, examined by the actual roles.
The reader does not parse those judgments into another approval layer or a
per-paragraph mirror table.

## Selection and unchanged safeguards

- Each empty component requires `accepted_change_pointers: []` exactly.
  Every nonempty component still selects every exact change once and obeys
  all existing source, base, target, operation and identity checks.
- One empty component, one empty plus one changed component in either order,
  and two real empty components fit the existing one-or-two-component bound.
  If the final selected candidate has no changes, the union of its explicit
  retained target-file scopes must cover all of A's nonempty `target_bases`.
- File scopes may overlap. A zero-change component does not veto a separate
  real component's selected edits. Only the final independent A disposes of
  their combined meaning and applicable concrete limits.
- Actual distinct P/C/A IDs, the exact P root in C, C-to-P correspondence,
  complete selected locked outputs/direct inputs, final A status and all
  existing A author confirmations remain required. Empty deltas provide none
  of these facts on their own.
- A's mandatory-revision, new-hold and extra-English-edit counters remain
  exact integer zero. Pending requirements and unresolved blocking holds
  remain empty. A retention selection does not clear inherited uncertainty,
  mandatory notes, disclosure limits or an actual local dependency. A real
  blocking hold must be resolved by the existing responsible domain chain;
  empty changes are never its resolution.
- Current admitted source/source basis, each selected current target base,
  direct-input identities, the external plan SHA256 and latest-HEAD checks
  remain effective. No older source basis or stale English payload is served
  as current. Historical Git provenance is not reopened recursively.

## Existing preparation and QA

For an empty-only candidate the plan has `changes: []`, `target_outputs: {}`
and a nonempty `scope_units`. Its component provenance retains the exact
`retained_scope` rows. The prepared patch map is `{}`: target bytes are not
rewritten, no spelling change is invented, and no literary/native state is
updated. Existing plan rechecks protect the retained carrier and role locks.

The unchanged `candidate_tree` and `prepare_tree` accept this authenticated
empty write set and produce the existing base tree without advancing a ref,
index or worktree. The unchanged `scoped_source.qa` derives selected units from
the plan's explicit `scope_units`, not from changes or patches. It reads **all**
those current target files and the corresponding admitted source ranges, then
calls the existing pipeline validator once in validation-only mode. Zero
changed-paragraph anchors are expected; zero target files checked are not.
Extra injected patches fail the exact planned/combined write-set checks.

The synthetic test exercises real `Snapshot`, `candidate_tree`, `prepare_tree`,
`scoped_source.qa` and the unchanged real `validate_translation_units` using a
disposable Git repository containing only synthetic prose: two explicit current
scope files, a third deliberately unselected unit, no patches, unchanged base
tree and HEAD/index/worktree, no whole-source Git blob read and no old-chain
read. It does not run prepare/QA against any real literary library, install a
formal result, touch native state, run cold/fullbook checks or alter pins.

## New P/C/A drafts: canonical spelling before first freeze

For new, unfrozen M6 segment-change/retention work, use this existing
receiver-compatible subset. It is not a new schema, acceptance gate or
migration. Frozen originals stay byte-for-byte unchanged. Existing `files`,
`counter_task_id`, `C_task_id`/`P_task_id`, `worker`/`producer`, role-group and
flat-chain variants remain historical read compatibility, not new dispatch
options. Do not invent more role-ID, packaging or dependency-selection aliases.

- Common root: `output-locks.json` has integer `schema_version: 1`, `role`
  exactly `producer`, `counter-reviewer` or `adjudicator`, own `task_id` and
  equal role-specific ID (`producer_task_id`, `counter_reviewer_task_id` or
  `adjudicator_task_id`), actual `status`, `author_confirmation`, `outputs`.
  IDs come from real dispatch, never fabricated role labels. Each P/C/A chain
  has three distinct actual IDs. Omit unassigned future-role IDs.
- `outputs`: only exact own children, never the root; each row has safe
  project-relative `path`, nonnegative integer `bytes` (not boolean), 64-hex
  `sha256`. Include one `input-locks.json` and a nonempty readable judgment.
  The minimal local form has three children for P/A, two or three for C.
  Optional root `input_lock` equals the selected own input-manifest row.
- Every own input manifest has integer `schema_version: 1`, canonical `role`
  and own `task_id`; optional own role-specific ID agrees. P's manifest has
  explicit `target_bases`. C's has `producer_task_id`, `producer_output_lock`
  and `producer_children`; its exact P root row equals C root's
  `input_freeze_ref`, and root/manifest name the same dispatched P.
- P's `changes.json`: integer `schema_version: 1`, `role: producer`, own
  `producer_task_id`, `changes` list; optional `task_id` agrees and optional
  integer `change_count` equals list length. New segment rows use `path`,
  `pointer` (`/segments/N/en` or `/segments/N/notes`), `target_segment_id`,
  `source_paragraph_ids`, `op`, `before_present`, `before`, `after_present`,
  `after`. Keep all applicable existing exact source/base anchors and presence
  semantics; complete notes replacement remains one typed operation. These
  names do not replace their checks. Empty changes retain
  the actual readable P judgment, not an invented edit.
- A: keep the existing combined root format, final statuses, components,
  exact P/C root and delta rows, `/changes/N` selections, author statements
  and zero-change `retained_scope` contract above. Its own manifest uses
  `format: combined-final-adjudication-inputs/v1`, own `adjudicator_task_id`,
  `target_bases`, both authenticated `source_inputs`, `interfaces` and
  `direct_P_C_inputs`. Each direct entry has exactly `component_id`,
  `producer_inputs`, `counter_inputs`, selecting existing exact rows in the
  corresponding locked role manifests. Repeated participating IDs agree with
  every component. Do not flatten historical dependencies into current ones.

P/C confirmations name their own `actual_author`; A keeps `confirmed_by`.
Only the actual role supplies its statements after personally doing the
reading, dispositions and final readback, then first-freezes exact originals
at their assigned domain addresses. Never prefill another author's statements,
relocate/re-sign an old lock, or copy entire prose/tables/chain mirrors.

Structural references, not templates or approvals:
`data/editorial/m6/v09/read-1163-1178-continuation-20261110/output-locks.json`,
`data/editorial/m6/v09/counter-1163-1178-continuation-20261110/output-locks.json`,
and canonical A
`data/editorial/m6/v07/adjudication-724-739-continuation-20261110/output-locks.json`.
Existing separate title work keeps its dedicated contract; A uses its existing
`title_change_file` and `accepted_title_change_pointers: ["/changes/0"]`. More
than three necessary own children is outside the optional tool below, not a
reason to remove evidence, merge carriers or rewrite an old original.

### Optional local check, not formal reception

Before first freeze a dispatch may run:

```text
python3 -B -X pycache_prefix=[historical staging path omitted] scripts/optimized_translation/check_role_draft.py --repository . --root data/editorial/m6/VOLUME/OWN-DRAFT/output-locks.json --role producer --task-id ACTUAL_DISPATCHED_P_ID
```

C adds `--pair ACTUAL_P_ID ACTUAL_C_ID`; A supplies one or two ordered pairs
matching `candidate.components`; P takes none. The command reads only the root
and at most three immediate own children, rejects symlinks, caps each file at
1 MiB plus one rejection-detection byte, and reports only to stdout. Its
`read_files`/`read_bytes` measure artifact content reads, excluding interpreter
imports. It never modifies inputs, writes reports/caches, follows dependencies,
reads source/formal prose or calls real prepare/QA/native/cold.

Exit 1 reports a local shape issue. More than three children yields exit 2,
`applicable: false`, after reading only the root; this is not literary rejection.
Exit 0 means only no checked local shape issue: canonical fields/types,
dispatched-ID equality, pointer spelling and own child byte identities.
Unfinished P/C status strings can pass the nonempty check; canonical A status
must exactly match one of the three final values above. Nonzero pending counters
and false author statements can still have valid types. Task syntax is not authentication. External pointer bounds,
selected-row membership, source/base identities, actual reading, literary
quality, acceptance and installation remain unchecked. Roles still personally
read, read back and first-freeze; the unchanged existing receiver and one
applicable scoped QA retain their jobs. This optional check is not another
mandatory gate or a new acceptance layer.

## Complete existing unit-note replacement

The independently reviewed narrow `/notes` extension is applied. Its exact
18-field producer contract is retained in
`data/editorial/m6/technical-20261106/unit-note-replacement-20261110/author/UNIT_NOTES_CONTRACT.md`;
that original describes its pre-review candidate state. The adjacent
`APPLICATION.json` records the actual applied code and independent result.

Use the existing `changes` array, not a new carrier or segment-note alias.
Required fields are `path`, `pointer`, `target_unit_id`, `source_unit_id`,
`source_unit_critical_sha256`, `source_paragraph_ids`, `source_anchors`,
`base_git_revision`, `base_file_bytes`, `base_file_sha256`, `base_git_blob`,
`op`, `before_present`, `before`, `after_present`, `after`,
`before_utf8_sha256`, and `after_utf8_sha256`. Only a complete nonempty string
to distinct complete nonempty string replacement is supported. Both presence
flags are true. The whole current unit/source identity and exactly one actual
affected paragraph anchor remain mandatory. Put reasoning in the readable
P/C/A judgment, not extra operation aliases.

The normalized `unit_notes` operation and `unit_note_replacements` receipt
count are separate from English edits and segment-note additions/replacements.
The bounded self-file checker grants no acceptance; actual P/C/A, complete
value authentication, whole-unit inverse preservation, current HEAD and pins,
and the one existing all-selected-unit scoped QA still apply. Existing frozen
originals remain unchanged. A new configured address never confers acceptance.
