# V04 final-status contract: technical candidate only

This is an uninstalled two-file candidate awaiting independent technical review. It makes no literary judgment or acceptance decision.

- combined_adjudication.py: adds only the exact frozen whole-volume status to existing FINAL_STATUSES. No function or control-flow change.
- check_role_draft.py: adds the identical three-value local constant and an adjudicator-only membership guard immediately after the existing nonempty string check. All P/C checks remain unchanged. No import of the combined reader or external dependency.
- Both files retain all other bytes except the stated insertions. AST assertions confirm the precise permitted delta.

Validation: 23 local synthetic cases passed: three exact A values pass structure; 12 unknown/misspelled/empty/wrong-type A values reject; unfinished P and C nonempty strings still pass and three invalid values per role reject. Every case has dependency_files_read=0, acceptance_checked=false, author_statements_verified=false. Passing A fixtures deliberately contain false author statements and unresolved requirements/holds: this precheck does not approve those statements or acceptance. One physical tiny four-file fixture is reused with in-memory variants, not copied per case.

The historical real V04 root records local_draft_structure_check.invocations=0: the optional checker was omitted, not executed and missed. It is not a canonical new-draft fixture (its legacy role and absent schema_version/task_id remain unchanged). This candidate protects only future canonical drafts and does not expand the checker to legacy whole-A packaging. Its exact original four own files were hashed before and after, with identities preserved. No real prepare, QA, installation, governance write, index rebuild, Git command, source/target read, or repository-wide scan was performed.

VALIDATION.json contains exact code/patch/original hashes, all case results, elapsed time, and bounded payload-I/O measurements. Measurement excludes earlier instruction/code inspection, interpreter/stdlib/metadata I/O, scratch-runner creation/read, and tool overhead; it is not an OS-wide I/O total. The scratch runner remains outside the repository and candidate for independent inspection. No cache was deleted or created.

Measured validation payload: 18 physical read operations across 12 unique files, 686,010 B; in-memory variants 34 logical reads, 31,059 B. Candidate code totals 85,542 B, exactly +552 B over the two baselines. The single external synthetic fixture totals 2,534 B. Validation complete in 0.249416 seconds; runner through initial reports took 0.250369 seconds (not an end-to-end task duration). Scratch runner is 17,725 B outside the candidate.

Candidate identities:
- combined_adjudication.py: 67,166 B, SHA256 ce4a0f54b5579a3e2b3a0e86f3055d4707b697ee9136719d1a57e8554707514e
- check_role_draft.py: 18,376 B, SHA256 61fe17ef00d84818449d5b8cac4dea10245f039b3024ddefd852c82be406c2f7
- status-contract.patch: 1,964 B, SHA256 c89d7d18e6afec5863ee7c24f678ddb94d08a3bbad2e4c01286a2001ecc720f0
