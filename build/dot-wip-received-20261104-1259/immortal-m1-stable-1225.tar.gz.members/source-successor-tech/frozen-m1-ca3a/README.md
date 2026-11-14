# Stable M1-only CA3A / A935 bundle

This directory freezes the exact stable M1 code and four new tests. It contains
no Terra M2 transaction adapter, no finite-M5 comparison prototype, no source or
literary changes, and no real receipt/ledger installation.

`m1-preserved-ca3a-complete.patch` is a complete patch against the unchanged
formal `novel_pipeline.py` 67DC5192…, rather than two stacked M1 patches. Its SHA
is 916262284C9FB07762C85D9F7AFA497C4132FF7E4853F0A4B236EDFE746AFFE0.

Mechanical patch verification:

- `git apply --check` succeeds against the formal tree without modifying it.
- Applying in `[historical staging path omitted]` reconstructs exact CA3A0EE2… and
  A935650C… bytes. Git reports one existing added blank line with whitespace;
  it has not been silently normalized because this is the reviewed byte freeze.
- Four new test modules plus the three existing governance/path modules give
  92 tests, previously independently verified; independent C also ran 14
  read-scope/ownership/publish-order counterexamples.

Real read-only verification completed 2026-11-04:

- The standard `validate_chinese_alignment` entry was run from the actual stable
  candidate against independently copied, already assembled real new-chain
  data in `source-successor-tech/integration-new`.
- Actual registry DF375C10… and alignment CF038D00…, actual P/C/A 4101/4102/4103.
- Result: valid=true, complete=true, 2,093 scopes, 182 batches, no errors.
- Elapsed: 243.743968 seconds. Exact two source hashes and six current ledger /
  registry hashes were checked before and after and remained equal.
- This is a validator run, NOT an assembler run or a M2 acceptance result.
- Exact command from the workspace root:

    PYTHONDONTWRITEBYTECODE=1 python -u source-successor-tech/verify_stable_readonly_m1.py

The runner copied here is the verbatim executed source for audit. Its relative
paths intentionally refer to its original parent directory; use the command
above, not this copied location. `stable-readonly-m1.log` contains the observed
locks and result. `hashes.json` records every included source, patch, and log.

Earlier actual standard assembler success belongs to frozen-v2-core
4E0F5F97… / 2E3C967D…, not this CA3A snapshot. Final combined M1/M2 installation
still needs the final exact reviewed M2 code and standard isolated installation
verification. No result here authorizes M6 or M7.
