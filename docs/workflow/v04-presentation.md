# Bounded M6 V04 title presentation

## Carrier and review surface

The optional segment `presentation` object uses `contract: segment-presentation/v1`, lowercase UTF-8 `en_sha256`, and a nonempty `spans` list. Each span has exactly `start`, `end`, `text`, and `style`. Offsets count Unicode codepoints without normalization, zero-based and half-open. Integers exclude booleans. The initial style is only `italic`; every exact substring and hash must match `en`. Ordered runs may touch but may not overlap. Unknown fields, styles, versions, stale hashes, wrong types, invalid bounds and mismatched text fail validation. Existing segments without the field remain valid.

The carrier preserves plain `en` exactly. `translation_presentation.py` escapes all content and uses `<i>` only for the selected typed title spans. Its deterministic HTML is a local M6 review, not a master or publication. The exact V04 operation adds only two presentation properties containing four title runs in SU216 P38/P43. Its fixed source/target/hash/title anchors reject partial titles, adjacent punctuation and any other occurrence or field.

TXT and bilingual JSONL produced by the existing master exporter are **plain-text projections**. They do not carry presentation and cannot demonstrate italic conformance. This change does not add a rendered master, alter M7, or run any master build. The carrier must not be represented as supported by an en-only native projection. `projection_policy` requires the selected complete domain document plus raw bytes whose computed Git blob equals the selected unit blob, checks their exact correspondence, and refuses any carrier. Missing, partial, malformed or unrelated documents cannot certify the selected unit; generic en revisions of carrier-bearing segments also stop for the separately responsible route. Read the exact current Git domain original instead.

## Preparation and real successor

`optimized_translation/v04_presentation.py` mechanically reproduces the exact pinned original text A, all thirteen selected en changes, and the four spans before any formal text installation. It verifies the unchanged eight current target bases, source guards/index/ranges, exact direct original P/C/A outputs and selected input edges. It emits six changed unit payloads, a technical candidate plan, and the two-paragraph HTML. No Git object/index/ref, formal target, status, receipt or frozen literary artifact is written. The technical plan explicitly retains C-P1 and all original textual limits; it grants no acceptance.

The original A at `data/editorial/m6/v04/adjudication-209-216-20261109/output-locks.json` remains byte-identical and still fails ordinary combined preparation because its pending requirement is real. There is no general pending exception.

A distinct real four-use P/C/A successor may inherit that unchanged whole-slice text judgment and select the exact original13-en-plus4-span payloads. It need not rejudge unchanged text. The new P, C and A must inspect the actual version-bound rendered artifact, not substitute parser tests for visual reading. A technical pass cannot close C-P1. No successor may claim whole-volume/M6 acceptance or M7 authority.

### Exact successor root contract

The new A root has exactly these properties:

- `format`: `exact-v04-presentation-successor-A/v1`.
- `status`: `final-A-accepted-exact-four-use-presentation-and-inherited-text-ready-for-root-reception`.
- `producer_task_id`, `counter_reviewer_task_id`, `adjudicator_task_id`: three distinct actual canonical Codex task IDs.
- `producer_output_lock`, `counter_output_lock`: exact path/bytes/SHA256 evidence rows for the new locked role roots. The roots identify their real respective roles. C also identifies P and names P's exact locked root in its input manifest. If C supplies `input_freeze_ref`, it must agree.
- P root `status` must be `completed-P-exact-four-use-presentation-candidate-frozen`; C root `status` must be `completed-C-exact-four-use-presentation-accepted`. C explicitly has `pending_requirements: []`, `unresolved_holds: []`, and `presentation_passed: true`.
- `outputs`: the complete locked own A output rows, at least three, including exactly one `input-locks.json`, excluding the A root itself. P/C roots likewise list their complete own locked output rows and exactly one input manifest.
- `inherited_text_adjudication`: the unchanged original A evidence row, SHA256 `6c086fd6ccfe0205a3faf5cc3b8ba9dac7a4c2c60717cda79a171d4915b08ce2`.
- `candidate_plan`: exact path/bytes/SHA256 row for the selected technical candidate plan.
- `closes`: exactly `["C-P1"]`.
- `pending_requirements`, `unresolved_holds`: each exactly `[]`.
- `presentation_passed`: literal `true`.
- `new_mandatory_revisions`, `new_local_holds`, `extra_English_edits`: integer zero, never booleans.
- `volume_or_M6_accepted`, `M7_started`: literal `false`.
- `acceptance_scope`: `four-exact-U088-presentation-uses-plus-inherited-original13-text-only`.
- `author_confirmation`: exactly `confirmed_by` equal to actual A ID, plus literal true `complete_effective_assigned_P_C_chain_read`, `actual_final_literary_adjudication`, and `actual_version_bound_rendering_read`.

Every new role input manifest has `selected_direct_inputs`, a nonempty list of exact evidence rows. Each selects the same candidate plan, unchanged old text A and exact review HTML. C additionally selects P root; A additionally selects both P and C roots. Include any visual screenshot/DOM evidence actually read as selected rows too. All complete locked outputs and every selected direct input are verified; inherited artifact interiors are not recursively converted into runtime dependencies.

`bind_successor(snapshot, candidate_plan, expected_candidate_sha256, successor_lock, index_path, index_sha256)` independently recomputes all thirteen text operations plus four spans, all payload hashes, source/base bindings, carrier and implementation identities, then verifies the actual new P/C/A. Changed en, notes, headings, scope, candidate bytes, pending items or approval promotions reject. An evidence/code-only later commit is allowed only while every selected direct input blob and implementation byte remains identical. The frozen old roots are never rewritten.

After the code and actual successor evidence are integrated by the sole formal outlet, the existing `entry.py prepare --final-a-lock NEW_SUCCESSOR_ROOT` recognizes this one explicit format, runs authenticated scoped pipeline QA over all eight units, and uses the existing exact atomic candidate/installation machinery. Its plan retains old C-P1 provenance and old textual limits separately from the new witnessed four-use closure. Preparation itself never installs or adds literary approval. The parent alone decides/records formal reception under existing project governance.

## Validation boundary

Focused tests cover strict carrier types/hashes/ranges/order/substrings/styles/extra fields, Unicode codepoints, escaping, exact four runs and unchanged extracted en, pipeline/schema compatibility, no-carrier legacy behavior, native refusal, successor chain identities/locks/direct inputs, pending/status/boolean limits and payload drift. A real scoped QA and actual visual rendering are recorded separately in the assigned technical evidence area; none is a full-book QA, new source admission, native rebuild, publication or stage acceptance.
