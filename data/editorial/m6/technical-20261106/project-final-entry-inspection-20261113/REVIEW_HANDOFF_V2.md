# V2: current delivery-lock integrity and TOCTOU correction

Producer: `/root/resume_translation_work/review_v10_whole_scope`, 2026-11-13. **Frozen for independent review, not activated.** V1 remains byte-for-byte preserved in `candidate/`. V2 is `candidate-v2/`; no actual scripts, control, target or source files changed.

## Defects corrected

Independent review correctly exposed V1: `_delivery` called the real delivery validator but ignored failed current M5 locks, relying on an inherited accepted M5 row. A corrupt mutable M5 ZIP could therefore coexist with a successful freeze/status. It also established M6 snapshot guards only after lock validation, permitting replacement bytes to become a new guard baseline while an earlier verified result was reused.

V2 shared `_delivery` now:
1. Reads and guards the exact current delivery-gate bytes.
2. Requires the precise three M5 lock paths, without omissions/duplicates.
3. Registers each declared artifact lock via the existing `ReadGuard.add_ref`, including its expected SHA256, **before** invoking `validate_delivery_gate`.
4. Calls that unchanged actual lock validator and requires both actual `full_draft_accepted` decision and verified M5 lock group to be `True`.
5. Immediately re-verifies the same read set and HEAD. Existing before/after freeze and final status guards retain these exact baselines, so later changes cannot be adopted silently.

This also guards M6's declared snapshot/approval/archive locks before their validation. All groups in the current gate are covered. It is byte-integrity checking of current locked artifacts, not source preparation, archived quality replay or new literary acceptance. The historical M5 inheritance semantics and presentation compatibility logic are unchanged.

## Tests and limits

61 tests passed in one run with a fresh external pycache path and `-B`. The eight new `test_delivery_integrity.py` cases use the original `ReadGuard` and AST-extracted unchanged `_validate_artifact_locks` / `validate_delivery_gate` on small temporary toy files:
- valid M5/M6 locks establish expected-hash baselines;
- corrupt M5 ZIP blocks BOTH entry handlers before any stage operation;
- false M5 decision blocks both;
- a failed verified result cannot be ignored;
- M5 ZIP and M6 snapshot mutation during actual lock validation are rejected;
- all six artifacts remain guarded after return, and later byte changes reject;
- missing M5 lock rejects.

The prior53tests also pass; only the entry-test toy gate/guard fixture was updated to supply the now-required M5 lock group and add_ref behavior. No real novel ZIP, real preparation/QA/freeze/status or actual acceptance was run. Full source/target validation was not rerun. All V1 outstanding scope/admission limitations remain pending independent review unless separately resolved.

From `candidate-v2/`:
`python -B -X pycache_prefix=[historical staging path omitted]<fresh-id> -m unittest discover -p 'test_*.py' -v`

`FROZEN_V2.json` lists exact file identities. It excludes obsolete copied V1 manifest/results. V2's only production-source difference from V1 is `_delivery` in `m6_final_reuse.py`; pipeline candidate and other production helpers are unchanged. The independent reviewer should verify these differences and rerun the previously failing scenarios before any activation.
