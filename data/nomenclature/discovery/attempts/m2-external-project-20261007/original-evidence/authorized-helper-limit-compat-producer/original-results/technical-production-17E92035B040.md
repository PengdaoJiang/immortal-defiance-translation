# Technical compatibility repair handoff

**Status:** producer output frozen for independent technical counter-review. No counter-review or adjudication identity is recorded in this job.

**Producer task:** `01a11453-2835-75f0-91d5-0bcbd55af408` (this job's `thread.started`). Scope: bounded technical compatibility repair, Luna/max.

## Locked inputs and exact change

The original `scripts/m2_recovery_successor.py` was SHA-256 `6B88C81286804E0BF92C2FAA82D33EB5C98ACB4EEB7B2C8DA10727D68701BEF6`. The frozen legacy reviewed `candidate/after/AGENTS.md` is `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5`; current root `AGENTS.md` is `6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F`.

Full byte comparison found one changed sentence only:

- Reviewed text: “At most eight temporary helpers may run across invocations, including native helpers; create no persistent coordination tasks, mailboxes, services or automation.”
- Authorized current text: “Under the 2026-10-07 resumption authorization, at most sixteen construction helpers may run across invocations, including native helpers; the main task is not counted. Completed TP permissions and limits are unchanged. Create no persistent coordination tasks, mailboxes, services or automation.”

This is the operational update authorized in the task's cited 2026-10-07 turns. The candidate applies it as one exact byte replacement to the already reconstructed and hash-checked legacy `AGENTS.md` successor. It accepts either the exact reviewed bytes or that exact transformed result. Any other byte drift, non-unique old phrase, or changed path fails. `verify_live` remains active. Existing M3 list handling and all historical proof/hash checks remain in place.

## Candidate scope

The only code candidate is [candidate/m2_recovery_successor.py](candidate/m2_recovery_successor.py), based on the locked original module; [candidate/m2_recovery_successor.patch](candidate/m2_recovery_successor.patch) is its unified diff. The change adds exact old/new byte constants and a narrow live-target matcher at the existing legacy successor check. It does not change the original source module or legacy hashes, M0/M1 identity, receipts, source, English target, use, acceptance or adjudication requirements. It does not alter the M2 subject, projection, screening evidence, or any naming content.

## Verification

- Candidate byte-boundary tests: 3 passed. They cover the old reviewed successor, exact authorized output, and rejection of unrelated byte drift and a non-`AGENTS.md` path.
- Existing offline tests: `test_m2_external_foundation.py` 7 passed; `test_m2_external_route.py` 29 passed.
- [Full M2 dry-run report](reports/m2-dry-run-report.json): the patched in-memory module passed the existing M0 compatibility check with binding `exact-seven-reviewed-legacy-asset-transition-and-three-M3-list-deletions`; `new_literary_acceptance=false`, `m1_re_signed=false`, and `receipt_input_rewritten=false`. The M2 candidate validated with Chinese research complete, English naming incomplete, `snapshot_complete=true`, `dry_run=true`, and `formal_acceptance=false`. Its Chinese projection remains `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`.
- All 12 prospective formal targets had identical before/after SHA-256 values. No formal installation or table projection was performed.

The complete handoff inputs and outputs are frozen in [handoff-locks.json](handoff-locks.json). This producer candidate is unsigned and unaccepted; it is ready for a real, distinct technical C task and subsequent explicit adjudication by the root task.
