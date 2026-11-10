# Whole-volume scope candidate only

Implementer: `/root/advance_translation_m6/prepare_volume_reception_scope`.
Read-only basis: `4aef9e4cb394f7120468c8fe93a5d8be9772d2ef`.
No application, formal prepare, source load, QA, install, receipt allocation,
literary reading/judgment, Git/index/ref/remote write or helper dispatch.

## Exact change and checks

External candidate: `../volume-scope-candidate-20261110/receive_volume.py`,
67274 bytes, SHA256
`12be9a167e6724c7b363adea0b6eae647efe687d5b8c61b98ff790f3b5b4788c`.
Baseline is the retained `v05-retained-format-compat-20261110/receive_volume.py`,
67257 bytes, SHA256
`ceda2fe0e1b4b22217072ab1151894718d686194448bcf0497d71b14be5c98da`.

Only two literal sites change: line 26 WRITER becomes
`/root/advance_translation_m6`; line 180 adds V04/V06 to the existing scope
tuple, retaining V02/V03/V05. `receiver-scope.diff` is 978 bytes. Reversing
these two replacements gives exactly the baseline bytes. All other AST nodes
are equal, including every source, identity, preservation and install check.
No second scope constant or runtime dependency was found.

Five new pure synthetic groups pass: supported/unsupported scope, old writer,
distinct role/count refusal, exact byte/AST delta, complete metadata/note
preservation, existing flat retained lists and complete-after loss refusal.
Actual Python test time 0.110 s; shell elapsed 0.438 s. Test startup first tried
unavailable `/usr/bin/time`; no Python/test ran in that attempt. Its one-line
failure and the successful shell-time run are both retained in the same log.
Only stdlib and this receiver are imported. The unique external pycache prefix
remained absent. No cache deletion. Old 19 retained + 5 selector groups are
reused by exact unchanged code, not rerun or claimed as new runs; provenance is
the baseline directory's `APPLICATION.json` and its two test-result files.

## Preserved checks, without actual reception

- Receiver 161–255: strict external contract, real distinct P/C/A roots and
  identities, exact ordered scope/counts, externally allocated receipt IDs.
- Receiver 790–826: exact root identities/scope, one effective P/C component,
  every selected source unit belongs to the declared volume, exact controlled
  volume-plan endpoints/unit/paragraph counts. These functions were not run.
- Receiver 294–328: only accepted segment-en replacements can differ. Undoing
  those changes must reproduce the complete current document. All full titles,
  unit notes, segment note values and key presence/absence, presentation runs,
  source/TID/order/status and other fields remain equal, not just equal counts.
  Thus previously installed M6 note add/replace, unit-note replacement, title
  edits and V04 presentation remain part of the exact current baseline.
- Receiver 443–490/534–629: full old-en after equality, explicit accepted A
  successor requirement, and the existing exact V05 joint en/full-note object
  protection are unchanged. V05 nested selection remains V05-only.
- Receiver 827–842: full baseline/final subjects and lifecycle-only final status
  transition remain unchanged. No protection is removed to admit V04/V06.

Controlled plan (read TSV only): V04 SU186–390, 205 units/14276 paragraphs;
V06 SU458–643, 186 units/11434 paragraphs. Exact current subjects, note census,
changes, role hashes, source selections and receipt IDs must come from the real
new frozen chain and current formal HEAD, never these synthetic tests.

## Existing fields for the new whole-volume chain

Use the existing canonical V03 whole-volume representation, not the special
V05 nested dialect. Definitions already live in:
`scripts/pipeline_governance.py:269–330`, receiver `producer_freeze_fields`
(750–762), and `scripts/optimized_translation/combined_adjudication.py:487–655`.

- P: keep `schema_version: 1`, `role: actual whole-volume literary producer`,
  `stage: M6`, actual `producer_task_id`, matching `scope_id`/ordered `scope`,
  `first_frozen_at_utc`, `current_installed_subject_sha256`,
  `candidate_subject_sha256`, and `outputs` with own input-lock. Exact status:
  `completed-and-first-frozen-producer-proposal; independent-whole-volume-C/A-and-formal-reception-pending`.
  Use the exact object `producer_confirmation` at governance 311–315, with
  truthful own read-back and actual author. Any subject alias must agree.
- C: canonical `counter_reviewer_task_id`/`producer_task_id`, exact selected
  P root, own `outputs`/input-lock and `first_frozen_at_utc`; receiver 793–805
  additionally requires canonical C/A identity and input scope fields.
- A: reuse `combined-final-adjudication/v1` exactly as existing code 487–610:
  actual author/reading confirmation, existing accepted status, own outputs,
  one `candidate.components` element with actual P/C IDs, exact output-locks,
  `change_file` and all `accepted_change_pointers`; zero pending requirements.
  Keep one existing direct-input partition shape, not a mixture of aliases.
- New P delta: root actual `producer_task_id` and `changes`; each en replacement
  can use existing `path`, `pointer`, `target_segment_id`,
  `source_paragraph_ids`, complete `before`/`after`, `op: replace` and true
  before/after presence. Existing source/base anchors, if supplied, must be
  complete and agree; code 618–632/690–780 is authoritative. No new delta shape.

For retained old en afters, reuse the V03 P input list address
`/inherited_complete_fragment_chain/selected_installed_changes`; contract:
`retained_selection = {role_input_index: 0, pointer: that exact address}`.
Each row pins `path`, `bytes`, `sha256` (and explicit `git_blob` if used), then
either `array_locator: root` or `/changes` plus unique zero-based
`selected_array_indices`, or `verified_installed_after_count` only when the
entire array consists of the selected old-en changes. Select every relevant
en record exactly once, not notes/title records. Preserve complete old afters,
not excerpts. A real successor additionally needs existing contract
`superseded_afters` rows: `delta_path`, `change_index`, `a_output_path`, `excerpt`
with the complete explicit final A disposition in its own locked readable file.
Do not reuse V05 `/installed_delta_preservation_checks` nested row semantics.

Non-en baseline values, including any joint note, are preserved in full by
the pinned baseline and census; the flat old-after list itself addresses en.
No new historical note/title selector or generic joint schema is introduced.
If the real new proposal changes any note/title/presentation, or requires an
unrepresented new frozen shape, stop and report its exact blocker. This
candidate remains en-only and does not certify a future real chain.

Independent technical review is still required. Runtime candidate stays
external; the repository contains only this report, small diff, synthetic
test/log and manifest. No existing locked original or formal source changed.
