# V13 unit-note presence: bounded technical reception candidate

Author: `/root/continue_m6_correction/prepare_v13_anchor_compatibility`.
Formal writer: `/root/continue_m6_correction`.
Status: candidate only; actual independent technical review and the parent's decision are required before application. No literary judgment, acceptance or installation is claimed.

## Actual observation and chosen repair

I read exactly the 88 target JSON files selected by the existing V13 contract, `SU-001992` through `SU-002079`, and inspected unit IDs and root `notes` presence/type. Exactly 53 contain `notes`, all strings, and 35 lack the key. Missing IDs are 2009–2015, 2032–2039, 2056–2060, 2062–2063, 2065–2072 and 2075–2079, with the usual six-digit `SU-` prefix. The exact ordered census is retained in `observed-note-presence.json`, without copying prose or note values.

The original `unit_invariants` incorrectly requires all root notes to exist. This candidate supplies an explicit authenticated pre-install baseline only for the exact ordinary whole-V13 scope. It preserves every original complete string and every missing key, rather than filling missing keys or replacing the original condition with a presence count.

No external contract, manifest or frozen role schema changes. The only new internal Python parameter is:

`unit_invariants(documents, *, note_baseline=None)`

- With no baseline, the old all-present requirement and all existing ID/segment/presence checks remain unchanged.
- A supplied baseline is permitted only with the ordinary whole-volume contract, `TR-V13`/`V13`, and the exact ordered 88 IDs `SU-001992`…`SU-002079`.
- The baseline must be a complete ordered list bound to those IDs. Every unit then compares key presence and, when present, the entire string value and string type. Empty strings remain present; absent and null are never conflated. Unknown present-value types are rejected, matching the observed string-only V13 baseline.
- Prepare supplies its already authenticated `snapshot` bases to both base and literary checks. The unchanged exact base-subject pin authenticates the baseline; the unchanged full-document census authenticates every non-English field.
- Apply captures V13 notes from the same pinned pre-install `snapshot` once, before installation, and uses that same list for staged and installed checks. It never treats staged or installed documents as their own baseline. This adds only the scoped 88 target-document snapshot reads during V13 apply, not source reads, QA or historical traversal.
- Ordinary other-volume calls pass `None`. All V07/narrow calls, contracts and functions remain byte-identical. Supplying a baseline to those routes is explicitly refused.

Only `unit_invariants`, ordinary `prepare` and ordinary `apply` change. Removing the added baseline assignment/keyword wiring from the latter two yields ASTs identical to the original functions, including complete census, lifecycle inversion, subjects, exact payloads, prestate guards, QA reuse and rollback. No generic reader or alias policy changes.

## Exact source and patch identities

- Assigned HEAD: `3e10a46e9e6cf5b424ee0fc73461d7c4cd16a26c`.
- Delivery-observed HEAD: `7cf5c0cd8cfbe98555a52bcf966b96af95e1944e`; no history replay or rebase was done. The candidate is bound to the unchanged exact helper source below.
- Active external `volume-scope-candidate-20261110/receive_volume.py`, before and after: 120,197 bytes, SHA-256 `c3107590ac9827f1a0f92a12a165f59128adcc6f6c6101e39543fb8c7ec01cef`.
- Candidate `receive_volume.py`: 121,624 bytes, SHA-256 `d52aad98eddbfb014f515c29af35d7d525ff892acb3155a14058e1f8a8f0b1cd`.
- `candidate.patch`: 4,018 bytes, SHA-256 `c7c684a445e7845c4ef501273b6e14b6fa21c2b19d34bc7fb5dee6316adc051f`; +27/-6 lines. Its paths target only `receive_volume.py` in the existing external helper directory. Read-only `patch --dry-run -p1` passed there; the patch was not applied.
- Scoped identities, authorship and test records are in `identity.json`.

## Limited proof, including the recorded instrumentation correction

One bounded run: 9 test methods, 22 subcases, about 0.18 seconds. Synthetic documents follow the actual 53-present/35-missing ID pattern but contain synthetic note values and one synthetic paragraph per unit. No prepare, source reader, pipeline, QA or writer is executed. The tests reuse the previously recorded actual census, rather than rereading all actual target files.

Coverage: unchanged 53/35 shape accepted with the explicit baseline; missing-key additions (including empty/null), deletions, full-value/type changes and a same-count presence swap refused; wrong target/baseline order and count refused; segment counts/presence unchanged; ordinary all-present and V07 default behavior unchanged; all narrow functions and unchanged source functions exact; prepare/apply remainder ASTs exact; isolated execution of only the new baseline assignment and invariant calls proves snapshot-origin capture and reuse for staged/installed documents; existing census and lifecycle inversion still reject non-English changes.

Eight methods passed on the initial run. The final shortened-scope assertion in test_05 was blocked earlier than expected because the test changed `UNIT_IDS` without also changing its synthetic paragraph count. This was a fixture dimension error, not an acceptance failure. I changed only that test's local unit/paragraph counts to 87, reaching the intended exact-V13-scope rejection. Only test_05 was rerun: 1 method/3 subcases passed, about 0.003 seconds. Candidate production code was unchanged. Initial results, exact cause/correction and the single-test result are preserved separately. No whole-group rerun or all-green aggregate invocation is claimed.

The V07/narrow evidence here is a bounded default-invariant neighbor check and byte-identical function proof, not a new end-to-end approved-narrow execution.

## Boundaries and remaining risk

The prior actual V13 preflight did read the full selected source scope before failing. Its recorded QA count and formal writes were zero, and no output directory was created. This candidate work did not perform another actual prepare or Chinese source-container read; it does not erase or relabel that earlier read.

I did not change/retest the applied flat-anchor reader, run its 82 cases or any old full suite, run real prepare/source/QA/native/cold/sourcehash, create a historical mirror, change P/C/A, prose, old technical locks or active code, commit or upload, spawn/contact another helper, or touch the stopped V08r3 directory. All new files stay in this candidate directory.

This proves only the bounded note-presence correction and its stated neighboring checks. It does not prove the actual V13 reception will pass every later gate or authorize installation. Actual independent review and the sole formal writer retain those decisions.
