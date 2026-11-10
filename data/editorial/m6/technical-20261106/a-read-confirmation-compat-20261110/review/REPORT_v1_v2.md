# Independent technical review: v1 and incremental v2

**Disposition: BLOCKED. Neither candidate has an independent installation PASS.**

## Exact reviewed bytes

- Formal source: 48,544 B; SHA256 `0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.
- v1: 57,854 B; SHA256 `5d4643ce2389aa442ec80b21cbd1f0708d70bb7e1c7e04918595b410f19ce77b`.
- v2: 58,806 B; SHA256 `30269964d567909e7a4cea99cfe9f3f53b4bd3accbd7bd86f10b47fb82b1ad32`.

Reviewed the complete formal-to-v1 patch and all v1-to-v2 additions. Independent AST comparison confirms that v1 changes only `prepare_combined_adjudication` and adds `_flat_chain_edges`; v2 changes only `_counter_lock_id` and `_counter_producer`; all other definitions and non-function nodes remain identical.

## Reproduced defects

1. **Explicit source selections are not enforced.** v1 `_flat_chain_edges` lines 261–284 validates that each declared range is in the admitted index, then `_same` compares only path/bytes/SHA. A can select only SU-000002 while P/C also select SU-000001, or all three can select only SU-000002. The target is SU-000001. Both cases ACCEPT, and the later source reader reads SU-000001 anyway. The synthetic index contains real, separately encoded valid ranges for both units, so this is not a corrupt-index or malformed-range test. Require matching explicit source range selections across A/P/C and explicit coverage of every needed target unit when those ranges are supplied. Additional expressly selected interface ranges may remain historical/read-scope provenance; no new full-source scan or historical replay is requested.

2. **Bad canonical role targets are silently bypassed.** v1 lines 287–292 checks optional A `target_bases`, but not P/C `target_bases`. Adding `target_bases: []` to either role input manifest still ACCEPTS its valid `target_inputs`. These known canonical/alias assertions must agree rather than fall back. Optional AI `canonical_task_id: /root/wrong` is also ignored, whereas equivalent P/C manifest conflicts correctly reject.

3. **Observed redundant root assertions can contradict the selected roots/identities.** A root `producer_task_id` or `counter_reviewer_task_id` can disagree with its selected component and AI yet ACCEPT. C root's observed `producer_output_lock` may contain a wrong SHA while its `producer_artifacts` and component select the correct P root; ACCEPT. A/P/C root `input_lock` can name a wrong SHA while their locked own outputs select the correct input manifest; ACCEPT. These fields exist on the actual V04 artifacts. They must be assertions of the selected identities/own children, not ignored competing declarations. Tests change only the redundant assertion and re-freeze the synthetic containing roots; they do not accidentally change the selected valid child rows.

4. **v2 `P_root` ignores explicit optional Git identity/type conflicts.** `_counter_producer` now checks `P_root` through `_same`, but `git_blob: 000…000`, `git_blob: null`, or `commit: null` still ACCEPT with valid path/bytes/SHA. Verify any supplied Git blob against the selected current P root, and validate commit provenance syntax without fetching/replaying older trees. Actual V08 `P_root` has only path/bytes/SHA, so these checks need not require optional fields or alter frozen originals.

The actual frozen A/C files were inspected only for structure and exact identities. This review does not allege that their real fields conflict; it identifies missing fail-closed guards in the compatibility reader. No literary judgment was made or reopened.

## Independent tests and boundaries

- `INDEPENDENT_RESULTS_v1.json` and `INDEPENDENT_OUTPUT_v1.txt`: 27 separately designed local probes. A new two-unit flat fixture reuses only the existing mainline `Fixture` snapshot/byte transport and encoding helpers, not the author's test class or assertions. Happy alias/canonical paths preserve payloads and all fixture bytes. The probes also reject false canonical reading despite true alias, unknown reading phrases, null canonical A targets/direct selectors, wrong role/ID, duplicate chain paths, missing support, bad selected blob/commit, invalid source range hashes and contradictory source IDs.
- `INDEPENDENT_RESULTS_v2.json` and `INDEPENDENT_OUTPUT_v2.txt`: 25 incremental C-protocol probes, 22 expected outcomes and the three unexpected accepts in item 4. Correct exact protocol and matching canonical/alias IDs pass; missing fields, wrong schema/type/role, cross-protocol worker/producer/schema mixtures, same P/C, mismatched aliases and wrong P-root path/bytes/SHA reject.
- v2 inherits v1 defects by exact unchanged AST; v1 probes were not rerun against v2.
- `INDEPENDENT_AST.json` records scope and pins.
- Temporary reproducible scripts: `[historical staging path omitted]` and `[historical staging path omitted]`.
- Every process importing project code used `python3 -B -X pycache_prefix=<fresh nonexistent /tmp path>`; guards run before imports.
- Actual full-slice readers rerun **0**; author suites rerun **0**; formal QA/entry/install **0**; repository/index/ref/literary/status/ledger writes **0**. Author's completed real V04/V08 observations remain their own evidence and were not relabeled as independently rerun.

Parent remains the sole installer. Preserve all frozen originals. Review only the forthcoming fix delta and affected positive/negative tests; no whole-repository regression, literary rereview or repeated real full-slice reader is needed to resolve these exact findings.
