# Counter root identity compatibility candidate

Status: focused technical candidate, pending independent review and parent integration. No literary acceptance is asserted. The assigned parent remains the sole formal writer.

## Deliverables

- `combined_adjudication.py`: complete isolated candidate for `scripts/optimized_translation/combined_adjudication.py`.
- `combined_adjudication.patch`: unified diff against the selected unchanged repository script.
- `test_counter_identity_compat.py`: focused test runner loading the candidate first, then existing dependency modules and the existing small synthetic fixture.
- `targeted-tests.log`: final passing run, 24 tests, 0.141 seconds.
- `targeted-tests-run1.log`: retained first run, 23 passed and one test-harness KeyError. The real P delta has optional `change_count` absent. The test assertion was corrected; production candidate bytes did not change between runs.
- `REAL_ROOT_READ.json`: bounded disk-read parsing results and identities of the eight real P/C root/output files.
- `launch.txt`, `launch-run2.txt`: actual guard path and unique external pycache prefix for each launch.
- `ARTIFACTS.sha256`, `ARTIFACTS.bytes`: deliverable identities, excluding the two self-describing identity lists.

## Exact technical change

The unchanged generic `_id` continues to read canonical spellings only. The new `_counter_lock_id` is called only while reading a component's C output root and its C-to-P declaration. It permits `worker` and `producer` only when both are present with exact canonical task-path or lowercase UUID syntax, schema equals `m6-independent-counter-review-output-locks-v1`, and role equals `independent C`. It requires distinct alias P/C values and the observed `exact_producer_root` declaration.

Every present canonical C identity (`counter_reviewer_task_id`, `counter_task_id`, `task_id`) must match `worker` and the external component counter ID. Every present `producer_task_id` must match `producer` and the external component producer ID. Missing, malformed, empty or conflicting declarations fail without fallback. Task syntax is not authenticity proof: the externally selected component identities remain mandatory, and no report or input-manifest prose supplies a missing root identity.

Both `input_freeze_ref` and `exact_producer_root`, when present, must agree by exact path, byte count and SHA256 with the selected P root. The existing separate requirement for that exact P root inside the locked C input manifest remains unchanged. The pre-existing three-distinct-P/C/A check, root/output hashes, selected direct edges and all subsequent source/target checks remain in place. The producer root/delta and adjudicator do not gain `worker` support.

## Actual frozen representation inspected

The complete actual C root and input manifest were read. C root: 3326 bytes, SHA256 `5876b8a8a4dcd26de055639d87dfbb41494a7b00ac6909389dc95099384b91ee`. Worker is `/root/continue_m6_translation/review_v06_continuous_slice`; producer is `/root/continue_m6_translation/produce_v06_continuous_slice`.

The C root's `exact_producer_root` and C input manifest's `complete_locked_P_chain[0]` both name the exact actual canonical P root: 5210 bytes, SHA256 `9aa5966154589bab03e6125d5e7710d21bac5d4f5e1eb65686af6b6591091294`. The C manifest also has agreeing canonical counter/task/producer identity declarations. C uses `outputs`; its three children include exactly one `input-locks.json`. Existing `_role`, `_rows`, `collect_rows` and `_selected_edges` can consume this structure without rewriting any original. Both actual root parsings, all six child hashes, and selection of the exact P root and P input manifest from C inputs passed.

The actual P delta's task_id/producer_task_id are canonical and agree. All 25 changes have the same observed field shape, including supported complete `source_anchors`, explicit base-file bytes/SHA, source paragraph IDs, target IDs, before/after UTF-8 hashes and critical Chinese text. The optional `change_count` is absent; the existing reader already supports that. No additional concrete format blocker was found in this bounded inspection. This is not evidence that actual source anchors/current target values or an eventual final A have passed preparation.

The real-root test reads only eight selected P/C originals, 216993 bytes, through a bounded disk-only Snapshot subclass. It does not inspect a Git tree or claim Git authenticity. It rejects any other path or Git operation. All eight original files were compared before/after and remained byte-for-byte unchanged. It reports the declared 1008-paragraph/25-change/983-retention counts mechanically, without making a literary judgment.

## Test scope and results

Final run: 24/24 passed, consisting of 19 new focused synthetic compatibility methods, one real read-only P/C parsing method, and four explicitly selected existing synthetic checks. Parameterized subcases cover:

- Alias-only C roots, agreeing canonical plus alias roots, and identical synthetic payloads for canonical/alias representations.
- Missing, empty, null, wrong-type, free-text, malformed task-path and uppercase UUID aliases; no whitespace or case normalization.
- Unknown/missing schema or role, even when canonical IDs are also supplied.
- Conflicting canonical aliases; missing root identities despite canonical IDs in the input manifest; wrong external C/P IDs and wrong producer linkage.
- Empty external IDs, every P/C/A identity collision, alias P/C collision, and no alias authorization for producer/delta/adjudicator or the generic identity helper.
- Missing/malformed/mismatching exact P root, independently contradictory upstream-root spellings, and missing exact P root in C inputs despite the root's explicit pointer.
- Unchanged root/output hash checks, canonical `files`/`outputs` compatibility, null future P roles, ordinary same-target two-component provenance, and existing canonical C-to-P checks.

These are synthetic candidate preparations, not real literary approvals. Four existing tests were reused by exact method name; the full historical suite or chain was not rerun.

## Source loading and reproduction

The parent-specified guard address under the outer H does not exist. The actual same-named supplied guard is `H/H/three-slice-reception-independent-review/reject_legacy_pyc.sh`, where the first H denotes the integration directory. Both launches ran that exact read-only guard against `H/latest-main`, verified a new non-existing external `[historical staging path omitted]...` prefix, and invoked Python with `-B -X pycache_prefix=...`. The test asserts it loaded this candidate module and that the external prefix still does not exist. Existing caches were not deleted, inspected for contents or changed.

From the outer integration directory, use a new log filename and fresh prefix for independent review:

```sh
sh H/three-slice-reception-independent-review/reject_legacy_pyc.sh "$PWD/latest-main"
prefix="[historical staging path omitted](date +%s%N)"
test ! -e "$prefix"
TMPDIR="$PWD/counter-identity-compat-20261110/synthetic-scratch" \
  python -B -X "pycache_prefix=$prefix" \
  counter-identity-compat-20261110/test_counter_identity_compat.py
```

## Precise untested and unwritten scope

- No actual final A was created, substituted, inspected or run through prepare. Actual final A and scoped QA remain the real literary chain's later work.
- No source-index admission, actual source/target files, target mutation, full-book/cold/full QA, full historical chain replay, source regeneration, native build/query/sync, installation, receipt/status edit, Git command/write or remote operation was performed.
- No literary content, frozen P/C root or child, repository script, source, formal target, old lock or original signing field was written or normalized. Only this candidate directory received files and temporary synthetic data.
- No new schema/role beyond the exact observed independent-C root is supported. Syntax checks do not establish that a task really executed. Broader unknown C representations, other adapters and all other suites were not certified.
- The selected script in R remains 26259 bytes, SHA256 `96d3898bc905b61fbe5b0d24235489dec82a2d31f309c5a727b053c7da06821a`. Candidate is 28254 bytes, SHA256 `d79ef45600a4ce75aa57fd5d70ced6326b656c5a99792c87e27770ff67869001`.

No delegation or peer exchange occurred. No CLI agent, publication, active upload, M7 work, cleanup or efficiency experiment occurred.
