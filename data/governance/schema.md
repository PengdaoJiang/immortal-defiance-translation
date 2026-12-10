# Codex task receipt contract

`task-receipts.tsv` describes the original Codex production workflow. Its exact-byte contract applies when replaying that workflow with the archived originals. A redacted reading copy can preserve the decision without matching the original bytes. Edition recovery and ordinary PR review do not use this registry as an admission check.

The registry does not contain literary reasoning or replace the reviewed artifact. UTF-8, LF or CRLF line endings, one header row, and tab-separated fields are required.

## Exact columns

```text
receipt_id\ttask_id\trole\tstage\tscope_id\tinput_sha256\toutput_path\toutput_sha256\treview_of_receipt_id\tcontext_policy\tstatus\tcreated_at\tnotes
```

| Column | Contract |
| --- | --- |
| `receipt_id` | Unique immutable ID matching `RCP-YYYYMMDD-NNNN`. It identifies a receipt, not an artifact version or a person. |
| `task_id` | Real canonical Codex task ID: an existing `/root` task path such as `/root/alignment_batch_01`, or the exact lowercase, hyphenated UUID returned by the executing task's public runtime record. No whitespace or case normalization is performed. Names, initials, model names, and invented identities are forbidden. |
| `role` | Exactly `producer`, `counter-reviewer`, or `adjudicator`. |
| `stage` | Canonical milestone ID `M0` through `M7`. A finer substage belongs in the dossier, not in this field. |
| `scope_id` | Stable project scope ID. Use `PROJECT` for the whole project, or an existing stable identifier such as `PT-000001`, `V01`, `SU-000001`, a nomenclature item ID, a pilot ID, or `MASTER`. Never use a mutable title as identity. |
| `input_sha256` | Uppercase 64-hex digest of the exact input artifact for this task. If production has multiple inputs, the dossier must identify a canonical input manifest and this field hashes that manifest. For a reviewer this has the chain meaning specified below. |
| `output_path` | Repository-relative POSIX-style path to one non-empty, tracked, readable dossier or review artifact under `data/` or `docs/`. It must exist, must not be under `build/`, and must not be the receipt registry itself. A producer dossier must declare the canonical governed payload digest as described below. Whether its reasoning is substantive is decided by the literary review chain, not by character count. |
| `output_sha256` | Uppercase SHA-256 of the exact bytes at `output_path` when the receipt is created. |
| `review_of_receipt_id` | Empty only for a producer. A counter-reviewer points to its producer receipt; an adjudicator points to its counter-reviewer receipt. |
| `context_policy` | Exactly `full-context`, `isolated-context`, or `blind-review`, with the meanings in `docs/editorial/codex-governance.md`. |
| `status` | Exactly one value from the role/status matrix below. |
| `created_at` | UTC RFC 3339 timestamp with seconds, e.g. `2026-08-09T03:04:05Z`. It records evidence creation, not an ETA. |
| `notes` | Optional concise note. No tabs or newlines. Reasoning must remain in `output_path`; this field cannot make an otherwise invalid receipt valid. |

## Role and status matrix

| Role | Initial terminal statuses | Historical lifecycle statuses |
| --- | --- | --- |
| `producer` | `completed` | `superseded`, `stale` |
| `counter-reviewer` | `completed` | `superseded`, `stale` |
| `adjudicator` | `accepted`, `rework-required`, `unresolved` | `superseded`, `stale` |

There are no `pending`, `not-started`, or `in-progress` receipts. Those are workflow states, not evidence. A registry row is written only after its output exists. `accepted` is valid only for an adjudicator; neither a producer nor a counter-reviewer can accept its own scope.

## Valid chain

For a single accepted literary scope, exactly this topology is required:

1. Producer `P`: `review_of_receipt_id` is empty and status is `completed`.
2. Counter-reviewer `C`: `review_of_receipt_id = P.receipt_id`, `input_sha256 = P.output_sha256`, and status is `completed`.
3. Adjudicator `A`: `review_of_receipt_id = C.receipt_id`, `input_sha256 = C.output_sha256`, and status is `accepted`.
4. `P`, `C`, and `A` have the same `stage` and `scope_id`.
5. Their three `task_id` values are pairwise distinct.
6. Every `output_path` exists and its current byte hash equals the recorded `output_sha256`.
7. The registry edge and `input_sha256` identify the exact upstream receipt and bytes. Counter-review and adjudication artifacts evaluate the original work and counter-findings in readable prose; they may repeat receipt IDs for readers, but free prose is not parsed as protocol metadata.

## Governed subject binding

A receipt chain must lock both its readable reasoning and the literary payload being judged. New P/C/A work may be drafted under `build/`, but its selected originals and necessary input/attachment references must use the existing subject areas before the first freeze and handoff. Reuse an exact retained original rather than copy a whole job tree. Existing frozen or paused cycles retain their exact bytes and provenance; they are not rewritten or re-signed to remove old paths. At the existing formal reception/installation point, verify the formal result and necessary evidence, including conditions, scope, voice/disclosure limits, source anchors, real P/C/A responsibility and readable disposition. Release temporary dependencies only after the retained originals can be read through their explicit current readers. This is part of the existing reception, not a new receipt status or gate.

Retained historical locked records preserve their exact bytes and provenance. Legacy reads do not revoke acceptance, and relocation does not require a new literary adjudication. New unlocked references use the properly placed originals; a transitional archive pointer is not proof of subject-based placement. Downstream consumption must not require every temporary snapshot, expanded map or duplicate workspace from a closed cycle. Retire those copies after their necessary evidence has been preserved; do not discard unique judgment grounds or unresolved qualifications just to shrink the archive. Reproducible caches remain runtime views, not permanent acceptance dependencies.

A downstream author consumes the accepted conclusions and complete relevant usage conditions, not a fresh adjudication of the upstream chain. Reception checks exact versions and responsibility links; counter-review and adjudication examine their assigned effective locked work and actual changes. ID allocation, formatting and inheritance preparation belong to mechanical support using existing tools, not to each literary role rebuilding that machinery. Literary authors still confirm their exact outputs.

Keep each exact original once and record each role's own scope, complete dispositions, new reasoning and unresolved qualifications. An exact reference to an existing original (including its immutable Git version when historical) carries unchanged text and previous judgments; a new output need not embed a whole upstream P/C/A, table or expanded chain again. Existing locked originals are not compacted in place. A selected line or JSON value is a reading view of that original, not a new literary artifact or evidence that the reader completed the whole assigned scope. This changes storage and delivery, not independent editorial responsibility.

Every producer dossier declares exactly one uppercase SHA-256 named `subject_sha256`:

- Markdown: one standalone line `subject_sha256: HASH` (backticks around `HASH` are allowed).
- JSON: a root string field `subject_sha256`.

The existing subject reader also accepts the observed root `candidate_subject_sha256` spelling in an explicitly frozen M6 producer output-lock JSON: `scope_id` is `TR-META` or `TR-V01`–`TR-V13`, `frozen` is true, `producer_confirmation` is non-empty, and `outputs` is a non-empty valid locked-reference collection. This is representation compatibility, not a new literary gate or acceptance. A canonical `subject_sha256`, when present, must agree with the alias; malformed, conflicting or duplicate subject declarations do not fall back. Original bytes and responsibility stay unchanged, and the existing stage-subject recomputation, receipt identities, hashes and necessary-edge checks still apply.

The stage validator defines the canonical subject projection and recomputes its hash while excluding receipt IDs, dossier paths and lifecycle timestamps. Examples include a complete M1 alignment scope, one declared M2/M3 literary research package, a declared bilingual volume or metadata package, or the M0 foundation-policy payload. Changing the governed wording, evidence, disposition or alignment therefore invalidates the old producer receipt even when the dossier file itself is unchanged. Governance fields are excluded to avoid a circular hash dependency.

The registry, rather than dossier wording, identifies each immediate upstream receipt and disposition. The three receipt outputs are distinct. A producer or counter-review receipt may have only one downstream child: after `rework-required` or `unresolved`, changed work starts a new version and producer/counter-reviewer/adjudicator receipt chain. This does not require replacing all three executing tasks; an existing executor may continue in its role while the three identities within the chain remain genuinely distinct and the declared context policy remains true.

An adjudicator status of `rework-required` or `unresolved` closes that review attempt without accepting the scope. Rework starts with a new producer receipt and a new chain; it does not overwrite the old artifacts. Unchanged valid judgments retain their original responsibility rather than being claimed as newly read. A source, instruction, or upstream artifact change that actually invalidates the locked input makes the affected dependent chain stale until its required review is completed; a new version does not itself require reopening unrelated accepted work.

## Registry discipline

- Keep rows in creation order and never reuse a `receipt_id`.
- Never fabricate missing task IDs or backfill legacy decisions as though independent Codex review had occurred.
- The offline repository validator checks canonical task-ID syntax and chain evidence; it cannot query the Codex orchestration service retroactively or prove that a syntactically valid identity is real. At issuance, use only the task ID actually returned by the executing task's public runtime record. For a CLI execution, the identity source is its own `thread.started.thread_id`; the dispatcher, inherited owner, environment variable, or invented `/root/...` mapping cannot sign for that execution. A fabricated path or UUID remains a governance violation even if its syntax passes.
- Preserve the exact identity and source of existing receipts and locked artifacts; adding UUID syntax support does not rename historical tasks, rewrite their receipts, or establish equivalence between a path and a UUID. The three roles for one accepted scope still require three genuinely distinct tasks, with the same input, subject, output, and lifecycle constraints. A completed CLI request alone is not literary acceptance.
- Provenance fields are immutable. If a task produced the wrong artifact, preserve the row and supersede it through a new receipt rather than changing its identity.
- A lifecycle transition to `stale` or `superseded` may change only `status` and `notes`; Git history remains the audit trail. It can never be changed back to `completed` or `accepted`.
- Literary acceptance is the conjunction of a valid accepted three-receipt chain and the stage's deterministic QA. A count, boolean, filename, or machine-valid report alone is insufficient.
