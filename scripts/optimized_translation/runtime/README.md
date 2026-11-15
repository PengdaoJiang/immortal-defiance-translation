# Capability-driven runtime

This runtime release implements semantic storage and host capabilities. Python/Git operations establish the capabilities they use and report unavailable semantics explicitly. Its release identity is separate from the sealed v42 runtime; the validation section records the tested environment and scope.

## Architecture

- The thirteen domain/core modules retain their source-data encoding, native schema, provenance rules, UNKNOWN semantics, bounded owner processing and checkpoint identities.
- `platform_api.py` owns file flush/directory flush, exclusive creation, atomic no-replace publication, atomic replacement, cooperative mutex and process/resource governance. Its exact bytes participate in the native and compound execution pins, the bundle manifest and host verification.
- Mutexes use SQLite EXCLUSIVE transactions. Real-process contention and lock release after a killed holder are tested.
- Git transport diagnostics use bounded queues and reader threads. The persistent object probe uses a bounded diagnostic reader with complete process/pipe cleanup.
- Durable reference CAS verifies the directly addressable ref, flushes its exact file and directory chain, then checks the root again. A capability failure before CAS stops publication; a fence failure after CAS reports failure with a potentially advanced ref. Journal/intent recovery repeats the fence, including when the candidate is already current.
- `host_checkpoint.py` exposes `h.platform` so provisioning uses the same authenticated implementation.

Domain and host modules import successfully with optional OS-specific modules and primitives removed. Core build/query operates independently of the resource-limit module. A requested unavailable storage or governance operation raises `CapabilityUnavailable`.

The bundled provider is capability-tested standard-library code. A new provider is vendored, reviewed, added to the source-local registry and included in a new release identity. Each environment supplies its own capability-probe results.

## Capability API

See `PLATFORM_API.md` for exact behavior. Main entry points:

- `write_exclusive(path, bytes)` performs short-write checks and file flush. The caller must also sync the containing directory for namespace durability.
- `sync_directory(path)`, `open_read(path)`, `publish_noreplace(src, dst)`, `atomic_replace(src, dst)`.
- `repository_lock(path, timeout=30.0)` coordinates cooperating processes. It uses a separate SQLite lock database.
- `set_worker_limits(memory_bytes=..., cpu_seconds=..., file_bytes=...)` returns JSON-compatible requested and observed inherited per-process limits.
- `spawn_supervised(command, **kwargs)` and `terminate_and_reap(process)` provide the exact supported supervision scope.
- `resource_snapshot()` reports the observed resource values and their declared units.
- `probe(directory, required=[...])` performs actual disposable operations on that filesystem. The result includes per-capability availability and limitations. A required failure raises with its complete report.

Capability names are `exclusive_create`, `nofollow_read`, `file_sync`, `directory_sync`, `publish_noreplace`, `atomic_replace`, `repository_lock`, `worker_limits`, `resource_snapshot`, and `process_group_supervision`.

```
python -B host_checkpoint.py capabilities --directory /selected/workspace
python -B host_checkpoint.py verify-bundle
```

The explicit-root `admit` and `query` CLI/API contracts use external expected latest, exact checkpoint/host authentication, a same-instance repository and the matching execution pin. Hot query reads the required bounded objects directly.

## Query storage policy

The one-line core change from the frozen platform candidate sets `query(..., cache=False, ...)`. Ordinary native and host queries use bounded verified-object memory caches and the small cooperative lock database. Existing diagnostic result databases remain separate.

The low-level diagnostic option `cache=True` writes full query results with unbounded retention and no read-path benefit. The host CLI uses `cache=False`. Each checkpoint retains the execution identity under which it was created.

`QUERY_CACHE_MINIMAL_DIFF_PROOF.json` and `QUERY_CACHE_MINIMAL_DIFF.patch` record the complete one-line core difference. The prior frozen candidate remains unchanged.

## New identities and roots

The platform adapter has new native and compound execution pins. Sessions and checkpoints retain their original pins.

The native schema, raw data, encoders and initial native tree retain their original identities. Differential synthetic tests confirm identical N0. Compound M embeds the execution pin and therefore changes. `derive_expected_roots.py` independently calculates the new expected M from three bounded objects in an authenticated old M, using its own derivation rather than either runtime or a builder report.

For the authenticated fullbook baseline:

- Expected N0: `ec54f7cf495154a5232b75f70d33959ac1b07b3a`.
- Expected new M: `1296168aa686fe1a65fd09019e5cb0274aaf7db9`.
- Exact evidence: `EXPECTED_ROOTS.json` and `DOMAIN_DIFF_PROOF.json`.

A fresh fullbook run is checked against these independently computed roots. The final integration run passed against these pins; [validation evidence](../../../docs/workflow/optimized-translation-validation.md) records the result. Native responsibility fields use the schema's `UNKNOWN` value; literary decisions, P/C/A and formal installation are recorded in Git domain originals.

## Validation

All final reports refer to the same source identity:

- 30 host tests, including no persistent query results through ordinary host paths.
- 21 bounded-hot metadata tests.
- 14 old/new differential cases, including target/note/source changes, before/after-CAS recovery, transport restore and stored-byte comparison.
- 18 core/platform boundary cases, including absent-capability import, failure before CAS, failure after CAS, recovery durability repair and pipe cleanup.
- 18 platform tests, including optimized interpreter mode and deliberately broken providers.
- 22 original packed regression cases against the new candidate core.

- 4 query-cache policy checks, covering 136 ordinary reads across eight roots and eight targets, existing-cache non-growth, opt-in diagnostic equivalence and fresh-process reopen.

Total: 127 passing checks. `DOMAIN_DIFF_PROOF.json` also compares eighteen unchanged encoder/genesis/replay functions structurally.

## Operational scope

Storage durability follows the operating-system/filesystem fsync contract; power-loss and device-cache behavior were outside the test scope. SQLite locking coordinates cooperating local processes. The supervisor covers one newly created process group, and memory/CPU/file limits apply per process. Descendants outside that group and distributed-filesystem locking require separate implementation support. The reference fence uses directly syncable file refs and reports unsupported reference storage semantics.

The reported checks cover the recorded execution environment and explicit injected failures. Other implementations and environments use the same capability probes and conformance tests. Unavailable required capabilities stop the corresponding operation with a specific report.

Changed authenticated source receives a reviewed release identity and independently derived expected roots.
