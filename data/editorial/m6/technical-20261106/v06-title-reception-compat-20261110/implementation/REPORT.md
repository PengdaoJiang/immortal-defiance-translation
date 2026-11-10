# V06 one-title reception compatibility proposal

Status: completed technical proposal, not applied; independent technical review pending. Author: `/root/continue_m6_reading/support_v06_title_reception`. Sole formal outlet remains `/root/continue_m6_reading`.

## Deliverables and exact identities

All work is confined to the new `H/v06-title-reception-compat-20261110/` directory. `PINS.json` records complete byte lengths and SHA256 values for inputs, three suggested source files, patch, tests and observation. No project source, target, original P/C/A, receipt, ledger, Git index/ref/object, native state or remote was written.

Suggested source files:

- `proposal/combined_adjudication.py`: 37567 bytes; SHA256 `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`.
- `proposal/scoped_source.py`: 7765 bytes; SHA256 `73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3`.
- `proposal/receive_title_aware_rolling_slices_20261110.py`: 32996 bytes; SHA256 `fe48d105fe388b3bfb3e0aa099ec507c78d565e5d7f48c08a5b86773de25fcd3`.
- `MINIMAL.patch`: 32697 bytes; SHA256 `6997b3c3d1980b9d68d3a2b407b8901a7cb0e8d896b6b08a8bfa70d56b6e1b1d`.
- `test_title_reception.py`: 22662 bytes; SHA256 `462e874ab54b3fc5c1b8842ca44cad2192f7f5afe01f4ea585e2f9bc77de6913`.

Code baselines: exact original combined SHA256 `2fd7424df0eb0eb66e8165cb8cf4a2e9ea8cc4f56203c533a9a7b758ae19369a`, scoped-source SHA256 `acae28342e59e9cd7ca8ad1538d11709d9326bbc56cbd9300c00a57fbcc600d8`, and latest externally retained receiver SHA256 `632120696793326b3fbd3ce1054ddc7e08b269f6c42e4dec1f883783409028ad`. The original receiver SHA256 `7ac5969114741ffc269643fdc9a0fcf0d1fddd7e030afaef341aca26a431db83` is untouched. The new receiver preserves all latest mappings, including V04 273–288, V07 676–691 and V08 891–906, and adds V06 522–537.

The patch has two project-script modifications and one external receiver successor diff. Its receiver header is relative to H, not a request to create `R/H/`. After independent review, the parent should apply the two exact script copies in R and place the successor under the existing external `H/H/` helper area. This author has not done either step. No entry.py change is necessary for the title feature itself: it already uses the combined reader, scoped-source QA and existing tree preparation.

## Existing capability and bounded extension

`mainline_bridge.apply_content_changes` already implements exact typed `/chapter_title_en` replacement. It is reused unchanged. The proposed extension adds neither an acceptance engine nor a registry/service, and does not rewrite or re-sign frozen P/C inputs.

The existing final-A format remains `combined-final-adjudication/v1`, with one or two actual P/C components and unchanged A status, author-confirmation, distinct-identity, root linkage, direct-input, source-basis, current-base, whole-selection, external-plan and freshness checks. V06 continues to have two components: original 28-body P/C and narrow successor 3-body P/C. The title belongs to the original component, not to an invented third P/C chain.

Required extra selectors on that original component:

- `title_change_file`: exact row for `data/editorial/m6/v06/read-522-537-continuation-20261110/title-change.json`, 1820 bytes, SHA256 `a478913e0134acfd93918f3864e8ae9e95c97e1e09d808b1f00ce82069470769`. It must match the original P root's declared `candidate.title_change_file`, its own frozen output and the actual current bytes; an explicit Git blob, if supplied, is also checked.
- `accepted_title_change_pointers`: exactly `["/changes/0"]`.
- In A's existing input manifest, the original component's `counter_inputs` must directly select that same title row from the real C input manifest. The parent reports that C already directly pinned it under `producer_original_root_and_four_children`; this author did not invent or alter C evidence.
- That component's `producer_inputs` must directly select SU531's exact current target base and the authenticated `source-units` original, both already present in original P inputs. Existing A `target_bases`, both `source_inputs`, interfaces and `direct_P_C_inputs` remain mandatory.

If the P root declares the separate title but A omits it, supplies an empty/wrong/duplicate pointer, or C omits its direct title edge, preparation rejects. A separately output `title-change.json` without its declaration also rejects. Only the observed one-change producer-title schema is accepted; unknown fields, paragraph selectors, title add/remove, note changes and source mutations cannot pass this title route.

The original P root is 8881 bytes, SHA256 `00dbf2f2e0189c4e1307992b860777eb50ff50ba68e80edc5a776df8a24be247`; the narrow successor P root is 8486 bytes, SHA256 `97fbcdb8d79c8de2e7f2b73f9440fa296cacc03f66e17683face95e354430deb`. Both roots and all original P children were retained unchanged.

## Heading, current payload and same-candidate checks

The separate title route authenticates unit ID; exact `#heading` anchor; Chinese title; complete critical heading; source line; heading SHA256; source-unit critical SHA256 against the admitted selected source unit and current target; full original base revision correspondence; target file bytes/SHA256/current Git blob; full before/after UTF-8 hashes; and the exact currently present before string. It reads no old target revision object. The original historical revision remains provenance.

Normalized title changes retain `field_kind: chapter_title_en`, the real component/P/C/delta identities, `source_ids: [unit#heading]`, complete heading/line/title and source-unit hashes, before/after hashes, historical revision provenance and `native_mutation_supported: false`. They join all 31 body changes in the same plan and target file map. Body and title edits to SU531 therefore compose before a single final payload is serialized, not in separate installations.

The scoped-source QA wrapper authenticates title headings separately from paragraph IDs. For the intended final V06 candidate, it will report 32 total candidate anchors, 31 paragraph anchors and 1 title anchor, while the unchanged pipeline validator is called once across all 16 units/989 paragraphs. No paragraph is fabricated for a heading. Empty segment-note keys are not introduced. The real pipeline title-translated check receives the same final body-plus-title payload.

The new receiver requires `title_changes: 1` in the external scope contract for `v06-522-537`, while preserving old scope contracts for en-only slices. Its inverse census permits only selected exact en replacements and that selected complete title replacement. It separately counts 31 en changes, 958 retained en paragraphs, one title change and all missing/present segment-note states. Reversing only these selected operations must recover each complete old unit, which preserves all other titles, full unit/segment notes, source bindings, TIDs, presentation and draft statuses. Title before/after hashes must match the selected normalized operation.

Receiver QA checks require 32 total/31 paragraph/1 title anchor counts. Installation still rebinds the actual final A and exact payloads, authenticates the prepared tree and all evidence, and uses the existing one file-set evidence-handoff writer for payloads, six evidence files, installation record and continuation update. No second QA call is added. Current cumulative body-change totals continue counting en only; the installation proof and readable record explicitly count title changes separately. The existing ordinary-Exception rollback guarantee remains; this proposal does not claim crash/power-loss multi-file atomicity.

## Actual read-only P input observation

`INPUT_OBSERVATION.json` and `OBSERVATION_OUTPUT.txt` record the bounded observation. Source access was exactly `Snapshot + scoped_source.read` with the unchanged externally pinned source index SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`, selected scope `[SU-000531]`, 42412 selected bytes/66 paragraph rows. Neither source JSONL's complete Git blob was read.

Observed exact values: line 34238; heading `第546章 妖兵`; Chinese title `妖兵`; before `Yao Soldiers`; complete P after `Demon Soldiers`; heading hash `F4309FF776C4CBC213210120C6C9720BD1E1F83F205B2E1B676732BB3D654471`; unit critical hash `D59F6D20FBE33BA6D82B963F6EBA14A935152A8F775B5F0091B6EE177E2972E2`; current target 19467 bytes/SHA256 `81a3a419c06f1f721858f945ace456b3c34d600d8d19893990820cfecfbaef2c`/Git blob `ca9cae6458b856222a3c6a9f87c75e5656b6ab0d`.

Initial fixed-b05 read completed these bounded reads but its final `unchanged_head` failed because the parent advanced HEAD. It produced no PASS artifact. Following the parent's explicit clarification, the successful observation used fixed commit `7aa0bb65f799f4a74b5d0f109d208c74d17eb7b1` and compared every relevant source/target/code/P original Git identity against b05 and the observed end HEAD `c684b1691f20adf36fe0d2932d76e79a19e03535`. All relevant identities were unchanged. This is not a claim that HEAD stood still, and is not formal prepare freshness. Formal prepare still needs its actual precise current HEAD.

## Executed tests and limits

- 23 new pure in-memory tests passed, recorded in `TEST_OUTPUT.txt`. They include a wholly invented 16-unit/989-paragraph fixture with 31 body changes plus one title in the same plan; exact 989 absent segment-note keys/958 retained paragraphs; omission, C-edge, role, heading, hash, line, source-unit, current-base/blob and full before/after rejection cases; legacy en-only compatibility; receiver preservation/census; separate anchor counts; latest mappings; and static single-validator/existing-atomic-writer checks. All synthetic prose is invented test data. No real final A or final V06 candidate was synthesized.
- 100 existing synthetic tests passed: `test_combined_adjudication`, `test_content_changes`, `test_v07_anchor_format`. They exercised proposal modules via PYTHONPATH, with synthetic temporary JSONL files only inside this new H directory. No Git repository or index was created by these tests. Their temporary files were normally cleaned up; no cache was deleted.
- All three proposed Python files passed AST parsing. Every project import was launched only after a shell check of a fresh never-existing `[historical staging path omitted]...` prefix, using `python -B -X pycache_prefix=...`. The prefixes were never created.
- Test development encountered and corrected only fixture-construction issues: stale synthetic admitted-unit identity and synthetic expanded-selector counts. No failed test was presented as passing; the final logs contain the final complete runs.

Not executed: actual final-A reading/binding; real V06 candidate preparation; real existing pipeline QA; prepared Git tree creation; formal installation or rollback; Git/index/ref/commit/remote writes; native queries/preparation/application/build; whole-book/source admission/replay; literary adjudication. No actual A lock existed for this assignment. The proposal is not literary acceptance, formal QA or independent technical review. The parent must obtain fresh independent technical review, apply the exact reviewed technical changes, and wait for the real A before one formal scoped QA and complete-set installation. Native title mutation remains unsupported and is explicitly marked false; no prior native projection is claimed current.
