# FR independent technical review

Status: technical verification only. This report does not apply the patch to the repository, select any literary representation, or confer formal acceptance.

## Result

The locked implementation candidate is mechanically coherent within its stated scope. Its numeric exception is narrowly bound to the actual nomenclature item and preserves the existing English-script path. No technical blocker was found in the reviewed diff or focused tests. The result is suitable for the construction main task to consider; it is not a code merge or a literary decision.

## Verified scope

- All 13 entries in the candidate input lock and all five candidate artifact entries match their byte counts and SHA-256 hashes. The candidate tree hash also matches. The repository source hashes supplied by the task match.
- Reviewed the complete `novel_pipeline.py.patch`, `test_candidate.py`, `replay_candidate.py`, handoff and both lock files.
- Applied the patch only to this report's isolated copy at `build/fr-verification/scripts/novel_pipeline.py`; `git apply --check` and `git apply` succeeded. The focused suite passed all 6 tests. The frozen FR runner and source files were not modified.
- AST comparison confirms the original English-script predicate body was preserved exactly. The only existing top-level function changed is `validate_nomenclature`; the N0 inventory and M2/N0 subject/projection functions checked are byte-structure equivalent at the AST level between baseline and isolated candidate.

## Technical findings

1. `named-individual` is added to the entity category set and to the owner-category mapping for `nickname` and `alias` only. It is not enabled for `person-name` or `title`. No nomenclature or termbase rows are changed or assigned this category by the candidate. The route does not force a human, species, or manifestation classification.
2. The `title` owner mapping already permits `power-title`, and `power-title` is an existing term category. Therefore the candidate adds no category or special-case route for NOM-000929.
3. The digits-only exception succeeds only when the resolved item exists, has kind `title`, has a nonempty ASCII digit `zh_form`, and the submitted `english_form` exactly equals that form. The locked NOM-002869 row is a title with `zh_form=4876`; this is a mechanical eligibility observation only. The exception does not select `No. 4876` or any other rendering.
4. Ordinary English-script forms retain the old predicate, including `No. 4876`; CJK mixtures and digits-only strings do not pass that predicate. The new exception rejects leading/trailing spaces, zero-padding differences, punctuation, CJK/full-width numerals, and non-title or absent items.
5. The approval requirements, exact M3 reviewer receipt linkage, name-analysis/strategy checks, and downstream QA code remain in the validation path. This finding is based on the complete patch diff and focused source inspection; no full-project nomenclature validation was run.

## Limits and open technical boundary

This review did not decide the actual owner category for any nickname, classify an entity's nature, adopt any existing English payload, choose a rendering for 4876, or authorize the patch for formal integration. No full validator, assembly, or project-wide QA was run. The task identity remains host-owned and must come from its `thread.started` record; this report does not invent or copy an ID.
