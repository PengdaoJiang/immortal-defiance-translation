# Independent technical review: typed missing-note null hash

## Decision

**PASS for this exact narrow technical candidate. No candidate change requested.**
The parent `/root/resume_translation_work` may use this independent result when
applying the pinned candidate through the sole authorized formal outlet.
This review does not apply the change and grants no literary acceptance,
permission to install prose, native-current status, volume acceptance or M6
acceptance.

Reviewer: `/root/resume_translation_work/review_missing_note_hash`, distinct
from the candidate author `/root/continue_m6_reading/support_missing_note_hash`.

Reviewed candidate: `missing-note-hash-compat-20261110/combined_adjudication.py`,
48,544 bytes, SHA256:
`0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.

Compared source: `latest-main/scripts/optimized_translation/combined_adjudication.py`,
47,989 bytes, SHA256:
`aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7`.

Author manifest SHA256:
`bda02a719385fcec4f5875f555a309ef3fd7e70bb7f56383e692e8a678e2ea48`.
Author patch SHA256:
`d152a3b994ad2cf75fd9b580b0118092709aab5da0298dbabc0faa34e8f155b4`.

## Exact review and original identities

Read the repository `AGENTS.md`, `docs/workflow/optimized-translation.md`, the
relevant combined-adjudication contract, the author's report/manifest/patch,
the exact changed function, its role/source helpers, and the unchanged
`mainline_bridge.apply_content_changes` implementation. Scope is technical,
not literary; no actual final A was read or prepared.

Independently verified every author `input_pins` file and every manifest-listed
artifact by byte count and SHA256, plus every `SHA256SUMS` row. Rechecked the
originals unchanged after synthetic execution. This includes the original
producer roots/deltas, current SU-001141, source/dependencies and the author's
old logs. The recorded author 24 tests / 74 cases and baseline gap result
were inspected and retained, not executed again.

After the new tests, a separate read-only Git inspection at actual HEAD
`42cc6588286a2bd71f566961c924dc48d4dfa369` confirmed all nine author input
pins also match the tracked current bytes. See `READONLY_GIT_SNAPSHOT.txt`.
This is a scoped read of nine named files, not historical replay or full-source
validation. It did not fetch, refresh the index, create Git objects or change
Git state.

Dependency SHA256 identities:

- `mainline_bridge.py`:
  `b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf`.
- `scoped_source.py`:
  `73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3`.
- `test_combined_adjudication.py` (Fixture class only):
  `36e179688c6d6d6b27cd9d36ca6763bf722ee8af770c71d08b0b651e69e14449`.

## Diff and semantic judgment

Only `prepare_combined_adjudication` changed. Compared exact complete source
text for all top-level functions, not just AST behavior, and exact module text
outside that one function. All thirteen other functions, imports and constants
are unchanged. This explicitly includes `_role_group_edges`, `_title_delta`,
`_title_operation`, the role-identity readers and source-index checks. The
provided patch's hunks exactly match an independently generated base/candidate
diff.

The original four-line hash loop now runs immediately after authenticated pure
content application. Its strict checks are retained with one explicit bypass:
only `before_sha256 is None`, for `notes` actually absent in the selected base
segment, with a successfully authenticated `add`, exact `before_present is
False` and `before is None`.

This is safe within the pinned dependencies because:

1. The pointer kind, exact source/TID binding, current base, supplied aliases,
   source text/hash and role/frozen-input identities are still validated.
2. `apply_content_changes` makes its own deep copy, requires exact bool presence
   values, checks actual key presence and typed before equality, enforces the
   operation/presence combination, and permits only a string new value.
3. `segment` in the new predicate is the original selected base segment, not
   the newly changed output. Duplicate same-pointer deltas remain rejected.
4. Neither this reader nor that pure operation writes a result externally.
   A later hash error or the final unchanged-snapshot error returns no plan or
   patches and does not mutate the snapshot's source carriers.
5. A present-null note, present empty string, present nonempty string, an en
   change, or a replace/remove cannot inherit the missing-note bypass. The
   UTF-8 before-hash spelling remains strict, even if the canonical null field
   is also supplied. Both after-hash spellings remain independently strict.

An omitted hash remains the pre-existing legacy behavior. This review does not
recommend broadening alias handling or editing/re-signing any locked P record.

## New independent boundary evidence

`verify_independent_boundaries.py` loads only the existing pinned synthetic
Fixture class. It independently constructs its own combinations and invokes
only the pinned candidate reader over synthetic in-memory P/C/A and two tiny
synthetic source rows. It does not import or execute the author's new test
suite or any old unittest suite.

**19 independent cases passed: 4 expected accepts, 15 expected rejections.**
Detailed case labels, exact rejection reasons and pure-application call counts
are in `RESULTS.json` and `independent-tests.log`.

New accepted combinations:

- Same segment en replacement plus missing-note add, in both processing orders.
- Two actual-shape components with distinct missing-note adds and preserved
  producer provenance.
- A typed missing-note add with both after-hash aliases matching, including
  uppercase hex, Unicode, CRLF and newline bytes.

New rejection combinations:

- A valid note followed by an en bad after hash, and a valid en followed by a
  note bad after hash. Both fail after two local pure applications, with no
  returned output and exact frozen input preservation.
- Canonical null before hash plus a null UTF-8 alias; conflicting simultaneous
  after aliases in either direction.
- An earlier valid missing add followed by present-null, empty-string or
  nonempty-string replacement with null before hash. No prior bypass leaks
  into another operation.
- Duplicate typed adds to the same pointer; conflicting source aliases, target
  aliases, pointer/field aliases, and C identity aliases; stale target base.
- An authenticated note candidate rejected at the final unchanged-snapshot
  check. The generated local payload is not exposed.

The successful run used a Python audit hook after pinned imports. It observed
209 test-related filesystem mutation events, all inside this fresh review
directory, including scratch creation/cleanup, with zero out-of-scope events.
It prohibited subprocess and socket actions during synthetic execution. Input
bytes and simulated Git calls were checked on every success/rejection. The
successful scratch directory is empty.

## Limits and residual risks

- This is a narrow code and boundary review. No actual A consumption, actual
  candidate preparation, scoped QA, entry/tree/install, native mutation,
  cold admission or whole-corpus/full-source QA was performed. Every such
  counter is zero. The real V09 final A remains with its literary chain and
  the parent; this review says nothing about its approval or actual readiness.
- Hash validation order changes. For multiply invalid input a source/content
  error may now be reported before a supplied hash error, and a local deep copy
  may be computed before the hash rejection. This changes diagnostic priority
  and bounded local work, not external writes or accepted content beyond the
  exact null-before case. No performance benchmark is claimed.
- The audit is evidence for these synthetic runs, not an operating-system
  sandbox proof for arbitrary future callers. Its `/proc/self/fd` resolution is
  test-harness-only on this host, not a project domain/platform requirement.
- Direct identity and preserved-function checks are tied to these exact bytes.
  If the candidate/dependencies or the relevant contracts change, assess that
  change rather than treating this report as approval of a different source.
  Parent application should confirm the compared source SHA before writing and
  candidate SHA afterward. The already valid author and independent results
  can be reused for those same bytes without rerunning old suites.
- The author's actual-note observations are inherited only at their recorded
  mechanical limits, with their exact current original byte pins independently
  confirmed here. They are not newly asserted source-paragraph revalidation or
  literary approval.

## Reusable verification

`RESULTS.json` SHA256:
`31ec48519796f25093cf1395c576ae9f8de637a403f27d07884a5aa7741dc0cd`.
`verify_independent_boundaries.py` SHA256:
`23c5f86def5feaeaf89b9e2ae6ca42bd57dced99c92e7e2d86ba23e3275885f3`.

For a genuinely needed new run, copy this verifier to a fresh permitted review
directory, create its `scratch/` subdirectory, and use an exact base checkout
plus the intact candidate directory. The verifier intentionally requires the
pre-application source SHA; it is not a command to run against a subsequently
modified checkout. Do not overwrite old review results.

```sh
P=[historical staging path omitted](date +%s%N)-$$
test ! -e "$P" && python3 -B -X pycache_prefix="$P" \
  /new/review/verify_independent_boundaries.py \
  --repository /exact/base/checkout \
  --candidate /intact/missing-note-hash-compat-20261110
```

## Execution boundary and harness correction

Only this previously nonexistent review directory was created/written. No
checkout source, locked original, formal target, receipt/status, Git index/ref,
Git object, native state or external service was changed. No helper was spawned
or contacted. All Python invocations used `-B`, with an externally selected
previously nonexistent pycache prefix; both prefixes remained nonexistent.
The only recipient of review reports is the assigning parent.

The first run stopped on a test-harness false positive during temporary cleanup:
Python supplied `index.json` relative to `dir_fd`, while the first audit hook
resolved it against the working directory. That removal was of the synthetic
file inside this review directory, not an attempted project write. The hook was
corrected to resolve descriptor-relative paths; the second complete run passed.
This was not a candidate failure. The first log/invocation and its 1,629-byte
synthetic scratch files remain under `attempt-1-*` without overwriting any old
original. No denied external action was retried and no access boundary changed.
