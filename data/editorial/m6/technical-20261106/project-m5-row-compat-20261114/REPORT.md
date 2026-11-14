# M5 original-row representation compatibility, candidate only

## Finding
The actual three accepted M5 PROJECT registry rows at commit 676cd0d2361d45efea7d6967ba5e46fd247fc569 have no raw-column differences from the current selected validator's rows. The real selected validator is valid with no errors and reads only the registry plus original producer, counter-review, and adjudication dossiers. It adds a typed `_created_at_datetime` to all three rows and a dossier-derived `_subject_sha256` to the producer. The prior whole-dictionary comparison therefore rejects valid unchanged originals. No historical approval changed.

The prior candidate-v2/test_historical_m5.py fixture used only `receipt_id` and `toy` columns and a mocked report that returned the same unaugmented dictionaries. Its stated toy-only coverage never exercised the real validator representation. This was an integration-test omission, not a defect in the underlying historical evidence.

## Narrow implementation
Only historical_m5.py changes. Its original thirteen-column schema, original three IDs/roles/M5 PROJECT scope, and every original string value must match exactly. Only the exact expected validator additions are accepted; unknown/missing additions reject. The derived timestamp must be a real UTC datetime equal to the original timestamp; the producer subject must equal the existing parser's result from the immutable accepted producer dossier. That dossier is already in the unchanged Git closure and its current bytes/hash are verified through the original selected validator. No column is dropped, no case folding, whitespace normalization or hash relaxation occurs. Other role rows may not invent subject keys.

All inherited source/control Git references, original delivery decision/locks, snapshot facts and hashes, current approval chain validation, native milestone-row algorithm and final concurrency guard remain. The original function comparison is unchanged. No bypass or generic underscore stripping is introduced.

## Tests and real upstream result
13 tests passed: 8 receipt/upstream tests plus 5 backup-admission tests. The mutation test checks each of 13 original columns across all three actual rows (39 negative subcases). Additional cases reject wrong/absent/unknown derived data and unsupported role fields, and reproduce the original whole-dictionary failure on all actual rows.

`test_real_upstream_prepare` runs candidate historical_m5.prepare itself using real accepted/current authenticated Snapshot, actual ReadGuard, native selected validator, validate_delivery_approval, and _milestone_row. It returns M5 state accepted with no new literary approval. It does NOT call PROJECT prepare/freeze/status, capture_archive, QA or formal writers. The real native APIs are not stubbed. Snapshot reads are allowlisted to controls/code/original receipt metadata. A Python open audit additionally rejects target translation payloads, source/cleaning bodies and original ZIP. Directory membership is checked by the actual ReadGuard but no target bodies are read. UPSTREAM_RESULT.json records actual result, reads and watched files. Git reference comparisons remain real without reading large source/ZIP bodies.

This verifies only the true M5 upstream return. Later PROJECT capture/reuse/archive gates remain unexecuted here and are not claimed passed.

## Backup candidate
backup-admission/next.py changes only the two existing reviewed-script admission functions and adds one exact before/after rule for scripts/historical_m5.py. Original initial-add and cut identities stay accepted for historical chains; the new modification must match this exact predecessor and successor. Other code AST is identical. Original PROJECT rules, V09 transitions, capacities and all chain anchors remain unchanged. Latest captured anchor is 0171f6558d9b15561eb07673f48bc49249fb69aa, Drive private-drive-671354aa4bb0e6737a, prior ZIP c5b1c24c208cbbce9a1f0d40c855742659bede895c98d7b563a9c73c3932f910. If runtime advances, preserve its newer anchors; do not install this stale anchor wholesale.

No production/runtime file installed, commit, actual backup or upload performed. Independent review required before activation.
