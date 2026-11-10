# Complete existing-note reception candidate

Technical candidate only, for independent review. Nothing was installed, prepared, adjudicated, committed or uploaded. Real C/A and a fresh authenticated prepare remain mandatory. The producer's proposed 36 English changes are not accepted by this work.

## Narrow change

Based on the externally selected 39,449-byte receiver, SHA256 `0da548c900240a6e22683ff4e26bb1bc7cb3fd9ff2c6566eece7f31a051a1ff1`. `SCOPE.patch` is a zero-context 7,090-byte patch; its dry-run against that exact baseline passed. Only one final candidate source is retained here.

Adds `v06-586-601`, previous boundary 585. Its scope contract adds strict `note_replacements: 1` and `accepted_note_replacements: [{"path":"translation/en/units/SU-000589.json","pointer":"/segments/42/notes"}]`. `notes_additions` stays zero. The actual accepted English count must come from the later independent A/plan and exact payload census, not this producer count.

Only a complete, nonempty string-to-string `replace`, with both presence flags exactly true and exact whole before/after UTF-8 hashes, is permitted there. Reversing every accepted operation must recover the complete original unit. Missing, null, empty/whitespace, incorrect address/hash, no-op, duplicate, omitted or extra changes fail. Existing scopes retain their contracts.

For the supplied 979-paragraph/4-existing-note basis, the census separates 975 retained missing keys, 3 retained existing notes and 1 replacement; it also reports 4 originally present notes. QA's paragraph-operation count includes the replacement. The primary cumulative summary keeps its existing seven note additions; replacement counts and the exact address are separate installation-record fields/text. Native projection is not current.

## Actual checks and limits

- 14 focused synthetic tests passed, plus the existing 13 note and 23 title/English protocol tests: 50 total. The new fixture's 16 units/979 paragraphs are invented and exist only in memory, 104,320 serialized bytes; no literary tree was copied.
- Final focused run explicitly read 82,999 bytes of candidate/baseline Python for AST checks. Its mechanical checks were run with filesystem/process access denied by mocks: zero data reads/writes, real prepare, real QA, install or Git calls. Existing regression fixtures are also synthetic; they do not grant real literary approval.
- A separate, bounded structural inspection pins the actual producer lock/delta and SU589 baseline, 109,934 bytes per named inspection pass. Only operation metadata, presence and hashes are retained, not novel text. The other three old notes and 975 missing keys are the parent's supplied census, reproduced synthetically here rather than re-reading 16 real units.
- AST comparison proves all functions except `check_scope_input`, `census`, `validate_qa` and installation-record formatting are unchanged. All previous scope mappings and other module-level definitions are unchanged. The full install writer/verification tail is byte-for-byte equivalent as AST: exact final A/roles, latest HEAD, protected originals, zero added QA and ordinary-Exception rollback boundaries remain intact. This is not a crash/power-loss atomicity claim.
- No combined reader, source reader, pipeline, formal repository, frozen original, Git state or native store was modified. Validation did not invoke the real receiver preflight/install or manufacture a C/A.

## Reproduce

Use Python `-B -X pycache_prefix=[historical staging path omitted]` for every invocation. The tests take explicit paths and do not require their temporary proposal address after relocation:

1. Run `test_note_replacement.py --repository REPO --receiver CANDIDATE --baseline EXACT_BASELINE`.
2. Run `REPO/scripts/optimized_translation/test_note_reception.py --repository REPO --receiver CANDIDATE`.
3. Run `REPO/scripts/optimized_translation/test_title_reception.py --receiver CANDIDATE`.

Keep this candidate uninstalled until the parent has the real independent C/A chain and independent technical review. The parent alone performs a fresh latest-HEAD prepare/one scoped QA and formal reception if subsequently justified.
