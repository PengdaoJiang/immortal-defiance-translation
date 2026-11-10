# v2: exact observed V08 C identity protocol

Candidate only, not installed. All v1 files remain byte-identical; `V1_PRESERVATION.txt` records a successful check of the original v1 manifest. This new subdirectory contains only the additional candidate, focused tests, actual-read observation and evidence. No actual V04 reader or v1 suite was rerun.

## Exact candidate and delta

- v2 `combined_adjudication.py`: **58806 B**, SHA256 `30269964d567909e7a4cea99cfe9f3f53b4bd3accbd7bd86f10b47fb82b1ad32`.
- v1 source remains 57854 B, SHA256 `5d4643ce2389aa442ec80b21cbd1f0708d70bb7e1c7e04918595b410f19ce77b`.
- `V2.patch` is the complete incremental v1-to-v2 diff. `FULL_FROM_FORMAL.patch` also includes v1 against the original 48544 B formal source, SHA256 `0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073`.

Only `_counter_lock_id` and `_counter_producer` differ from v1. A single observed-protocol `if` was added to the former; `P_root` was added to the latter's existing explicit-upstream comparison loop. AST reconstruction proves their existing branches identical after removing those additions. Every other v1 function, including all reading-confirmation, flat-chain and prepare logic, plus imports/constants, remains AST-identical. See `MINIMAL_CHANGE_AUDIT.json`.

The additional protocol is accepted only for integer `schema_version: 1`, exact role `independent M6 counter-review`, full real canonical-task-shaped `C_task_id` and `P_task_id`, and an explicit `P_root`. Any one new field triggers the complete protocol requirement; bad/missing fields cannot fall back to redundant canonical IDs. P and C must differ and match the externally selected component. Every present C canonical ID (`counter_reviewer_task_id`, `counter_task_id`, `task_id`, `canonical_task_id`) and P `producer_task_id` must agree with its corresponding alias. Mixing with `worker`, `producer`, or another `schema` declaration rejects. `P_root` is checked with the same exact path/typed-byte/SHA upstream comparison used for `input_freeze_ref` and `exact_producer_root`; all present upstream declarations must match the actual selected P root. No other document supplies or repairs the C root's responsibility.

## Verification

**9 new affected synthetic tests passed**, with subcases for alias-only success, all matching redundancy, null/false/wrong types, empty/malformed/wrong task identities, same P/C, missing schema/role/fields, mixed protocols, bad upstream roots and conflicting redundant upstream declarations. Small canonical and worker/producer fixtures were compared with v1; outputs, changes and real role IDs agree. v1 correctly rejects the previously unsupported new root. No broad old test suite ran.

One actual pure `prepare_combined_adjudication` call using real `Snapshot` and `scoped_source.read` exited **0** at HEAD `8e920c4c18c3fbf4d2af878d189175b551b71d22`:

- Actual C root: `data/editorial/m6/v08/counter-939-954-continuation-20261110/output-locks.json`, 3048 B, SHA256 `b4735e643d9f9ab15a2fceb476eba05b2b4ca265136eca460d6373b254944b24`.
- Actual A root: `data/editorial/m6/v08/adjudication-939-954-continuation-20261110/output-locks.json`, 9613 B, SHA256 `86e2a91107e87f6c1366e551147caa26a806410a0ec2a955f4a002af2344ebfe`.
- 1 actual component, 16 units / 925 paragraphs, 6 exact `en` replacements, 6 returned in-memory payload files / 112047 B. All other target fields, including complete notes and absent-note states, remain equal.
- One scoped source read, 626585 B, using the unchanged authenticated 539241 B v2 index SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`. 78 A-selected P input rows and 4 C input rows remain in the existing standard direct-input reader. All 108 distinct Snapshot payload paths were within the explicitly selected domain and own P/C/A artifacts. No whole source or older Git tree was read.
- Final in-memory plan: 42264 B, SHA256 `f6a1e2676fb3d7d291ae7a170b61001b29340591c6a64e74075ca5b6fda4933a`; pure reader 0.904879 s. No plan/payload tree was materialized.
- A/P/C files, 16 formal target files, formal code and Git index were checked byte-identical before/after. Frozen root authors and all original bytes were preserved.
- **QA 0, entry.prepare 0, formal installation 0, Git object/tree/index/ref writes 0, native/cold/full-source rebuild 0.** The observer restricts Snapshot Git calls to reads and asserts relevant formal entry/QA modules were not imported.

Each project import used `python3 -B -X pycache_prefix=<new previously nonexistent /tmp path>`, asserted before project imports. No cache was deleted or reused. No helper, upload, repository copy, remote synchronization or status/ledger write occurred. Read-window completion was reported to the parent immediately after exit, before this report.

## Conditions

The sole formal outlet remains `/root/advance_translation_m6`. Independent review must examine this exact v2 source and both diffs before installation. v2 contains v1 unchanged plus the two narrowly modified C functions. This actual pure-read result is not formal prepare/QA, literary acceptance, installation or native-current certification. Later HEAD changes still require current Snapshot/direct-input binding; they do not justify altering or re-signing old roots. M6 only, stop after M6. No M7, publication, cleanup, resumed old helpers or change to Drive frequency.
