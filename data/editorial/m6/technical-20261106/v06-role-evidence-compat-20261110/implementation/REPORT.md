# V06 actual-role direct-input compatibility candidate

Status: implementation and bounded verification complete; not independently reviewed, not installed, not committed or uploaded. All deliverables are outside the checkout.

## Actual frozen evidence and minimum meaning

- Actual V06 A root: `data/editorial/m6/v06/adjudication-538-553-continuation-20261110/output-locks.json`, 10296 bytes, SHA256 `67ab010d3bfe652e8dcf0109b16491f3b3a6875a2eaa7d72b7c058d5e2db4b9b`.
- It selects one actual component, `v06-538-553-original-10`, with exact P/C roots and original P `/changes/0` through `/changes/9`.
- Its input manifest's `direct_P_C_inputs` contains two actual role groups: producer and counter-reviewer, each naming its real task ID, exact root and all three complete children. This is not the existing per-component `producer_inputs`/`counter_inputs` spelling.
- The A already explicitly selects its exact locked P manifest, `/current_direct_inputs` indices 0–58 and `/historical_selected_originals` indices 0–3. The C already explicitly selects the same P manifest and those complete selectors, target bases 0–15, both interfaces, sources, source guards and authenticated ranges. Therefore no new selection or literary supplement is needed.
- The P manifest already contains the A-selected current source/target/interface rows. The current four `.reading.json` originals explicitly retain the matching historical original path, bytes/hash and fixed Git commit. Historical selections remain original provenance; their payloads and inherited chains are not reopened.

## Candidate and complete minimal diff

Base: `../title-patch-metadata-compat-20261110/combined_adjudication.py`, 38169 bytes, SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`.

Candidate: `combined_adjudication.py`, 47533 bytes, SHA256 `7c92cb3bc9ef072da339c5042b2644bcc6be68895c8a16bbe6e3dc99d9ccd8c7`.

`MINIMAL.patch` contains the complete 124-line diff against that exact base. The only added function is `_role_group_edges`; the only changed existing function is `prepare_combined_adjudication`. `MINIMAL_CHANGE_AUDIT.json` confirms every other existing function is exact source-equal, including `_title_delta` and `_title_operation` and both existing title patch-ID changes.

The new branch is confined to exactly one component and exactly two actual role groups. It rejects missing/duplicate roles, mixed group formats, additional components, conflicting identity/root/children, missing or additional children and unstated selection fields. It requires explicit complete ordered integer selectors, rejecting booleans, duplicates, subsets and out-of-range indices. A's and C's selected manifests and selectors must agree.

Every A-selected current dependency is verified by bytes/hash and optional Git blob. P direct source/target/interface rows must exactly correspond to A's already selected rows. C must name the exact P root and every own P output. The current guard and authenticated-range reader declarations must correspond. Each historical descriptor has explicit content/Git identity and unique record pointers and must bind to one selected current reading-view original/commit, with the selected record in bounds. No `actual_reading` string supplies selection authority.

The unchanged reader still enforces final A status/confirmation, exact accepted pointers, zero pending requirements/blocking holds/extra edits, all source and target/base/string bindings, exact P/C provenance and the current HEAD. No literary judgment, after-value, note, title or dependency is invented.

## New tests only

`test_role_group_evidence.py`: 17 pure synthetic tests pass. They exercise the complete new branch and its role-order independence; role/root/child errors; missing, conflicting, extra, duplicated, boolean, incomplete and out-of-bounds selectors; current byte/Git staleness; direct source/target/interface/guard mismatch; historical reader and record selector mismatch; and unchanged finality/hold/source/before-value/accepted-pointer rejection. One synthetic test confirms the pre-existing per-component input spelling still constructs its original result.

`TEST_OUTPUT.txt` is the final passing run. The fixture mocks source admission and selected source reads, uses only synthetic prose and in-memory role artifacts, and runs no QA/tree/installation. No prior title tests or old 100-test suite were run.

`NEGATIVE_CONTROL_OUTPUT.txt` confirms the unmodified exact title-patch base rejects the new synthetic role-group positive fixture with `explicit participating role direct inputs`.

## Actual A: exactly one in-memory construction

At the parent-confirmed stable HEAD `28f42ddb54a393a685d18bd22b137ce43982ad97`, `observe_actual_v06.py` calls the candidate's `prepare_combined_adjudication` exactly once. It uses the real Snapshot and authenticated scoped source reader, with only Git read commands allowed.

Results in `ACTUAL_A_OBSERVATION.json`:

- One actual component and three original distinct task IDs.
- 16 units, 1020 source paragraphs and exactly ten original P `en` operations.
- Seven target payloads constructed only in memory; each exact P after-value and every other target field match the independently reconstructed expectation.
- One scoped source read, 677905 selected source bytes. No whole admitted source blob read.
- All 59 selected current dependencies included in the in-memory plan. Four historical original descriptors bound to their selected current views; no historical original payload or old tree reopened.
- Snapshot reads: 11695745 bytes; read-only Git calls: 93 `ls-tree`, 90 `cat-file`, three `rev-parse`.
- QA calls 0. No formal entry, tree construction, Git object writes, native state, installation, plan persistence or payload persistence.
- All 12 frozen P/C/A files, all 16 selected current targets and the Git index remain byte-identical during the actual observation.

An earlier observation preflight used the stale initial HEAD and stopped at `unchanged_head` before any combined-reader call. The parent supplied the stable current HEAD; its one subsequent actual construction succeeded. `HEAD_PREFLIGHT_REJECTION.txt` retains that diagnostic; it is not a failed literary or QA result.

## Original preservation and concurrency boundary

`BEFORE.sha256` and `AFTER.sha256` verify all 12 V06 P/C/A originals, 16 V06 targets, AGENTS, bridge, scoped source, the supplied title candidate and external index unchanged. `SELECTED_ORIGINALS_RECHECK.txt` is the exact selected-byte check immediately before the one actual construction. Checkout status was clean before and after.

The initial delegated request named HEAD `3c0a65aec70900c9950a88b52e83cedab687cd11`; the first persisted baseline was captured at concurrent parent HEAD `f2ab0118c7c66c1b4836a83fecddc84bda40847b`. The parent then advanced to `28f42ddb54a393a685d18bd22b137ce43982ad97` for V08 installation and the 583 backup record, not V06 input changes. Baseline HEAD/index differences record that parent activity, not candidate writes. Within the actual observation's stable window, HEAD/index and selected originals were unchanged. The parent had separately installed the exact original title-patch base into the checkout; this worker never wrote any checkout file.

No frozen artifact was rewritten or re-signed. No whole-history check, existing title-test rerun, formal preparation/QA/installation, commit, upload, helper spawn or peer communication was performed. This report supplies evidence for a separate independent technical review; it is not approval.
