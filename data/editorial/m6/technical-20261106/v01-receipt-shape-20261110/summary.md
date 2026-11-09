# V01 frozen producer subject-reader compatibility

Status: code frozen for independent technical review. Code/tests are unstaged. No commit or official receipt/target/control/original was written.

## Changed files and frozen SHA256

- scripts/pipeline_governance.py: 4385FCA94EBED3690EBF878A9B42466DA4664C3677C81E3941500C8C222BB5E7
- tests/test_pipeline_governance_volume_subject.py: E5C999744C5435B177B5552F8448B29D8C1255E8272688969F3CC810608E2D02

The actual read-only fixture is data/editorial/m6/v01/volume-producer-20261109/output-locks.json, still SHA256 988DAB8C2A3FE7A1F52FCF156223564CF3EE0094446CF441BB6280F8E65E0987. Tests copy those exact bytes into temporary fixtures; negative mutations never write the original.

## Tests actually run

1. python -X utf8 -B -m unittest tests.test_pipeline_governance_volume_subject tests.test_pipeline_governance tests.test_pipeline_governance_selected -v
   Final post-review result: 60 tests, 0.284 seconds, OK. Full saved log: [historical staging path omitted]. The earlier pre-review run passed 57 tests.
2. python -X utf8 -B -m unittest tests.test_codex_governance tests.test_document_receipt_scope tests.test_receipt_append_scope tests.test_install_evidence_handoff tests.test_handoff_readers tests.test_current_qa_scope -v
   Result: 83 tests, 0.948 seconds, OK. Full saved log: [historical staging path omitted].
3. git diff --check
   Result: exit 0, no whitespace errors.

The final affected group passed 60 tests. The broader 83-test group passed before the duplicate-key follow-up and was not rerun, as the parent requested; this is not a claim that the broader suite was rerun on the final revision. Existing tests include synthetic atomic verify-failure rollback and concurrent-registry preflight rejection. These are not real V01 final target QA or an installation pass.

## Behavior

The existing private subject parser now recognizes the actual whole-volume M6 first-freeze object-confirmation form. It requires schema integer 1 (not bool), exact observed role/stage/status, TR-V01..TR-V13, a valid timezone-aware freeze timestamp, canonical producer task ID, matching confirmed_by, a nonblank confirmation statement and boolean True readback flag, matching nested volume scope, and valid nonempty existing handoff output references. The same-byte receipt reader supplies that selected receipt's task_id; mismatch rejects. Standalone reads can check only internal consistency.

Canonical-only JSON and Markdown remain supported without acquiring new shape/task/time requirements. The previous M6 producer/string-confirmation/frozen=True form remains supported for TR-META and volumes. Equal canonical+candidate declarations pass for either supported alias form.

Intentional rejection changes: duplicate root canonical declarations now fail even without an alias. A candidate alias paired with an equal canonical key must still be a supported alias shape; equal keys cannot bypass shape or new task binding. Malformed/null/conflicting/duplicate subject aliases do not fall back.

Review follow-up: before selecting any JSON branch, original root pairs are examined for any role declaration equal to the observed whole-volume producer role. If present, candidate_subject_sha256 is mandatory and every root/nested object must have unique keys. This prevents both canonical-only fallback and last-wins role/confirmation downgrades into the older string-confirmation branch. The controlled form rejects duplicate identity, confirmation, scope and output-reference fields. Equal/conflicting duplicates in either order fail with and without a matching selected receipt identity. Canonical-only and older string-confirmation forms retain their existing non-subject duplicate-key behavior.

The new focused cases cover the exact P fixture, both receipt APIs, malformed fields, duplicates/conflicts, old forms, receipt-task mismatch with/without canonical equality, byte drift, same-byte reads, chain/hash/scope/role/identity/ownership/context constraints, exactly three selected output IDs, forbidden unrelated output/target reads, and structural rejection of an unselected registry row.

## Limits and risks

Independent technical review is pending. Recognition is deliberately restricted to the observed first-freeze representation; another future producer format needs explicit compatibility work, not loosened heuristics. The exact fixture hash deliberately detects replacement of the retained original. The parser neither confirms literary truth nor checks target membership/content against the novel; existing combined readers, subject recomputation, scoped final target QA and the actual P/C/A chain remain necessary parent steps. No real corpus rebuild, cold admission, source admission, all-corpus QA, unchanged P/C/A rerun, ID allocation, installation, Git write, Drive operation, M7 or literary approval occurred.
