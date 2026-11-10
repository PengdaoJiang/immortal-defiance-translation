# V04 frozen A reading/direct-input compatibility candidate

## Result and exact state

Candidate only, not installed. Sole formal outlet remains `/root/advance_translation_m6`.

- Candidate `combined_adjudication.py`: **57,854 B**, SHA256 `5d4643ce2389aa442ec80b21cbd1f0708d70bb7e1c7e04918595b410f19ce77b`.
- Formal source remains **48,544 B**, SHA256 `0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.
- Full source diff: `MINIMAL.patch`. AST audit: only existing `prepare_combined_adjudication` changes, with one new narrow `_flat_chain_edges` helper. Every other existing function, import and constant is AST-identical.
- A remains **9,123 B**, SHA256 `133e325682edde099399d7687990eddff682bb702405b3b48d2a9ab4040350ac`, actual author `/root/advance_translation_m6/adjudicate_v04_321_336`. No A/P/C bytes were edited, renamed or re-signed.
- Initial source basis was `c30ad14ed01c002148015f5e68ffcb59baade826`. One preflight at that stale HEAD correctly rejected before calling the actual reader. The parent explicitly authorized the advanced current HEAD `395727840885f9671fec8cbe2304a355db4bbbaf`; source/A pins were unchanged. The one actual pure reader invocation then exited **0** at that HEAD. Later report assembly observed `9e74a03fc5569c31e9cbda29a8d845c3bb108491`; that is not claimed as the tested HEAD.

## Narrow behavior

1. Accept only the existing explicit `complete_effective_P_C_two_roots_and_six_children_personally_read` alias in addition to `complete_effective_assigned_P_C_chain_read`. At least one must be present; every present known field must be literal `true`. Explicit false/null/wrong types/conflicts cannot be masked. `confirmed_by`, actual final adjudication and the existing independent identities remain required. Unknown similar phrases confer nothing.
2. That specific assertion, and the observed flat-chain input expression, require one component, exactly two distinct P/C roots and exactly three distinct own children per root. The eight paths cannot overlap. The flat A list must match those exact roots/children, not merely have length eight.
3. Read the observed A `target_inputs`, `complete_locked_P_C_chain`, `source_inputs`, `interfaces`, `selected_support_inputs` and `inherited_previous_A` as explicit selected rows. All five direct dependency partitions must exactly correspond to the actual locked P and C partitions, with `interfaces` mapped only to their observed `interface_inputs` spelling. C `producer_artifacts` must be exactly its selected P root and all three P children. No reading boolean, statistics or unselected nested reference chooses an edge.
4. Actual A/P/C manifest identities and roles are checked, including explicit `canonical_task_id` values on P/C roots and manifests. Each declared row's bytes/SHA/current Git blob is checked. Declared commits must be full commit-shaped provenance, not an instruction to read an older tree or a claim that old commit membership was revalidated. Different valid historical commit labels do not invalidate unchanged exact current bytes.
5. A/P/C source guard declarations and explicit external index identities must match the authenticated current admission. Declared source kinds and selected range offsets/bytes/row counts/SHA must match that admitted index; this does not scan the whole source or claim every declared historical range was freshly read. The external index path stays provenance and is not followed as an extra runtime dependency.
6. If `target_bases` is also supplied, it must be valid and exactly agree with `target_inputs`. Presence of canonical `direct_P_C_inputs` alongside the flat expression explicitly rejects as an unsupported mixed representation; it is never silently ignored or used as fallback. Existing canonical one/two-component readers remain in place.
7. The actual P delta also declares `source_ids`; an explicit value must agree with the existing authenticated source binding. Existing source anchors, target/base identity, before/after hashes, overlap/all-change selection, holds, pending requirements and candidate preservation guards remain effective.

This is an observed format reader, not a new framework, schema registry or literary judgment. Other unobserved protocols still stop. The original author fields, limits and actual-use judgments remain in their exact locked originals.

## Verification actually performed

`test_read_confirmation.py`: **24 affected synthetic tests passed**, with subcases for canonical success, alias success, conflicts and bad/null/missing types, root/child omissions/extras/duplicates, wrong identities/roles, per-partition mismatch, C P-artifact selection, commit/blob/bytes/SHA conflicts, source guards/index/ranges, source-ID disagreement and unchanged global candidate refusals. Two small canonical fixtures were compared with the unchanged original reader. No broad old repository test suite was run.

The one actual `prepare_combined_adjudication` call, using real `Snapshot` and `scoped_source.read` with authenticated index v2 (539,241 B, SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`), completed to final in-memory plan:

- 1 actual component; 16 units / 1,104 paragraphs; 24 `en` replacements; 11 returned payload files / 221,242 B.
- The A's exact selected tables were 8 chain rows, 16 target rows, 2 source rows, 2 interface rows, 32 support rows and 3 inherited previous-A rows. Every selected row was retained in plan inputs.
- One scoped source read: 687,983 B. 65 distinct Snapshot payload paths, all within those explicitly selected inputs and the A's own outputs/root. No whole admitted source payload, older Git tree or recursively referenced historical payload was read.
- Plan 46,749 B, SHA256 `c167f9c29a556a215aff1ea7fe179c640d623d756020a358d35b3f364bb8e723`; elapsed pure reader 0.459124 s. The plan/payloads were kept in memory, not installed or materialized as a candidate tree.
- Exact original P `after` values were compared against all returned target documents, with every other target field preserved. All A/P/C files, 16 formal target files, selected formal code and Git index were checked byte-identical before/after. Source index also remained byte-identical.
- **Formal QA 0; entry.prepare 0; Git object/tree/index/ref writes 0; formal installation 0; native/cold/full-source rebuild 0.** The observation script asserts the relevant entry/QA modules were not imported and restricts Snapshot Git operations to current-snapshot reads.

Detailed results: `TEST_OUTPUT.txt`, `ACTUAL_A_OBSERVATION.json`, `ACTUAL_A_OUTPUT.txt`, `MINIMAL_CHANGE_AUDIT.json`. The prior preflight refusal remains separately in `HEAD_PREFLIGHT_REJECTION.txt` and `HEAD_ADVANCE.txt`; it is not counted as an actual reader call.

Every process that imports project code was launched with `python3 -B -X pycache_prefix=<new previously nonexistent /tmp path>`; launch guards and scripts assert those conditions before project imports. No cache was deleted or re-used.

## Handoff conditions

Independent technical review must examine this exact candidate SHA and full diff before the parent decides installation. This result proves this bounded pure reader and these synthetic cases only; it is **not** formal prepare/QA, acceptance, installation or native-current certification. Later unrelated HEAD movement should rebind unchanged direct input identities at the current formal outlet, not recreate literary artifacts or rerun old P/C/A reasoning. Any changed selected content, source basis or actual dependency must still stop under the existing guards.

No official source, literary root, Git index/ref, ledger/status or formal prose was written by this worker. No helper was spawned, no full repository/tree was copied, no upload or active GitHub synchronization occurred. Literature remains 711 units / 42,525 paragraphs and 4/13 volumes at this assignment boundary; this technical candidate changes no progress. M6-only, stop after M6; no M7, publication, cleanup or resumed legacy helpers. Drive frequency is unchanged.
