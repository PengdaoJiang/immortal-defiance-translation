# Codex task receipt contract

`task-receipts.tsv` is the compact provenance registry for Codex literary work. It does not contain literary reasoning and it does not replace the reviewed artifact. UTF-8, LF or CRLF line endings, one header row, and tab-separated fields are required.

## Exact columns

```text
receipt_id\ttask_id\trole\tstage\tscope_id\tinput_sha256\toutput_path\toutput_sha256\treview_of_receipt_id\tcontext_policy\tstatus\tcreated_at\tnotes
```

| Column | Contract |
| --- | --- |
| `receipt_id` | Unique immutable ID matching `RCP-YYYYMMDD-NNNN`. It identifies a receipt, not an artifact version or a person. |
| `task_id` | Real canonical Codex task ID, such as `/root/alignment_batch_01`. Names, initials, model names, and invented identities are forbidden. |
| `role` | Exactly `producer`, `counter-reviewer`, or `adjudicator`. |
| `stage` | Canonical milestone ID `M0` through `M7`. A finer substage belongs in the dossier, not in this field. |
| `scope_id` | Stable project scope ID. Use `PROJECT` for the whole project, or an existing stable identifier such as `PT-000001`, `V01`, `SU-000001`, a nomenclature item ID, a pilot ID, or `MASTER`. Never use a mutable title as identity. |
| `input_sha256` | Uppercase 64-hex digest of the exact input artifact for this task. If production has multiple inputs, the dossier must identify a canonical input manifest and this field hashes that manifest. For a reviewer this has the chain meaning specified below. |
| `output_path` | Repository-relative POSIX-style path to one substantive, tracked, readable dossier or review artifact under `data/` or `docs/`. It must exist, must not be under `build/`, and must not be the receipt registry itself. A producer dossier must declare the canonical governed payload digest as described below. |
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
7. The counter-review artifact identifies the producer receipt and discusses the producer output. The adjudication artifact identifies both upstream receipt IDs, evaluates the original work and the counter-findings, and records reasons for its disposition.

## Governed subject binding

A receipt chain must lock both its readable reasoning and the literary payload being judged. Every producer dossier therefore declares exactly one uppercase SHA-256 named `subject_sha256`:

- Markdown: one standalone line `subject_sha256: HASH` (backticks around `HASH` are allowed).
- JSON: a root string field `subject_sha256`.

The stage validator defines the canonical subject projection and recomputes its hash while excluding receipt IDs, dossier paths and lifecycle timestamps. Examples include a complete M1 scope row, one item's M2 Chinese research projection, a translation unit's aligned literary content, or the M0 foundation-policy payload. Changing the governed wording, evidence, disposition or alignment therefore invalidates the old producer receipt even when the dossier file itself is unchanged. Governance fields are excluded to avoid a circular hash dependency.

Counter-review and adjudication outputs must identify their immediate upstream receipt ID; adjudication must also identify the producer receipt and its own disposition. The three receipt outputs are distinct. A producer or counter-review receipt may have only one downstream child: after `rework-required` or `unresolved`, a new attempt starts with a new producer, a new counter-reviewer and a new adjudicator.

An adjudicator status of `rework-required` or `unresolved` closes that review attempt without accepting the scope. Rework starts with a new producer receipt and a new chain; it does not overwrite the old artifacts. A source, instruction, or upstream artifact change that invalidates the locked input makes the dependent chain stale until a new chain is completed.

## Registry discipline

- Keep rows in creation order and never reuse a `receipt_id`.
- Never fabricate missing task IDs or backfill legacy decisions as though independent Codex review had occurred.
- The offline repository validator checks canonical task-ID syntax and chain evidence; it cannot query the Codex orchestration service retroactively. At issuance, use only the task ID actually returned by the active orchestration record. A syntactically valid invented `/root/...` value remains a governance violation even though this repository alone cannot distinguish it.
- Provenance fields are immutable. If a task produced the wrong artifact, preserve the row and supersede it through a new receipt rather than changing its identity.
- A lifecycle transition to `stale` or `superseded` may change only `status` and `notes`; Git history remains the audit trail. It can never be changed back to `completed` or `accepted`.
- Literary acceptance is the conjunction of a valid accepted three-receipt chain and the stage's deterministic QA. A count, boolean, filename, or machine-valid report alone is insufficient.
