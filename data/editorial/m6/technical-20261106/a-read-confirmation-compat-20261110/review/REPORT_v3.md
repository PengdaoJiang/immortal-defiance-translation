# Independent v3 incremental review

**PASS for the exact technical candidate below.** The parent remains the only formal installer. This supersedes the v1/v2 technical blockers only, without granting literary approval or certifying an actual v3 formal prepare/installation.

- Reviewed v3: **61,502 B**, SHA256 `90e46073f6108b5926245fe8a03cca72b81b5713c624423a260df9376c6dc157`.
- Review-time formal source remains 48,544 B, SHA256 `0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.
- Read the complete v2→v3 diff. Independent AST audit limits changes to `_counter_producer`, `_role`, `_flat_chain_edges`, and `prepare_combined_adjudication`; no added/removed functions or other AST changes.

## Closed findings and actual new tests

**36/36 independent incremental synthetic tests passed. All 14 previously reproduced unexpected accepts now reject.** Reused the prior independent transport fixture/reproducers, selecting only the affected failures and immediate positive/negative neighbors; did not execute the author's 75-case suite or rerun the prior review suites wholesale.

- Explicit range selections must exist, agree across A/P/C, and cover target units. The prior other-unit-only cases reject. Missing selectors or differing extra selections reject; exact target-only selections, selected extra provenance scope and order-independent equal sets remain valid.
- Bad P/C canonical target lists reject. Matching A/P/C canonical targets pass.
- AI canonical identity and A root participating identities now bind to the actual selected roles. Matching declarations pass; disagreements reject.
- C's explicit producer root and all three roles' explicit `input_lock` rows must agree with selected exact roots/children. The previously ignored competing SHA assertions reject.
- v2 `P_root` explicit Git blob/type/commit faults reject. An observed three-field path/bytes/SHA-only root and a valid current blob with a different well-formed historical provenance commit still pass, without an older-tree dependency.
- Direct canonical two-component synthetic preparation still passes the shared changed `_role`/upstream paths.

The two source-range failures + two canonical role-target failures + AI canonical identity + A P/C identity failures + C producer-root failure + three role input-lock failures + three P-root Git/commit failures comprise the original 14 reproduced cases.

## Scope and storage

Results: `INDEPENDENT_RESULTS_v3_flat.json` (28 cases), `INDEPENDENT_RESULTS_v3_C.json` (8 cases), their two text outputs, and `INDEPENDENT_AUDIT_v3.json`. `ARTIFACTS_v3.json` gives exact bytes/SHA of these six evidence files including this report, and their total storage. Prior v1/v2 evidence remains unchanged. No candidate source, repository or literary chain was copied into the independent evidence directory.

Temporary independent test scripts remain under `[historical staging path omitted]` and `[historical staging path omitted]`. Every project import used `python3 -B -X pycache_prefix=<fresh previously nonexistent /tmp path>` with pre-import assertions.

**Actual full-slice reader reruns 0; author-suite runs 0; whole-repository QA 0; formal QA 0; entry/install 0; native/cold 0; repository/index/ref/literary/status/ledger writes 0.** Existing real V04/V08 observations retain their recorded candidate versions and are not relabeled as v3 reruns. No full-source scan, history replay, complete repository/chain mirror or new global acceptance gate was introduced.

This is the bounded incremental closure requested by the parent. Reuse unchanged effective checks. The parent can install this exact candidate and proceed through the existing formal reception point without another technical full-scope revalidation layer.
