# Missing-note explicit null hash: narrow compatibility candidate

## Result and status

Candidate only, not applied. New synthetic suite: **24 tests / 74 cases, all
passed**. One separate fresh synthetic baseline probe reproduced the existing
`explicit before_sha256 mismatch` rejection. The actual V09 originals were
mechanically observed only. **Actual final-A prepares: 0. Actual QA runs: 0.**

An independent new technical review remains required before the parent applies
this source change. No literary approval, formal reception, installation,
native eligibility, whole-volume acceptance or M6 acceptance is inferred.

Candidate `combined_adjudication.py`: 48,544 bytes, SHA256
`0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.
Patch: `combined_adjudication.patch`. Complete artifact and dependency identities
are in `MANIFEST.json` and `SHA256SUMS`.

## Exact source basis

Initial repository HEAD:
`a02cf0e2a56f0000ec44788b0a3c4978bbf86bda`.
Source: `scripts/optimized_translation/combined_adjudication.py`, 47,989 bytes,
SHA256 `aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7`.

The current source already contains the independently applied role-group r2
change. Only `prepare_combined_adjudication` differs in this candidate. All
other top-level functions, including `_role_group_edges`, `_title_delta` and
`_title_operation`, remain identical. `FUNCTION_PRESERVATION.json` records the
comparison. No role-group/title logic, field formats, external identifiers,
source checks, direct-input selection or normalized plan schema is changed.

During this task another writer advanced HEAD to
`029746e7a2c33142e43e04886e3d3288be471075`. This task performed no Git write.
Final protected source/dependency/root/delta hashes still match the original
pins. At the final read, tracked `git status --porcelain=v1` was empty.

## Smallest supported semantic change

The old four-line explicit field-hash loop required a string value and string
hash whenever a key was present. It therefore rejected the observed typed
missing-note representation `before: null, before_sha256: null` before the
existing content-operation validator could establish its meaning.

The candidate moves that unchanged strict loop immediately after
`b.apply_content_changes` has authenticated the normalized operation. Only
this exact hash case may bypass its string comparison:

- Parsed pointer kind is `notes`, with no actual `notes` key in the selected
  base segment.
- The normalized, successfully applied operation is `add`, with
  `before_present is False` and `before is None`.
- The explicit key is exactly `before_sha256`, and its value is exactly `None`.

`apply_content_changes` first checks the real container presence, exact bool
presence types, typed before equality, operation/presence correspondence and
string after value. Thus a claimed missing note, contradictory flags, a
present-null note, replace/remove or nonstring after cannot use the exception.
The operation is computed on a deep copy only. A later hash rejection returns
no plan or candidate payload and makes no external change.

Every explicit non-null hash still follows the previous strict comparison.
`before_utf8_sha256` is not expanded to accept null; that spelling was not the
observed problem. Every after hash remains strict, including null. Legacy
omitted hash keys retain their previous behavior. Present string values still
require valid supplied hashes. No producer record is edited or re-signed.

## New synthetic verification

`test_missing_note_hash.py` loads only the pinned upstream `Fixture` class,
not its old test suite. All role roots, deltas, identities and A statements in
these tests are synthetic memory fixtures. The source reader receives two
synthetic rows; its temporary files are created beneath this candidate's
`scratch/` and removed. No actual literary A is read or fabricated.

The 74 fresh cases cover:

- Explicit-null missing-note add; full Unicode/newline note and present empty
  string result; normalized null before hash and no native-mutation claim.
- Legacy absent hash keys, present-null replacement without a hash, and note
  removal without an after hash.
- Present empty/nonempty string replacement with valid hashes and both hash
  spellings; ordinary en replacements with valid hashes.
- Missing/false/string/integer presence fields, non-null absent-before values,
  actual-present keys claiming absence, missing typed operation fields,
  wrong operations and conflicting field/pointer selectors.
- Non-note null before hash, present-null/string replacement null before hash,
  wrong/nonstring/empty explicit hashes, strict after hashes and nonstring
  after values, and the unexpanded before-UTF8 alias.
- Source/TID/source-ID conflicts, unfinished synthetic A, tampered synthetic
  frozen delta, unchanged inputs and bounded historical access.

Logs: `synthetic-tests.log`, `baseline-synthetic-gap.log`. No old 17/100-test
suite, title suite, whole-book check, source admission, entry, Git tree
construction or installation was run. No timing is claimed as a performance
benchmark.

## Actual locked notes: observation only

`observe_locked_notes.py` reads exact current Git/worktree bytes for two
producer roots, their own locked delta rows and current SU-001141. It never
calls the combined reader, reads a real A or constructs a real candidate.

Original P root: 15,129 bytes, SHA256
`399d743aa8abb4486bafda22dc0db1aeeba7057aedb2266c24ec04b233f557da`.
Its `changes.json`: 29,192 bytes, SHA256
`34141b7f916d33e423c0910ef642d2bcf14a008a65394493d027078df309a40f`.
The actual note is `/changes/5`, selecting `/segments/38/notes`, P0039.
Its complete after note is 465 UTF-8 bytes, SHA256
`2b7f708f3305c9ef224ec01a071f2f823c8b9cc209133b83e594cd1f3bb105ae`.

Narrow successor P root: 7,303 bytes, SHA256
`c68cdb01f134edfecacd377c1bd0bcf8223081bb556fc94b5211a614b86ec827`.
Its `changes.json`: 7,156 bytes, SHA256
`85430e240ae58f10a52d84e27301038d271de144cb8789a8a79016b83412d4b4`.
The actual note is `/changes/0`, selecting `/segments/18/notes`, P0019.
Its complete after note is 511 UTF-8 bytes, SHA256
`9ce0c00692b3debe4a19308f4a8f3b01bb034e6788f85c797e99b0ea32c2c0cb`.

Both explicitly declare add / false / null / null / true. Each actual current
segment has no notes key. Their whole-unit base row, target/source IDs, source
unit hash, full before carrier and full after carrier match the selected
current SU-001141 bytes: 18,419 bytes, SHA256
`38d64658b6c2bd107f016d61941546b722129425347d806d7ec4651cf7980858`,
Git blob `dbf45d2bf7d2b90a8df8a282858227ce9469976b`.
This is not independent source-paragraph revalidation, literary counter-review,
adjudication, actual prepare success or QA. Full observations are in
`LOCKED_NOTE_OBSERVATIONS.json`.

## Portable reproduction

Set R to a checkout containing the four pinned source/dependency files, and O
to this intact candidate directory. Ensure `O/scratch` exists. For every Python
invocation choose a fresh, nonexistent /tmp prefix and test its absence before
the command. Example:

```sh
R=/path/to/checkout
O=/path/to/missing-note-hash-compat-20261110
P=[historical staging path omitted](date +%s%N)
test ! -e "$P" && python3 -B -X pycache_prefix="$P" \
  "$O/test_missing_note_hash.py" --repository "$R" \
  --reader "$O/combined_adjudication.py"
```

For the separate baseline-only synthetic gap probe, choose another nonexistent
prefix, select `R/scripts/optimized_translation/combined_adjudication.py`, and
add `--baseline-gap-only`. For mechanical actual-input observation use another
fresh prefix and run `observe_locked_notes.py --repository "$R"`; the pins are
fixed and a changed real target/root/delta correctly stops the observation.
Each script prints its result; use a new local output filename if saving it.

No A pins were supplied after assignment, so the conditional one-time actual
in-memory A verification was not entered. Application and all real final-A
work remain with the parent after independent technical review.

## Write boundary

All persistent writes by this task are confined to this new candidate
directory. Python was always started only after checking a fresh nonexistent
`[historical staging path omitted]` pycache prefix, with `-B -X pycache_prefix=...`. Synthetic temporary
files stayed under candidate-local scratch. No source text, project source
file, locked original, formal draft, status, receipt, Git object/ref/index,
native state, commit, upload or remote was written. No helper was spawned or
contacted. Parent received short result reports only.

Two construction-time assertions stopped before a deliverable result was
written: an initial generator incorrectly expected only one occurrence of the
content-application line (the title loop has another), and the first observer
attempt selected the last original change rather than the actual note at
index 5. Those local script assumptions were corrected, then the final
candidate and observation completed. They were not real-A/QA failures.
