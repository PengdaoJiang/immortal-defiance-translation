# Independent bounded technical review

Reviewer: `/root/resume_translation_work/review_v10_array_reader`. 2026-11-12 UTC.

## Result

PASS for the exact proposed frozen-array compatibility insertion, not a literary approval or completed installation. Candidate patch SHA256 `c54b3da38a4e3b3ef4c03ad2959d02243fe9eafb876f6e935c363fe5cbed27ce`. Existing reader SHA256 `8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde`; exact patched reader would be 75290 bytes, SHA256 `0d3abdfb7470638c1be99ece6ac6941c4d1c4bad1f2899c7482f6591dcca6e61`. Core has not been edited by this reviewer.

The original 21836-byte V10 P array was read and its pinned SHA authenticated; the matching P root provides the real existing producer and base revision. The insertion appears only after existing authenticated P/C roots, three-distinct-role checks, C-to-P root binding, exact delta `_rows` verification and P own-output matching. The normalized envelope reuses the same list object and leaves every contained change byte-semantic object unchanged. Exact path, bytes, digest, historical producer, P base and count limit this to the selected 15-object carrier. Ordinary object input does not enter the branch. The subsequent all-selected-once check, full source/base group check, actual target/source/TID bindings, typed before/presence check and unchanged-field preservation remain unchanged. The entire candidate compiles.

Twelve bounded tests pass, including wrong path/hash/bytes/producer/base/P count and short/long arrays rejected, original object preservation, unchanged ordinary-object path and all-selected guard negatives. See `test_array_envelope.py` and `TEST-RESULTS.json`. These tests extract the exact insertion from the patch and selected existing predicates; they do not execute complete prepare, reception, QA or source reads. Hash tampering test proves changed original bytes differ from the required digest; actual `_rows` authentication was inspected, not simulated as a full integration run.

The A's `/changes/N` selectors describe the in-memory normalized carrier, whereas the raw frozen array physically has `/N`. Keep the A's explicit mapping explanation, exact original SHA and this adaptation record; do not rewrite or re-sign the original P/C. No downstream direct dereference of normalized delta pointers was found in the inspected combined preparation/apply path; this is a provenance interpretation, not a new physical wrapper file.

## Backup consequence, not implemented

The existing scoped backup builder `EXACT` does not include `scripts/optimized_translation/combined_adjudication.py`; its per-commit path check will correctly reject a commit containing the core insertion. Before the next backup, make a separately reviewed external builder adaptation for only this exact path and exact reviewed before/after hashes. Check every touched intermediate commit's old/new blob against the allowed pair, and enforce the final expected hash; do not simply allow all `scripts/` or this path at arbitrary content. Preserve original builder, caps, non-destructive status checks and all other per-commit checks. This report does not implement or approve a broader backup policy.

## Boundaries

No formal prose, role originals, core scripts, Git index/refs, QA, prepare, source container, native projection, upload, or full-corpus scan changed or run. Only this review/test evidence was written in the assigned technical directory. Literary decisions remain the actual P/C/A chain's responsibility.

## Requested V09 scope follow-up: static only

The restored rolling helper already supports `note_replacements` as an exact scope key and present-to-present complete string replacement. For the stated V09 final candidate (67 EN plus the single complete `translation/en/units/SU-001464.json` `/segments/13/notes` replacement), the scope whitelist change needed is only adding that one exact `note_replacements` item to `v09-1443-1467`. No census or apply implementation change is indicated: its existing inverse restores the whole old note, checks exact before/after hashes, preserves every other field and missing-key state, and counts replacement separately from EN and additions.

This is not sufficient by itself to claim reception succeeds: wait for actual distinct final A acceptance, retain complete P/C/A bindings and current bases, and supply the existing contract's `note_replacements:1` plus `accepted_note_replacements` exact address. Preserved-present count excludes the replaced note; missing + retained present + additions + replacements must equal 1421. Do not count the replacement as a new note or an EN change. No helper edit or prepare was run for this follow-up.
