# Candidate only: exact complete unit.notes replacement

This is a new narrow content operation, not a legacy spelling adapter and not a
literary decision. Keep the real producer's SU353–368 work unfrozen until this
contract and code have independent technical review and the sole parent applies
the accepted version. Never rewrite an already frozen original.

## Exact producer change shape

Use the existing producer changes.json `changes` array. The delta's existing
`base_git_revision` is required and must equal this change's revision. The new
change has exactly these 18 fields, without aliases or additional metadata:

- `path`: `translation/en/units/SU-000353.json`
- `pointer`: `/notes`
- `target_unit_id`: `SU-000353`
- `source_unit_id`: `SU-000353`
- `source_unit_critical_sha256`: the complete current critical unit identity,
  matching the authenticated source-unit row and current target source binding.
- `source_paragraph_ids`: exactly `["SU-000353-P0001"]`, the actual paragraph
  affected by this narrow note correction, not a target segment or heading.
- `source_anchors`: exactly one object, with exactly `source_paragraph_id`,
  `source_line`, `critical_sha256`, `patch_ids`. These must agree with that
  authenticated current paragraph, including its actual patch list.
- `base_git_revision`: full 40-character revision, equal to the delta revision.
  It is provenance, not a request to reopen historical Git objects.
- `base_file_bytes`, `base_file_sha256`, `base_git_blob`: exact complete current
  target-file identity, matching A's current target base and current snapshot.
- `op`: `replace`
- `before_present`: `true`
- `before`: the entire currently present unit.notes string.
- `after_present`: `true`
- `after`: the entire selected replacement unit.notes string.
- `before_utf8_sha256`, `after_utf8_sha256`: SHA256 of each complete unescaped
  UTF-8 string value, not of its JSON representation or a substring.

Before and after must be distinct strings with non-whitespace content. There is
no add, remove, null, empty value, partial substitution, target_segment_id,
heading field, `field` alias or inline `reason` metadata. Put the literary
rationale and retained limits in the existing readable P/C/A judgment carrier.
A's normal accepted_change_pointers must select this actual `/changes/N` just
like each independently selected English change. No fifth own producer output
or new acceptance artifact is needed.

The producer directly selects the exact current complete target base and both
already authenticated source originals in its existing input manifest; A selects
those same rows as that P's direct inputs. The source index, actual full assigned
scope, real distinct P/C/A identities, actual locked outputs and full literary
reading requirements remain the existing ones. A's reader still refuses pending
requirements, holds, stale bases and non-final status. Local shape success is
never literary acceptance.

For this actual proposed literary correction, the producer retains the existing
production-notes reference path in the complete after value and adds only its
narrow explanation that the old summary “blood being spat out” does not apply
to SU353P1. The source refers to chicken meat and the existing correct English
“meat” is not changed by this unit-note operation. These content judgments belong
to the actual independent literary chain. The technical candidate has not read,
changed, frozen or approved the real source, prose, production note or role work.

## Plan, scoped QA and reception

The normalized plan uses `field_kind: unit_notes`, `pointer: /notes`,
`target: SU-000353`, the complete source-unit hash and the separate exact affected
paragraph anchor. It is never normalized as segment `notes` or as a title.
Native mutation is false. Other existing English, segment-note and title
operations retain their original paths and behavior.

Only the configured v04-353-368 reception permits SU353 /notes, with three
English changes and one unit-note replacement. The external scope contract adds
`unit_note_replacements: 1` and
`accepted_unit_note_replacements: [{"path":"translation/en/units/SU-000353.json","pointer":"/notes"}]`.
Existing `notes_additions` remains zero; no segment `note_replacements` field is
introduced for this scope. Unit-note counts never inflate English, segment-note
addition/replacement, coverage, or cumulative complete-note-addition counts.

The single scoped QA still validates all 16 units and 1077 paragraphs. Anchor
counts are total 4, paragraph operations 3, title 0, unit-note operations 1:
`candidate_source_anchors_checked`, `candidate_paragraph_anchors_checked`,
`candidate_title_anchors_checked`, `candidate_unit_note_anchors_checked`.
The unit-note anchor check validates both its complete unit identity and its
explicit affected paragraph. These are one operation's binding, not extra
literary coverage. Installation adds zero QA and zero native/cold/global work.

Reception inverses the complete selected unit.notes value and every selected
English/segment-note/title operation, then compares the entire unit with its
prestate. All unselected values, missing/null/empty presence, titles, bindings,
presentation and draft status must be identical. Missing/empty/null unit notes
cannot enter this new operation. Existing locked evidence is retained unchanged.

The standalone draft checker inspects at most four own files and no external
source/dependency. For unit notes it checks only this local shape, own full-value
hashes and internal revision correspondence; actual source/base authenticity is
left to the existing authenticated combined reader and once-only scoped QA.

The receiver candidate is based on the exact reviewed configured v2 source.
When applying its diff, the parent must preserve later small SLICES additions
already present in the applied runtime. The three repository Python changes
must be part of the exact locally committed scripts snapshot before a real
entry.py prepare, because verify_pipeline correctly refuses uncommitted code.
Do not push, run a real literary reader/prepare/QA/install or unfreeze/freeze any
literary work as part of reviewing this technical candidate.
