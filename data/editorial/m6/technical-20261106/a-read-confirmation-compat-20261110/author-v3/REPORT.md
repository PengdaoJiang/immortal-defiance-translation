# v3: bounded fixes for all independent v1/v2 findings

Candidate only, awaiting independent incremental review. v1 and v2 remain blocked and uninstalled; every frozen file in both versions was checked against its original manifest and remains byte-identical. Their historical successful pure-reader observations are preserved, not relabeled as v3 execution or an installation PASS.

## Exact deliverable

- `combined_adjudication.py`: **61502 B**, exactly **2696 B more than v2**, SHA256 `90e46073f6108b5926245fe8a03cca72b81b5713c624423a260df9376c6dc157`.
- Complete v2-to-v3 delta: `V3.patch`, **9782 B**, SHA256 `be641018391251ab7cff27eefd5812ebc013e830c6b25d3b3415f069f77816ec`.
- The original formal source remains 48544 B, SHA256 `0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`. The frozen v1/v2 differences plus `V3.patch` retain the complete change; no redundant formal-to-v3 full patch is delivered.
- AST audit permits changes only to `_counter_producer`, `_role`, `_flat_chain_edges`, and `prepare_combined_adjudication`. No functions were added or removed; every other v2 function, import and constant is AST-identical. In particular, the precise v2 C alias schema/role handling and existing source_ids guard remain unchanged.

## All reported holes closed

1. **Source selection is an enforceable explicit input.** In the observed flat protocol every source-file row must have a nonempty explicit `selected_ranges`. Existing per-range admission checks still verify exact unit, offset, bytes, row count and SHA. Each A/P/C manifest builds a source-file-to-selected-unit-set mapping; all three mappings must match. Each selected source file must explicitly include every target unit before execution can reach the existing scoped source reader. Therefore a target is never used to fill a missing source choice. Matching additional interface ranges remain legal read-scope provenance, without adding target files or literary acceptance. Reordering an otherwise identical range set is harmless. No whole source is scanned.
2. **Every canonical target assertion must agree.** Optional `target_bases` on A, P or C input manifests is validated independently through the exact row reader and compared with that document's `target_inputs`. Empty/null/bad/conflicting canonical values cannot fall back to the alias.
3. **A identities remain internally consistent.** An explicitly present AI `canonical_task_id` must equal the selected adjudicator. A root canonical adjudicator ID, producer ID and counter-reviewer ID must agree with its selected actual adjudicator/component identities. Present malformed/conflicting assertions reject instead of disappearing.
4. **All declared C upstream roots are checked against current selected evidence.** The existing explicit-upstream loop now also checks C `producer_output_lock`. It receives the same Snapshot used for selection, compares typed path/bytes/SHA with the selected P root, validates optional commit provenance syntax and uses the existing exact row verifier for any supplied Git blob. This applies to `P_root`, `input_freeze_ref`, `exact_producer_root` and `producer_output_lock`; optional bad Git/commit values cannot be masked. Valid old commits remain provenance only: no older tree is fetched or replayed.
5. **A/P/C root `input_lock` assertions must select their actual own input child.** If present, each descriptor must have valid typed path/bytes/SHA matching the unique selected input manifest before its row is verified. Optional Git blobs and commit provenance also remain binding. No conflicting descriptor is followed as a substitute child.

The changes enforce already-declared evidence. No original A/P/C file, author identity, prose, dependency list or frozen signature was edited or recreated.

## Focused verification

`test_v3_review_findings.py` uses the independent reproducer's properly encoded two-unit synthetic Snapshot fixture and root re-freezing helper, retained as source in this deliverable. It executes only the new findings and directly adjacent positive/negative assertions, not the old author suites or original independent scripts. Final result: **75 cases, 75 expected outcomes, zero unexpected outcomes** (`TEST_RESULTS.json`, `TEST_OUTPUT.txt`).

Coverage includes:

- A-only and all-role choices of the wrong genuine admitted unit, with zero subsequent source-reader calls;
- differing extra selections even when every role covers the target;
- missing selections and missing target ranges in either source kind across A/P/C;
- matching extra interface selections, target-only selections and harmless set ordering;
- invalid versus matching canonical target lists on all three roles;
- A root P/C and A/AI canonical identity assertions;
- A/P/C input descriptors, wrong SHA/bytes/Git/commit, and valid old commit provenance;
- C producer_output_lock and P_root Git/commit/SHA conflicts, plus precise alias-only and matching optional-Git successes;
- retained source_ids, source-guard and false-canonical-reading refusals.

The final descriptor tests explicitly detach redundant descriptor objects from the fixture's selected child rows before modifying them. Thus a bad redundant assertion cannot accidentally fail only because the test altered a selected output row. Only the final `TEST_RESULTS.json`/`TEST_OUTPUT.txt` are retained as test-run evidence; duplicate development output is not part of the delivery. The candidate source pin is unchanged.

Per the parent's final instruction, **this v3 round adds 0 actual full-slice reader calls, 0 whole-repository QA, 0 native/cold runs**, old author-suite reruns 0, formal QA/entry/install 0. The retained prior evidence consists of exactly one v1 V04 call and one v2 V08 call, not repeated here. The actual valid inputs are unchanged; the earlier v1 V04 and v2 V08 observations remain historical successful reads under their own exact source identities. This report does not claim v3 was run against the actual full slices. No prepared tree/payload output, Git object/index/ref, source, literary root, ledger, status, native state or remote was written. Every process importing project code used `python3 -B -X pycache_prefix=<fresh previously nonexistent /tmp path>` with guards before imports. No cache deletion/reuse, helper, upload or whole-repository copying occurred.

## Handoff

Source pin and 75/75 result were sent immediately before report assembly so independent incremental review could start without waiting. Review this exact v3 source, `V3.patch`, all final cases, and `MINIMAL_CHANGE_AUDIT.json`. `PINS.json` and `ARTIFACTS.sha256` retain exact identities; `V1_V2_PRESERVATION.txt` preserves the old-version checks.

Sole formal outlet remains `/root/advance_translation_m6`. This is not an installation PASS or literary approval. No paused writer/helper resumes. Drive frequency is unchanged. Work remains M6-only, stopping after M6; no M7, publication or cleanup.

## Necessary retained v3 files

- `combined_adjudication.py` and `V3.patch`: the exact install/review candidate and only new source delta.
- `test_v3_review_findings.py`, `TEST_RESULTS.json`, `TEST_OUTPUT.txt`: reproducible affected cases and final outcomes, including the specific refusal reasons.
- `MINIMAL_CHANGE_AUDIT.json`, `V1_V2_PRESERVATION.txt`: change bounds and untouched frozen-history evidence.
- `PINS.json`, `REPORT.md`, `ARTIFACTS.sha256`, `ARTIFACTS.bytes`: identities, concise scope and inventory.

No target prose/payload, candidate tree, full repository, cache, native state or historical chain mirror is retained here. v1/v2 historical files were not changed or removed.
