# Backup admission V3: conditional on independent reader acceptance

Inactive candidate, no builder replacement/run, no upload or commit. `next.py` preserves the current runtime BASE/PREV/PREVSHA (737f879a8eca33744e40982b61faefff2ea09e67 / private-drive-05868d8afe7ee585ec / 103b62410d660513aa2d372acbbffdc35a1b075adc12a44f4c310239b2bb56f5). Those three operational anchors may subsequently be rebound by the formal outlet; none of the transition pins or safety limits may be silently rebound.

Only two new exact M transitions are added, using actual current source bytes as predecessors and frozen producer-v2 bytes as successors. Identity table is BASE_IDENTITY.json. Original combined_adjudication prior V10 transition remains allowed, as does its old final cut; the new exact successor transition is additionally allowed. Since each intermediate commit is checked, arbitrary edits/reverts cannot hide behind an allowed endpoint. New governance transition requires exact old/new byte count and SHA. Both new successors must remain exact at final cut when touched. No script directory wildcard or add/delete/rename authorization is added.

All original six-script pins, path limits, file/object/pack/ZIP size caps, six-member archive schema, previous backup verification, original commit checks, `<13` whole-volume gate, PROJECT-not-started/false gate and M7 false gate remain unchanged. This candidate deliberately cannot back up 13/13 or PROJECT work. Wrapper and technical evidence remain within their existing handling, not given new permissions here.

8 isolated predicate/AST tests passed:
`python -B -X pycache_prefix=[historical staging path omitted] -m unittest test_admission.py -q`
Tests verify exact two transitions and cuts, altered old/new bytes, wrong status, wrong paths, original anchor/constants, all other original functions, and every other build require-expression. Only code bytes are read. No build/Git write/source or target QA occurs. Test original-identity intentionally fails if the live builder has since changed; reviewer can distinguish ordinary anchor rebinding from code drift and use the recorded base identity/diff rather than suppressing a mismatch blindly.
