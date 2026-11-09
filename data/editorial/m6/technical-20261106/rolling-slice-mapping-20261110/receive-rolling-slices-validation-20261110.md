# Rolling-slice static mapping extension

Author: `/root/continue_m6_translation/extend_rolling_slice_mapping`.

New helper: `receive_rolling_slices_20261110.py`.
Inherited helper SHA256: `b921f858aef250205a6cfaeab907764b711b8f66f58d0533e2d3313c1ca113c4`.
New helper SHA256: `c135cf7ffa16082406a4232f046ef8d5d32c0037de66e1d52db50ace6abb3044`.

## Exact delta and bounded validation

The only helper change is three added static `SLICES` rows. The original three rows remain exact. All 18 original function ASTs are identical, and the complete module AST excluding `SLICES` is identical. Removing the three added lines reconstructs every original byte. The patch has three additions and no deletions. HOME remains `ARTIFACT_HOME.parent`; no source-loading guard, scope/totals/plan/actual-PCA/check/install/atomic-writer algorithm changed.

The existing external legacy-pyc precheck passed immediately before this process. One fresh nonexistent external prefix plus `-B` guarded import ran, without invoking `__main__`, preflight, prepare, QA, check or install. Exact `scope_for` sequences passed for all six rows; each new sequence contains exactly all 16 ordered paths. New first/last/previous/volume constants and derived installation/evidence addresses passed. The prefix remained nonexistent.

Pinned v2 index SHA256 matched `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`. Read only assigned source-unit metadata ranges (30946 bytes), index metadata and the 48 current target JSON files for identities, hashes, ordered source/target IDs, counts and draft statuses. No source-paragraph file, full source, whole book or frozen literary originals were read. Each selected source-unit ordinal and volume matched; each target source hash and complete ordered paragraph binding matched; index ranges were contiguous.

- `v04-225-240`: V04, previous `224`; exact ordered SU `SU-000225`–`SU-000240`, 16 units; observed 972 source paragraphs / 972 current target segments. Per-unit paragraphs: 62, 66, 60, 58, 58, 61, 59, 54, 59, 62, 49, 101, 42, 58, 61, 62.
- `v05-436-451`: V05, previous `435`; exact ordered SU `SU-000436`–`SU-000451`, 16 units; observed 995 source paragraphs / 995 current target segments. Per-unit paragraphs: 62, 56, 53, 61, 59, 64, 72, 66, 65, 64, 54, 64, 60, 70, 59, 66.
- `v06-474-489`: V06, previous `473`; exact ordered SU `SU-000474`–`SU-000489`, 16 units; observed 1008 source paragraphs / 1008 current target segments. Per-unit paragraphs: 57, 56, 63, 56, 64, 63, 63, 64, 57, 59, 61, 81, 57, 65, 74, 68.

These counts are observations, not hardcoded final-A deltas. Prior 28 + 15 + 8 algorithm checks and the existing independent review are inherited evidence, not rerun or claimed as new passes. No large duplicate test/report set is created.

## Use boundary

Static support neither dispatches V04 nor accepts any scope. At assignment, V05 P was frozen at 14 changes / 995 paragraphs; V06 P was not yet frozen at 1008 paragraphs; neither proposal supplies final accepted deltas. Pending V02/V03 may continue using the unchanged old helper.

The sole parent independently reviews this small mapping/diff, then uses the original algorithm only with the real final A, actual authenticated prepare, complete actual P/C/A and unchanged current pins/prestate. Retain all existing source/M5/notes/presentation/draft, parent dispatch-prose sync and ordinary-Exception recovery limits from `receive-three-slices-README-20261110.md` and `three-slice-reception-independent-review/REVIEW.md`. No new acceptance layer, parameters, fixed literary delta or whole-volume/M6 approval is introduced.

Before EVERY real launch, run the retained external precheck immediately before a fresh direct-script process:

    sh H/three-slice-reception-independent-review/reject_legacy_pyc.sh "$PWD/latest-main" && python -B -X pycache_prefix=/ABSOLUTE/EXTERNAL/NEW_NEVER_EXISTING_PREFIX H/receive_rolling_slices_20261110.py ACTUAL_RETAINED_ARGUMENTS

The fresh prefix must stay nonexistent, be external to the project and have no symlink ancestors. Never delete caches or alter global settings. A failed legacy-pyc precheck stops the launch; inspect instead of bypassing it.

Only the four new external H deliverables were written. The inherited helper, reports, project, Git, native, remote, permissions and existing caches were not modified by this task. No actual A/prepare/QA/helper check/install ran.
