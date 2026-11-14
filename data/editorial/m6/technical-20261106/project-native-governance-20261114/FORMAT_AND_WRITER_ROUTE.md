# M6 PROJECT native format and bounded writer route

Read-only investigation by `/root/resume_translation_work/v09_wrapper_adapter`, 2026-11-14. This is a technical guide, NOT a literary verdict, receipt, acceptance or frozen project subject. No formal files changed; no prepare, QA or source/corpus scan executed. All symbolic values below must be replaced with independently observed genuine values before use.

## Native precedent and format

The valid M5 precedent is `data/editorial/m5/project-20261104/`: producer-dossier.md, counter-review.md, adjudication.md plus three role-specific input manifests. Its registry chain is RCP-20261104-4203 → 4204 → 4205. It does NOT require output-locks.json. Prefer this existing Markdown dossier path, not a volume-special JSON dialect. Do not reuse its identities, context policy, hashes, verdicts or timestamps.

Use a new project-specific directory under data/editorial/m6/ (e.g. project-20261114) and separate paths for each role. Each real author writes and freezes their own actual dossier. The coordinator registers genuine outputs, not edits or impersonates them. Record actual canonical task ID and actual context: full-context / isolated-context; do not manufacture isolation. Three tasks must be distinct. Stage is M6, scope_id is PROJECT (not MASTER; no M7).

Each readable UTF-8 Markdown dossier should identify:
- actual role-specific task ID; role; stage: M6; scope_id: PROJECT; actual context_policy;
- formal_target: its real repo-relative dossier path;
- input_manifest: its actual auxiliary manifest path;
- input_sha256: receipt chain input described below;
- exactly one independent `subject_sha256: <REAL_UPPERCASE_SHA256>` line;
- C/A: actual review_of_receipt_id of immediate predecessor;
- substantive own review, actual reading/inheritance/limits, and own disposition.

The subject parser accepts one optional bullet and balanced backticks, but duplicates (even malformed ones) fail. Use plain unique scalar lines. Do not copy a second `subject_sha256:` line into an example or quotation in the final dossier.

No universal mandatory input-manifest JSON key schema is enforced by PROJECT. Preserve the real M5-style provenance: schema_version, role/task identity/stage/scope/context, formal_target, governed project subject, source critical hash, frozen target-tree digest, snapshot and archive path/bytes/raw SHA, actual upstream and approved 13-volume selection pins, own direct input file refs, exact immediate predecessor, actual reading/inheritance and limitations. Producer input manifest raw byte hash is P receipt input. C/A auxiliary manifests document their broader inputs but their hashes MUST NOT replace the chain edges below.

Optional output-locks.json can use the native handoff structure:
`{"files":[{"path":"<real relative path>","bytes":<actual integer>,"sha256":"<actual hash>"}]}`.
Lock own dossier/manifest/actual supporting outputs, never the lock file itself. No duplicate or escaping paths. This is a recovery lock, NOT the receipt dossier or a literary verdict. Existing `handoff_file_refs`/`verify_handoff_files` can read this shape. No new dialect or adapter is necessary.

## Exact receipt chain

Header from pipeline_governance.TASK_RECEIPT_HEADER:
receipt_id, task_id, role, stage, scope_id, input_sha256, output_path, output_sha256, review_of_receipt_id, context_policy, status, created_at, notes (TSV, not comma-separated).

- P: role producer, M6/PROJECT, input_sha256 = own frozen input-manifest RAW bytes SHA; output = own producer-dossier.md RAW bytes SHA; review_of empty; completed.
- C: role counter-reviewer, M6/PROJECT, input_sha256 = P dossier RAW bytes SHA; output = own counter-review.md RAW bytes SHA; review_of = actual P receipt; completed.
- A: role adjudicator, M6/PROJECT, input_sha256 = C dossier RAW bytes SHA; output = own adjudication.md RAW bytes SHA; review_of = actual C receipt; accepted only if its real adjudication accepted.

Use genuine unused receipt IDs, distinct canonical tasks and output paths, uppercase 64-hex hashes, actual UTC YYYY-MM-DDTHH:MM:SSZ times in nondecreasing chain order, actual context. Do not register anticipated work as completed. Dossier bytes must not change after freezing. Receipt output must be readable under data/ or docs/. PROJECT approval dossier_path is exactly P output_path.

## Approval and subject

`data/editorial/bilingual-edit-approval.json` has EXACT keys:
schema_version, status, source_critical_sha256, translation_snapshot_sha256, producer_receipt_id, review_receipt_id, adjudication_receipt_id, dossier_path, updated_at, notes.

schema_version=1. Final status=approved only with real accepted chain, accepted M5 upstream and complete genuine current machine/snapshot evidence. `updated_at` timezone-aware. No extra convenience fields.

Governed subject is `governed_subject_sha256(approval)` computed by the existing function. Its substantive projection here is schema_version/source_critical_sha256/translation_snapshot_sha256/notes. Finalize all substantive notes BEFORE P freeze; later changes require a new real chain. Status, receipt IDs, dossier_path, updated_at are excluded. `translation_snapshot_sha256` means frozen TARGET TREE digest, not snapshot JSON raw SHA or archive raw SHA. These and governed subject are four distinct identities. No actual final SHA is supplied by this guide because final freeze was still pending during this investigation.

## Bounded write and verification route

1. Use installed M6-reuse freeze with the actual 13 explicit selections/current HEAD/actual selected-input pin. Obtain real snapshot/archive/current target digest and genuine machine facts; this freeze does NOT accept PROJECT. Preserve the chosen approval substantive projection unchanged across all three authors.
2. Collect frozen real P/C/A outputs, actual self-identities and contexts; validate selected dossier bytes and immediate chain. Assemble candidate TSV from the exact native header. `_prepare_task_receipt_merge(candidate_path, registry_path=...)` rejects duplicate/overwrite IDs, validates registry structure and retains before-SHA. Validate merged temporary registry with `_validate_document_receipts(candidate_rows, temporary_path)`; only selected outputs and real ancestors are read. `validate_codex_artifact_receipts` with M6/PROJECT and governed subject checks the selected chain.
3. Either use existing `assemble_task_receipts` to append genuine receipts, then guarded approval/gate writing, or use its same preflight/unchanged-registry guard with the existing multi-payload writer for registry + approval + gate together. Do not assume `assemble_task_receipts` also approves PROJECT: it writes only registry. For the latter route: preserve exact existing rows, all unrelated approval/gate content and actual before guards; build final payload bytes; call `_prepare_install_evidence_handoff(payloads, None)` then `_install_with_evidence_handoff(payloads, verify=..., handoff=None)`. It delegates to `_atomic_replace_file_set`, which rolls back ordinary in-process Exceptions. It is NOT a crash/power-loss atomic multi-file transaction. Check partial outcome after interruption, never blindly replay.
4. Verification callback must check exact installed bytes and real native `validate_delivery_approval` (its filename determines M6/PROJECT), supplying actual upstream/machine/snapshot facts from bounded evidence, not unconditional True. This native validator itself selects only referenced receipt outputs. Native receipt validator can preflight proposed document with temporary merged report; do not invoke heavyweight generic preparation merely to obtain a report. Where a validator reads official paths, verify inside rollback-protected installation or supply supported explicit registry path; do not silently validate against stale official receipts.
5. Gate: change only editorial_decisions.bilingual_edit_approved to true after real chain complete. Set its artifact_locks group to exact raw hashes of (a) data/editorial/bilingual-edit-approval.json, (b) data/editorial/m6-bilingual-approved-snapshot.json, (c) data/editorial/history/M6-bilingual-approved.zip. Compute approval RAW hash after final receipt/time/status serialization. Preserve M5 decision and all three prior M5 locks; leave M7/local_master_accepted false and unchanged. The three locks are not three extra output-lock dossiers.
6. Run installed bounded M6-reuse status with actual explicit 13 selections and current identity pin once for genuine resulting accepted milestone, not generic global milestone/QA entry. Its capture reads current 2079 target JSONs plus four controls for identity reuse, not new whole-corpus structural QA; avoid redundant polling. An approved JSON flag alone is not completion. Back up verified final state by existing authorized procedure.

## Boundaries / gaps

No PROJECT format adapter is required. The existing native validators and writer primitives are enough; orchestration must still supply actual immutable evidence and before/after guards. There is no single existing `assemble_task_receipts` call that atomically also writes approval/gate and certifies final acceptance. Multi-payload orchestration must retain the validation above; alternatively acknowledge recoverable staged state. Freeze/status are existing bounded interfaces, not permission to bypass literary approval. `validate_task_receipts` without a selection, generic delivery preparation and global final QA are not part of this route. No fabricated values or placeholder documents may be admitted as real evidence.

## Inspected implementation anchors

scripts/pipeline_governance.py: TASK_RECEIPT_HEADER; _parse_dossier_scalar_field/_parse_dossier_subject_sha256; handoff_file_refs; validate_selected_task_receipts; validate_receipt_chain; validate_codex_artifact_receipts.
scripts/novel_pipeline.py: _validate_document_receipts; governed_subject_payload/governed_subject_sha256; validate_delivery_approval; DELIVERY_REQUIRED_LOCK_PATHS; _prepare_task_receipt_merge/assemble_task_receipts; _prepare_install_evidence_handoff/_install_with_evidence_handoff/_atomic_replace_file_set.
scripts/m6_final_reuse.py: command_freeze/command_status. scripts/m5_bounded_freeze.py: output_transaction.
