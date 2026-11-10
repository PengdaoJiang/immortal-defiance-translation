# Independent technical review: title patch metadata compatibility

Reviewer: `/root/continue_m6_reading/review_title_patch_metadata`.

## Conclusion

**PASS within the assigned narrow scope. No candidate defect found.** The exact proposed reader can be handed to the sole authorized formal outlet for its normal current-HEAD checks and actual scoped QA. This review is not formal prepare, QA, installation, new literary adjudication, M6 completion, or M7 authorization.

The actual compatibility failure is justified: the frozen V08 SU-000912 title delta explicitly contains `patch_ids: []`; the old exact field-set check rejects it before source-heading binding. The candidate accepts precisely that optional field, authenticates it, and keeps legacy omission behavior.

## Exact code and evidence identities

All SHA-256 values below are complete. The complete pin inventory is in `PIN_AND_DIFF_AUDIT.json` and this directory's `PINS.json`.

- Fixed review commit: `ebeb1e88a76b5088b9d53142773bc9957bde04f2`.
- Fixed and observed scripts tree: `63f98996cda75c398a4ed498c9407b1c0fa4eab4`.
- Original `scripts/optimized_translation/combined_adjudication.py`: 37,567 bytes; `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`.
- Candidate `combined_adjudication.py`: 38,169 bytes; `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`.
- Author `PINS.json`: 4,333 bytes; `4d436193eb36a2b78a241582eb9be3d4afaf29575ea53b9ae04b5ee130181b77`.
- Author `MINIMAL.patch`: 2,456 bytes; `176758ae14b2aa979be749c23bd34e10aceadf536f232c8c49bd9f74386bf0e5`.
- `mainline_bridge.py`: 20,780 bytes; `b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf`.
- `scoped_source.py`: 7,765 bytes; `73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3`.
- `novel_pipeline.py`: 1,386,515 bytes; `0ecf023d1d45d0dc3853f11144625fd690aef636a9de4297e573a7e94e0b7f6d`.

The live repository advanced during this independent review. Initial observed HEAD was `ad2902b80aa21bd1b6c42768c61eaec3fc70220f`; the static audit later observed `4df2b3c1cc13a466c99c43d413ecdbe7efa93820`. The parent confirmed the intervening work was independent V04 evidence/reception. The fixed original and current code bytes, scripts tree, selected V08 roots/title bytes and other pinned inputs were independently identical when audited. No old HEAD was presented as current, and the real A was not replayed against a stale HEAD.

## Minimality and unchanged safeguards

The two-hunk candidate diff was independently regenerated and matched `MINIMAL.patch` byte-for-byte. Reversing exactly the field-set expression and six inserted lines restores the original script byte-for-byte. AST comparison finds changes only in `_title_delta` and `_title_operation`; all other top-level nodes are identical.

1. `_title_delta` requires all 18 original fields and allows no additional field except exactly `patch_ids`. Unknown keys and aliases still reject. The pointer remains `/chapter_title_en` only. Exact P-owned output, C direct selection, A exact pointer selection, source original direct edge, target allowlist/current base, Git blob, producer identity and exact UTF-8 before/after checks remain in the original path.
2. When explicitly supplied, both candidate and source metadata must be exact lists containing only nonempty exact strings, with no duplicates. Empty lists remain valid. List/string subclasses, malformed members, missing source metadata, different membership, case or order reject. No new patch-ID spelling regex or normalization is introduced.
3. The comparison is to the authenticated selected `SourceUnit.patch_ids`, in original order. Source generation at `novel_pipeline.py:3114–3134` uses `list(heading_record.patch_ids)`. Its serializer at `20003–20006` writes `asdict(unit)`. The separate evidence summary at `4654–4661` forms a heading/body union and is not read by this code.
4. The exact admitted source index, source basis, bounded source-row hashes, all existing source heading/unit/target-document checks, three distinct actual role identities, current target checks, complete selection and existing plan rechecks remain unchanged. No source repair, literary approval or metadata mutation route is added. Normalized target operations remain title replacement only, while exact original title evidence remains pinned in provenance.
5. Legacy deltas without the optional field keep the old behavior, including when a synthetic source metadata field is absent or malformed. This is deliberate compatibility, not a newly added bypass. The extension does not claim support for a changed or unadmitted source basis.

## Independent checks performed

`test_independent_title_metadata.py`: **9 independent test methods passed**, with focused subcases for all 18 missing required fields, closed unknown-key set, candidate/source type and member validation, duplicates, ordered/case-sensitive equality, heading/body separation, unchanged legacy behavior, selection/direct edges, original guard differential outcomes and input nonmutation. The baseline is loaded from its exact pinned Git bytes, not an old `.pyc` or an author test fixture.

`audit_pins_and_minimal_diff.py`: all author input and output pins verified, including exact fixed-Git/worktree correspondence; exact two-hunk diff verified. Only the indexed 679-byte SU-000912 source-unit range was read from the source JSONL, and its range SHA-256 matched `ac187c84a75032168cd2a851669e6daa3def0f23778b3544eab4e3679e79b219`. It contains the expected source line 57572 and heading patch IDs `[]`.

`verify_actual_selection_evidence.py`: independently inspected the fixed exact A/P/C JSON selections without executing the real A reader. The selected body contains **13 en + 1 complete notes field**, plus **1 title**, with **16 target bases and 10 changed files**. The complete SU-000914-P0054 note `after` hash is `63bf7ae60e8c73e555536923bf6c32f0fd8c2e966c6bb623aa9ff155b3ecfd6a`; title `after` hash is `1cb77fcce591a8af4c97af56abf1bf493255cfbc702fe419e2b5dd07dd314de2`.

All 20 author synthetic tests and their output were read, not unnecessarily rerun. The author's exact real-A reader and recorded observation were also read and pinned: 15 in-memory operations, 16 units, 908 paragraphs, exact complete note/title after checks, 0 QA, no formal prepare/tree/install or persisted plan/payload. That recorded run is author evidence, not an independently repeated real-A execution. The recorded read-only Git allowlist, QA trap, import exclusions, before/after input checks and assertions support its stated boundary.

The first independent synthetic run had one reviewer-fixture error: a Python `set` was passed to the fixture's JSON serializer, which cannot represent a JSON value. This did not expose a candidate defect. That impossible JSON case was removed; `INITIAL_FIXTURE_ERROR.txt` retains the original failure. The final portable suite passed after its exact pinned-Git baseline loader was added.

## Portable test retention

Author suite: `../title-patch-metadata-compat-20261110/test_title_patch_metadata.py`, 11,488 bytes, SHA-256 `da7af7b3de76cc4b148afc51cc1139330d43dcb14d46fa7927e25b05e17e4d98`. It accepts `--repository` and optional `--candidate-modules` and can be retained under the existing optimized-translation test area without a permanent sibling-directory dependency.

Independent suite: this directory's `test_independent_title_metadata.py`. It likewise accepts `--repository` and optional `--candidate-modules`; omission tests the repository module after installing this exact candidate. Its only historical dependency is the exact already selected fixed Git source version, loaded read-only with a complete code SHA check. It does not depend on either scratch directory's name.

For an authorized targeted reproduction, choose a genuinely new prefix first:

    test ! -e "$P" && test ! -L "$P"
    python -B -X pycache_prefix="$P" test_independent_title_metadata.py --repository "$R" --candidate-modules "$CANDIDATE_MODULES"

The exact implementation and review have already been tested here; this invocation is a portable reference, not a request to rerun them before each formal reception.

## Boundaries

Only this new review directory was written. No changes were made to R, the author proposal or locked P/C/A. No existing full/old suite, formal QA, actual real-A reader, formal prepare, tree construction, install, source rebuild, cold admission, native operation, commit, GitHub/Drive action, helper spawn or peer messaging occurred. Project-code imports used `-B` with a distinct previously nonexistent `[historical staging path omitted]` pycache prefix, checked before each run. No cache was deleted.
