# V12 observed dialect: bounded inspection, implementation blocked

No production change, no wrapper candidate activated, no real prepare/QA/install. This is NOT an accepted parser implementation.

Base wrapper: H/volume-scope-candidate-20261110/receive_volume.py SHA256 35765c26bb80b5574fdb87d9f2cd95fb5cba02939654742d291b1b62e169accc.
Selected actual P root: data/editorial/m6/v12/volume-producer-final2-20261113/output-locks.json, 6968 B, SHA256 8e8c5ba7e25d8a9e3a650e98d61dd45525ab5b81763027be1930b427c5778fdb.
Selected actual A root: data/editorial/m6/v12/volume-adjudication-restart-20261113/output-locks.json, 27167 B, SHA256 ccbb2e38cb3384c3fcd8e841c0e6f03a67fd5436db047e7fe475bb5a385eb786.

## Confirmed downstream incompatibilities, before retrying real prepare

1. Wrapper producer_freeze_fields (858ff) accepts only `actual whole-volume literary producer`. Actual P61 declares `actual original whole-volume literary producer successor`.
2. scripts/pipeline_governance.py `_parse_dossier_subject_sha256` (169ff, candidate branch 317ff) also rejects this role. Merely changing the wrapper gate cannot help. The old whole dialect additionally requires old status text and `complete_own_four_files_read_back_before_first_freeze=True`. Actual P61 has its own first_frozen_at_utc, exact candidate/current subjects, and producer_confirmation containing named confirmed_by, statement and readback_method. It explicitly inherits its own unchanged locked reading, rather than claiming a fresh read of repeated JSON bytes. Do NOT inject a fabricated old complete-read boolean or old status into original evidence. This parser is also called by genuine receipt checking around line1005; any bounded fix must work there, not only at wrapper entry.
3. scripts/optimized_translation/combined_adjudication.py lines611–620 requires A author_confirmation.actual_final_literary_adjudication and one of two complete_effective... booleans. Actual A uses its named statement plus precise numeric reading counts, without those aliases. Its explicit actual root must be interpreted, not rewritten.
4. Same file lines648–664 requires direct_P_C_inputs to be a per-component selection or two role groups. Actual A input is nine exact file references: P root+four children and C root+three children. The root and children's exact identities exist, but the legacy per-component selected producer_inputs/counter_inputs graph is not represented in that dialect.
5. Same file `_retained_scope` (334ff), invoked at line771, requires exactly target_bases and producer_retention_output. Actual single61 component has target_bases_reference and construction. This is a nonzero-delta candidate and not a zero-delta retain-all declaration. Must authenticate actual base/reference and original whole judgment, not treat construction prose as executable retention evidence.

## Bounded next implementation scope, not yet proved/implemented

A wrapper-only change is insufficient. A candidate would need exact-root-pinned reader support in governance and combined_adjudication in addition to wrapper. Admission should bind exact original raw P61/A/input bytes, fixed actual IDs, ordered V12 scope, actual candidate/current hashes, exact outputs and the truthful existing confirmations. Receipt parser raw text must check exact raw-byte pin and expected P identity; object parser calls need an independently pinned canonical-document identity plus separately verified raw root. Unknown roles/altered confirmations/aliases/unmatched hashes must fail; no broad successor-role allowance.

Direct P/C file selection needs a separately reviewed finite mapping from the nine exact selected files and their actual manifests to the old authenticated ownership/edge obligations. Neither a reconstructed PASS nor two arbitrary signed-looking files can supply this. Shared combined change application, source checks, whole selection, retention, scoped QA, final receipt gates and atomic guard/rollback must remain unchanged. No new literary judgment is authorized by representation adaptation.

This inspection has not proven that all deeper selected-edge constraints are satisfiable from the exact existing manifests. It deliberately stops before changing code or asking a real prepare to discover the next mismatch. No test is represented as implementation PASS. `probe.py` only reproduces the old parser rejection and documents observed incompatible shapes, with AST-only isolated execution (no actual pipeline import).
