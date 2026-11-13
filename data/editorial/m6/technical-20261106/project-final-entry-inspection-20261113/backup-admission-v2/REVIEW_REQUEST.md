# Exact backup admission for independently accepted M6 final-entry V2

Producer `/root/resume_translation_work/review_v10_whole_scope`, 2026-11-13. **Candidate only; not activated, no backup build/upload.** V2 import-only smoke passed both temporary script and package layouts; no V3 import change is necessary. Thus this backup extension pins the reviewed V2 bytes.

Base `[historical staging path omitted]` SHA256 `b5d094eade0f6ef68b5f66746e77cea2c4e3cdb95fcd857f4a9170df10d71103`. Candidate `next.py` is14900B, SHA `0e8527b924700f3a900b3c8ae8166d669c861f4b4f480968a89dabfa3725a747`.

Only six explicit script paths are added to the existing backup admission:
- `scripts/novel_pipeline.py`: M only, exact old1386515B / `0ecf023d1d45d0dc3853f11144625fd690aef636a9de4297e573a7e94e0b7f6d` → exact reviewed V2 pipeline bytes.
- `scripts/m6_final_reuse.py`, `scripts/reuse_kernel.py`, `scripts/capture_archive.py`, `scripts/status_relations.py`, `scripts/historical_m5.py`: A only, absent predecessor, exact reviewed V2 byte length/SHA. No subsequent M is admitted for these helpers by this exception.

All six exact after identities are in `BASE_IDENTITY.json` and the literal `REVIEWED_SCRIPTS` table. Each included commit must satisfy its exact transition, and every touched reviewed script must retain its exact after identity at the checkpoint cut. Old `combined_adjudication.py` exception stays unchanged. No wildcard scripts admission. All original BASE/PREV, size/count/member/path limits, every-commit checks, only A/M rule, object/bundle/ZIP limits, private checkpoint format and PROJECT/M7 boundaries are unchanged. In particular,13/13whole and PROJECT acceptance still require their separate reviewed backup adaptation; this code does not silently enable that later boundary.

Eight pure predicate/AST tests passed. Positives use exact reviewed code bytes; negatives alter one byte/size, predecessor, status, helper replacement, final cut or script path. AST comparison confirms all existing constants unchanged and the build function differs only by the two new exact checks. One initial test failure was caused by the test itself mutating the shared AST before a later assertion; changed to deepcopy, reran all8passed. Candidate production code was unchanged by that test correction.

No builder `build()` ran, no real novel source/target was read, no Git write/commit/upload or actual builder replacement. Test Git read was only the precisely named historical pipeline code object, not source text/history scanning.

From this directory:
`python -B -X pycache_prefix=[historical staging path omitted]<fresh-id> -m unittest test_admission.py -v`

The test checks the original temporary builder identity first. If the coordinator has changed that base meanwhile, stop and compare the exact baseline rather than suppressing the check. Independent reviewer should approve the frozen candidate before the coordinator runs or installs it.
