# Capability-driven runtime candidate, no default query cache

This is an isolated new runtime, not a patch to any sealed v42 runtime or literary repository. The project targets semantic capabilities rather than a list of operating systems. Python/Git storage and host operations must establish the capabilities they use; unsupported strong semantics fail explicitly. No untested platform is certified by these results.

## Architecture

- The thirteen domain/core modules retain their source-data encoding, native schema, provenance rules, UNKNOWN semantics, bounded owner processing and checkpoint identities.
- `platform_api.py` owns file flush/directory flush, exclusive creation, atomic no-replace publication, atomic replacement, cooperative mutex and process/resource governance. Its exact bytes participate in the native and compound execution pins, the bundle manifest and host verification.
- Mutexes use SQLite EXCLUSIVE transactions rather than importing a specific OS locking module. Real-process contention and lock release after a killed holder are tested.
- Git transport diagnostics use bounded queues and reader threads, not OS-specific pipe selectors. The persistent object probe also uses a bounded diagnostic reader with complete process/pipe cleanup.
- A reference CAS is not considered durable merely because Git accepted a configuration flag. The core verifies the directly addressable ref, flushes its exact file and directory chain, then checks the root again. Before-CAS capability failures stop publication. A post-CAS fence failure returns no success; the real ref may already have advanced. Existing journal/intent recovery repeats the same fence, including when the candidate is already current.
- `host_checkpoint.py` exposes `h.platform`, so provisioning code can use the same authenticated implementation instead of importing an unpinned helper.

Whole domain and host modules import successfully in a subprocess with optional OS-specific modules and primitives removed. Core build/query does not require the resource-limit module. Requesting a missing strong storage or governance operation raises `CapabilityUnavailable`; there is no silent weaker fallback.

The current bundled provider is capability-tested standard-library code. Future providers must be vendored, reviewed, added to the closed registry and included in a new release identity. Runtime hot-loading of arbitrary external providers under an old execution pin is not supported. This is an implementation boundary, not a claim that all environments currently provide every required capability.

## Capability API

See `PLATFORM_API.md` for exact behavior. Main entry points:

- `write_exclusive(path, bytes)` performs short-write checks and file flush. The caller must also sync the containing directory for namespace durability.
- `sync_directory(path)`, `open_read(path)`, `publish_noreplace(src, dst)`, `atomic_replace(src, dst)`.
- `repository_lock(path, timeout=30.0)` coordinates cooperating processes. It uses a separate SQLite lock database.
- `set_worker_limits(memory_bytes=..., cpu_seconds=..., file_bytes=...)` returns JSON-compatible requested and observed values. The scope is inherited per-process limits, not an aggregate process-tree quota.
- `spawn_supervised(command, **kwargs)` and `terminate_and_reap(process)` provide the exact supported supervision scope.
- `resource_snapshot()` reports units honestly without guessing from an OS name.
- `probe(directory, required=[...])` performs actual disposable operations on that filesystem. The result includes per-capability availability and limitations. A required failure raises with its complete report.

Capability names are `exclusive_create`, `nofollow_read`, `file_sync`, `directory_sync`, `publish_noreplace`, `atomic_replace`, `repository_lock`, `worker_limits`, `resource_snapshot`, and `process_group_supervision`.

```
python -B host_checkpoint.py capabilities --directory /selected/workspace
python -B host_checkpoint.py verify-bundle
```

The existing explicit-root `admit` and `query` CLI/API contracts remain. The hot query path does not enumerate the object store or run cold/replay as a fallback. Host inputs still require external expected latest, exact checkpoint/host authentication, a same-instance repository and the correct execution pin.

## Query storage policy

The only core change from the frozen platform candidate is `query(..., cache=False, ...)` rather than `cache=True`. Ordinary native and host queries do not open or write the `query-cache.sqlite` result database. Existing diagnostic cache files are left untouched. The bounded verified-object memory caches and small cooperative lock database are separate and unchanged.

An explicit low-level `cache=True` remains a diagnostic option. It writes full query results and has no eviction bound or read-path benefit; it must not be enabled for ordinary operation. No host CLI option enables it. The new execution identity does not rebind or modify old checkpoints.

`QUERY_CACHE_MINIMAL_DIFF_PROOF.json` and `QUERY_CACHE_MINIMAL_DIFF.patch` record the complete one-line core difference. The prior frozen candidate remains unchanged.

## New identities and roots

The platform adapter changes the native and compound execution pins. Old sessions/checkpoints must not be rewritten to claim the new pin.

The native schema, raw data, encoders and initial native tree are unchanged. Differential synthetic tests confirm identical N0. Compound M embeds the execution pin and therefore changes. `derive_expected_roots.py` independently calculates the new expected M using only three bounded objects from an already authenticated old M. It imports neither runtime and consumes no new builder report.

For the authenticated fullbook baseline:

- Expected N0: `ec54f7cf495154a5232b75f70d33959ac1b07b3a`.
- Expected new M: `1296168aa686fe1a65fd09019e5cb0274aaf7db9`.
- Exact evidence: `EXPECTED_ROOTS.json` and `DOMAIN_DIFF_PROOF.json`.

A new fullbook run must match these independently computed roots. The final integration run passed against these exact pins; see docs/workflow/optimized-translation-validation.md for its separately authenticated evidence. Its native payload must remain UNKNOWN where the technical schema requires UNKNOWN; existing literary Git facts, P/C/A and formal installation state are separate and are not overwritten by technical success.

## Validation

All final reports refer to the same source identity:

- 30 host tests, including no persistent query results through ordinary host paths.
- 21 bounded-hot metadata tests.
- 14 old/new differential cases, including target/note/source changes, before/after-CAS recovery, transport restore and stored-byte comparison.
- 18 core/platform boundary cases, including absent-capability import, failure before CAS, failure after CAS, recovery durability repair and pipe cleanup.
- 18 platform tests, including optimized interpreter mode and deliberately broken providers.
- 22 original packed regression cases against the new candidate core.

- 4 query-cache policy checks, covering 136 ordinary reads across eight roots and eight targets, existing-cache non-growth, opt-in diagnostic equivalence and fresh-process reopen.

Total: 127 passing checks. `DOMAIN_DIFF_PROOF.json` also compares eighteen unchanged encoder/genesis/replay functions structurally. These results do not replace the required external authorization or literary adjudication.

## Exact limits

Observed fsync success is an operating-system/filesystem contract, not power-loss or device-cache certification. SQLite locking is cooperative and local; distributed filesystem locking is not certified. The bundled supervisor covers a newly created process group, not descendants that deliberately escape it. Memory/CPU/file limits are per process, not an aggregate tree or cgroup. The current reference fence requires directly syncable files refs and rejects unsupported reference storage semantics.

Only this execution environment and explicit injected failures were tested. Other implementations or environments require the same capability probes and conformance tests. Unsupported capability reports are actionable failures, not an instruction to silently disable durability, mutexes or requested limits.

Changing authenticated source requires a new reviewed release identity and independently derived expected roots. Recalculating a manifest cannot make changed code satisfy a previously authenticated release pin.
