# V06 role-group compatibility r2: two redundant Git pin repairs

Status: exact successor candidate for the same independent reviewer; not independently approved, not installed, committed or uploaded. R1 originals and its independent review failure records remain unchanged.

## Scope and source pins

- Checkout observed at start: `547226bdcc55e6d7a8bf4f040d1f28e5e427518a`. Other parent work is outside this repair scope; no global clean-worktree claim is made.
- Original title-compatible module base remains 38169 bytes / SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`.
- R1 input: `../combined_adjudication.py`, 47533 bytes / SHA256 `7c92cb3bc9ef072da339c5042b2644bcc6be68895c8a16bbe6e3dc99d9ccd8c7`.
- R2 complete source: `combined_adjudication.py`, 47989 bytes / SHA256 `aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7`.
- `MINIMAL_VS_R1.patch` contains the complete two-hunk delta: six added lines and one replaced line. `SOURCE_DIFF_AUDIT.json` confirms `_role_group_edges` is the only changed function. The prepare entry, every other function, both title patch-ID functions and function set are exact source-equal to r1.

The review's two findings are valid. They were redundant declared pins omitted by r1, not a need to alter the frozen A selection or literary judgment.

## Exact repairs

1. `same_manifest` keeps an absent optional `git_blob` valid. When it is present, it must be a string, a valid full OID and equal `Snapshot.ref` for the already bound current P input manifest. This shared check protects both A dependency and authenticated-range manifest references.
2. After the existing historical descriptor/view/pointer checks, each already selected historical descriptor performs exactly `Snapshot.git('ls-tree', '-z', commit, '--', path)`. Its entire response must equal exactly one `100644 blob <declared git_blob>\t<exact selected path>\0` record. Wrong or missing blob, path, mode, type, terminator or extra record rejects. A missing historical Git object propagates the explicit Git-read rejection, with no payload or alternate-reader fallback.

No old-tree enumeration, historical payload read, new current-plan dependency, new alias or acceptance mechanism was added. The unchanged r1 59-current-dependency and four-reading-view selector checks remain intact.

## Only affected new synthetic boundaries

`test_redundant_git_pins.py` has six passing test methods, using direct `_role_group_edges` calls and the retained in-memory fixture construction. It does not run the old 17 tests, the independent 11 passing tests or any prepare function.

Affected cases:

- Exact historical blob accepts with one exact metadata-path call and no historical payload/direct-input promotion.
- Another valid 40hex historical blob rejects.
- Incorrect executable/symlink mode, tree type, different path, missing NUL, multiple records, absent record or conflicting blob all reject.
- Missing synthetic historical commit stops explicitly without fallback.
- Both locked-manifest references accept absent or exact optional blob pins.
- Both references reject valid-but-conflicting, malformed, uppercase-noncanonical or non-string optional blob pins, before historical metadata access.

The fixture forbids prepare, source read and QA. `TEST_OUTPUT.txt` records all six passing tests. `R1_NEGATIVE_CONTROL_OUTPUT.txt` runs only the two newly affected rejection cases against unchanged r1 and reproduces its missing-rejection failures. It does not rerun old test suites or overwrite their outputs.

## Actual four historical metadata records only

`check_actual_historical_metadata.py` reads only the exact unchanged A and P input manifests and issues exactly four selected historical `ls-tree -z <commit> -- <path>` calls through the existing safe Git wrapper. It does not construct an actual A candidate or read the 59 current payloads, historical payloads, source, full tree or corpus.

All four records at fixed commit `340d9c4e502b9ae3a60f0f9593f50b4d82941674` exist and match their frozen pins, each as one exact `100644 blob` record:

- 0079 producer: `42f25b0c0ed8ce151d131b5692436e1e6d2bf255`.
- TITLES producer: `4b6798bacc05527b0d6631a4d075ef7508221e52`.
- SPECIES producer: `b9a18120f22e9803de1eaec603a63bba87073c83`.
- CULTURE producer: `d428da788c60fa671b7e4996c7734510b4bdfe4f`.

`ACTUAL_HISTORICAL_METADATA.json` retains the full exact paths, arguments and observed pins. The two actual locked-manifest references omit optional `git_blob`, so their existing spelling remains supported. This demonstrates the actual input passes the new pin requirements; it is not a new full actual-A construction or formal prepare result.

## Preservation and limits

`ORIGINALS_BEFORE.sha256` and `ORIGINALS_UNCHANGED_OUTPUT.txt` confirm unchanged r1 source/test/report/PINS, independent review report/tests/failure output, all 12 V06 P/C/A files, all 16 current 538–553 targets, and checkout bridge/scoped-source/combined modules. All new output is confined to this r2 directory.

Every project Python invocation first checked a new nonexistent `[historical staging path omitted]` prefix and used `python -B -X pycache_prefix=...`; no cache was deleted.

Actual A construction calls 0, formal prepare calls 0, QA calls 0, source reads 0, historical payload reads 0, tree/install calls 0. No checkout or frozen-original writes, new helpers, peer contact, commit or upload. The r1 actual in-memory construction is retained as prior evidence, not rerun or represented as an r2 full construction. Independent approval remains outstanding.
