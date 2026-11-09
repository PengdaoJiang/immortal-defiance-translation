# Bounded V04 reception helper

`receive_v04_presentation_20261110.py` is for the actual parent `/root/continue_m6_translation` only after the real successor A freezes, the selected technical/literary evidence is integrated, and authenticated existing `entry.py prepare` succeeds at the exact current HEAD. It defaults to read-only `--mode check`. It never creates a Git object/index/ref, stages, commits, pushes, synchronizes native or invents a role/A. Only explicit parent `--mode install` invokes the existing pipeline evidence-handoff and atomic file-set writer. Parent still owns the subsequent local Git commit. No installation was run during preparation of this helper.

Required independently retained inputs:

- `--expected-head`: exact current commit used by actual successful prepare.
- `--prepared`: directory containing actual `PREPARED.json`, `QA.json`, `plan-1.json`, and `payloads/`.
- `--prepared-sha256`, `--qa-sha256`, `--plan-sha256`: independently retained exact hashes, not dynamically trusted replacements.
- `--final-a-lock`: project-relative actual frozen successor root selected by that plan.
- `--formal-outlet /root/continue_m6_translation`.
- `--totals` and `--totals-sha256`: externally pinned current totals input, described below.
- `--output`: fresh external operation-record directory, outside `latest-main`.

Current-totals JSON contract, all fields required and no extras:

- `format`: `v04-reception-totals/v1`.
- `base_commit`: exact expected current HEAD.
- `units`, `paragraphs`, `en_changes`, `notes_additions`: nonnegative integers, never booleans.
- `scope_previously_counted`: literal false.
- `continuation_evidence`: exact project-relative path/bytes/SHA256 row for `docs/workflow/continuation-20260919.md` in that current snapshot.

The helper verifies this source row and requires a single primary `本轮本地累计…` summary whose four counts agree exactly. It adds only8 units,703 paragraphs and13 en changes; notes additions stay unchanged. Thus an actual307/17398/391/1 prestate yields315/18101/404/1. If V02/V03 install first, prepare and pin the new actual current totals instead. A stale prestate cannot overwrite their progress. No new totals input is fabricated here because final A/prepare/current HEAD are still pending.

Read-only check example, with the actual retained values substituted by parent:

    python -B receive_v04_presentation_20261110.py --mode check --expected-head EXACT_PREPARE_HEAD --prepared ACTUAL_PREPARATION_DIR --prepared-sha256 RETAINED_PREPARED_SHA --qa-sha256 RETAINED_QA_SHA --plan-sha256 RETAINED_PLAN_SHA --final-a-lock ACTUAL_PROJECT_RELATIVE_SUCCESSOR_ROOT --totals PINNED_CURRENT_TOTALS_JSON --totals-sha256 RETAINED_TOTALS_SHA --output FRESH_EXTERNAL_OPERATION_DIR --formal-outlet /root/continue_m6_translation

After that actual check passes, parent may rerun the same pinned inputs with `--mode install`, provided all prestate checks still pass. Check mode creates no operation directory. Install mode writes an external intent before the single writer; its successful result states explicitly that the local worktree reception still awaits parent commit. On failure, inspect intent/current files rather than blindly retrying.

Preflight checks: exact clean HEAD/index; authenticated pipeline source and source index; independent PREPARED/QA/plan pins; exact real successor binder and complete selected evidence; existing prepared tree/read-only blob comparison; all six payload byte/SHA/Git identities; whole8-unit703-paragraph inverse preservation census; exactly13 en and2 presentation-property changes/4 title runs;690 other en, all titles/notes/source/status unchanged; exact current totals and protected objects. Source/M5/receipts/work-packages/metadata/code and locked P/C/A stay unchanged. There is no new volume/M6 approval or M7 action. The installation record dynamically names actual parent and real P/C/A from actual A; it does not impersonate historical writers.

Validation performed: twelve read-only/synthetic tests in `test_receive_v04_presentation_20261110.py`, including actual selected payload census, preservation rejection, requested and later totals arithmetic, stale/boolean/count-again rejection, and default-check no-install behavior. Current log: `receive-v04-helper-tests-v2.txt` (earlier log retained). Strict QA integer/count checks include false-as-zero, boolean/float/string/null rejection, exact nonempty/source completeness, and literal completeness flags. Actual end-to-end successor preflight and atomic installation were not run because the real successor A and authenticated preparation do not yet exist. Rollback uses the existing tested pipeline writer, not new helper-specific replacement logic.

Independent helper review revision: the current helper SHA256 is `d977a8ca14d2d742a6964650f075c561613b744078407c55ee0baa02a5629fd9`. The old `c6de9f1e…` bytes are retained in `receive_v04_presentation_20261110.helper-v1-c6de9f1e.py` solely as historical evidence and must not be used for reception. No production prepare/preflight/install was run for this repair.
