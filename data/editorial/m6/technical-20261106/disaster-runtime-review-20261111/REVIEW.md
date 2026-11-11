# Independent recovery runtime review

Reviewer: /root/continue_m6_correction/review_restored_runtime_assets
Reviewed checkout HEAD: 2e0224a1669463cc569e62a559620132805a0d7b.

## Verdict

PASS for exact recovery identity of all three assets (independently read and hashed only the three selected files; exact sizes and SHA256 in IDENTITY.json). PASS, conditional on actual deployment, for the proposed unchanged-code layout. No code correction is indicated by the inspected static path/import requirements. This is not a successful execution, new-scope QA, or literary acceptance. H/latest-main did not yet exist during review.

Reviewed rolling recovery REPORT.md, chain.json and IDENTITY.json, volume-helper-restoration.json, and SOURCE_INDEX_RESTORED.json. The latter records one expressly authorized build reading 82,206,594 source bytes in 2.504524365 seconds, not a new authorization for repeated scans. This review did not repeat that scan, reconstruct patches, run recovery scripts, import project code, or rerun safety suites. Whole-file equality establishes equality to the supplied verified disaster-preceding identities; it does not independently reenact their historical tests.

Static AST inspection confirms 95 rolling scopes, OUTLET /root/continue_m6_correction, v09-1419-1442 including SU-001428 /chapter_title_en, and v10-1556-1579, v11-1700-1723, v12-1929-1952. No new scope was registered.

## Required physical layout

Let H be the recovery root's H directory. Physically move the checkout to H/latest-main after all readers/writers stop. Put unchanged rolling bytes at H/advance-v07-820-reception-20261110/receive_rolling_slices.py and unchanged index bytes at H/pinned-source-index-v2.json. Keep the volume helper at H/volume-scope-candidate-20261110/receive_volume.py. Do not introduce aliases/symlinks or modify frozen code to accommodate the old checkout address.

Rolling lines 18–20 derive HOME from the helper's parent directory and then HOME/latest-main; its Snapshot and rebind use HOME/pinned-source-index-v2.json. The volume helper explicitly accepts --repo and uses repo.parent/pinned-source-index-v2.json in whole-volume and narrow routes. Hence the same H index serves both. Canonical entry explicitly takes --repository and --source-index: both must point to the new physical layout. The archived candidate.py within the technical domain is not the executable deployment location.

Inspected direct project import chain: mainline_bridge, combined_adjudication, scoped_source, entry, git_install, v04_presentation and scripts.translation_presentation, plus scripts.novel_pipeline and scripts.pipeline_governance. These files exist as regular non-symlink files; inspected top-level dependencies are standard library or those local modules. v04_presentation adds the checkout root before scripts.translation_presentation import; pipeline/governance derive ROOT from their own location. No missing imported file or stale absolute checkout dependency was found in this inspected bootstrap chain. This is static inspection, not an exhaustive execution-path or source-code identity audit. The actual launch uses the unchanged pipeline identity guards. Python here is 3.12.14; scripts contain no legacy non-__pycache__ *.pyc at review time.

## Launch and caller constraints

Use a fresh Python process with -B and -X pycache_prefix=ABSOLUTE_FRESH_EXTERNAL_PREFIX before project imports. The prefix must be normalized, outside the new checkout, absent (do not mkdir it), and without symlink ancestors; it must remain absent throughout receiver execution. -B alone does not suppress reading old caches. Do not reuse an interpreter containing project modules. Reconfirm deployment copies' small-file identities and physical paths after relocation; this does not require another source scan.

Only the actual /root/continue_m6_correction parent is the formal writer. Rolling requires --formal-outlet with that ID, exact current --expected-head, clean tracked/index prestate, fresh external --output, external --prepared, exact prepared/QA/plan/scope/totals pins and an actual selected --final-a-lock. Existing installed addresses cannot be replayed as a new scope. A caller's literal ID does not confer the actual role.

Whole-volume uses explicit new --repo, fresh external --out, external exact --contract plus --contract-sha256, and --script-sha256 equal to the recovered volume digest. Its contract must bind current HEAD and pipeline identity. Apply requires the true parent ID through --formal-writer-task-id and the exact prepared manifest; narrow prepare also explicitly checks that caller. Use current contracts, not stale path/base assumptions. Canonical preparation must select the actual final A and run the one required scoped QA; a historical native projection is not current authority. This review does not supply those still-required scope inputs or authorize install.

## Limits

No receiver, prepare, QA, source build, source fulltext read, literary review, move, commit, upload, or other worker-file edit occurred. Only this review directory was written. Preserved bytes and relocated code paths do not confer acceptance for pending literary work. New actual scope P/C/A and required scoped QA remain separate.
