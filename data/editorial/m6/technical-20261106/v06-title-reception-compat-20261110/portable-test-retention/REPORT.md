# Minimal portable-test retention adaptation

Completed by the same technical author `/root/continue_m6_reading/support_v06_title_reception`, following the independent review's `TEST_RETENTION.md`. This is only the requested test loader/path migration, not another runtime change, literary judgment, formal QA or independent review.

## Exact deliverable

Copy only `test_title_reception.py` from this new `portable-tests/` directory to the existing project location `scripts/optimized_translation/test_title_reception.py` when the parent applies the reviewed work. It is 22827 bytes, SHA256 `667ce3440436467da2218a38ec059cd81570d19d334af68b7972869effa44b29`.

`PATH_ONLY.patch` is 2387 bytes, SHA256 `a7bdb5df7774d21eab5ba844ca007472a21e747720955d38b3b1043763d2e647`. The original H test remains 22662 bytes, SHA256 `462e874ab54b3fc5c1b8842ca44cad2192f7f5afe01f4ea585e2f9bc77de6913`.

Only these loader changes were made:

1. Import argparse; resolve repository root as `R = D.parent.parent` when retained next to the existing tests.
2. Import actual installed runtime modules and the existing shared fixture from `D`, not an H/proposal directory.
3. Require explicit `--receiver PATH`; consume this option with `parse_known_args` and leave all remaining options for unittest. Read the caller-selected retained receiver source without executing its H-specific entry. The caller must verify that receiver's exact SHA256 before running.
4. Read the static scoped-source file through `pathlib.Path(source.__file__)`.

No legacy H path, proposal lookup, registry, mirrored runtime tree or observation-script dependency is built into the retained test. No runtime source is copied by the test. No runtime file, original test, frozen domain original, repository/index/ref/object, receipt or status was changed by this adaptation.

## Unchanged test meaning

`AST_PROOF.json` verifies all 23 case names, every Python assertion and assertion-method AST, every synthetic fixture/helper, and all case bodies except the one static source-file loader expression are identical. Normalizing that single path expression also makes all 23 complete case ASTs identical. Invented prose, data, operations, expected results and rejection assertions were not changed. `PATH_ONLY.patch` exposes the complete small change.

The three independently approved runtime proposal files remain at their exact approved hashes:

- combined: `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`.
- scoped source: `73d4ea4bd3b9663e05f66160b3dc291dba6f03c83852f4b30dd3eb6f32186da3`.
- receiver: `fe48d105fe388b3bfb3e0aa099ec507c78d565e5d7f48c08a5b86773de25fcd3`.

## One executed narrow verification

The adapted module was loaded once with explicit `--receiver` pointing to that exact approved receiver. An explicit verification-only PYTHONPATH selected the exact approved proposal modules plus the existing project's shared fixture; the loader recorded and checked both actual imported module paths and hashes before running. This does not create a permanent proposal dependency in the adapted test.

The run used `python -B -X pycache_prefix=<fresh never-existing /tmp prefix>` after the shell checked that prefix did not exist. All 23 tests passed once in 0.136 seconds; see `TEST_OUTPUT.txt` and `VALIDATION.json`. The explicit receiver option was consumed before unittest, and its exact path/hash was verified. The pycache prefix remained absent. The run used invented in-memory data only, with zero real A reads, real pipeline QA, installation, Git/index/ref/remote writes, native operations or helper delegation. The prior 100 tests, independent nine tests, real A and unchanged history were not rerun.

After retention in the repository, invoke the test normally with the same fresh-prefix requirement and an explicitly verified retained receiver path:

`python -B -X pycache_prefix=FRESH_ABSOLUTE_PREFIX R/scripts/optimized_translation/test_title_reception.py --receiver EXACT_RETAINED_RECEIVER_PATH`

At that location D is the existing project module directory, so imports select the current project runtime rather than this temporary proposal. The observation script/result remain historical read-only evidence, not a portable runtime route. Parent application and the single eventual formal QA remain outside this author's scope.
