# Platform-independent implementation, bounded support claim

**Follow-on:** the explicit task-scoped temporary transfer resolved the earlier Linux input blocker. Same-build real full-book Linux and Windows replay now both passed; see [LINUX-WINDOWS-217-VALIDATION.md](LINUX-WINDOWS-217-VALIDATION.md). Earlier availability checks below remain historical evidence, not the current result. Runtime and filesystem boundaries still apply.

The goal is one complete work/workflow usable wherever an agent and the required local Python/filesystem facilities are available, not a Windows-specific architecture. Two tested systems are evidence for the implementation method, not proof that every operating system or filesystem has been tested. macOS testing is explicitly deferred by the user.

## Runtime and storage contract

- Python 3.11+ for this project's complete workflow, matching its existing technical documentation (the isolated core alone is not a claim of full-pipeline Python 3.10 support), with the standard library modules used by the package. Invoke the current interpreter; do not assume `python`/`python3`, a fixed drive or a fixed checkout directory exists.
- Explicit repository paths and new report destinations. The real-replay repository is read-only; its report and temporary root must resolve outside it. Canonical scripts use `-B`, and imported parsers do not write bytecode into the repository.
- Paths are passed as subprocess argument arrays, not shell fragments. Optional copyable commands explicitly target PowerShell or a POSIX shell, with their different quoting rules. Unicode and spaces are tested; this is not a promise that all reserved filenames, path lengths or Unicode-normalization rules are identical on all filesystems.
- Book/archive payloads use binary reads/writes and explicit UTF-8 conversion. Original-note stdout is bytes, not a text-mode newline conversion. TSV serialization uses explicit newline handling. Candidate metadata text files are UTF-8; platform-native text newlines must not be mistaken for literary byte changes.
- Cooperative writers use the same persistent lock-file path and protocol. Windows uses `msvcrt.locking` on the first byte; Unix uses `fcntl.flock`. Do not remove/replace an active lock file or mix these writers with tools that ignore the lock. Advisory locking is not an access-control boundary.
- Candidate stage and current archive live in the same destination directory/filesystem. Publication replaces one complete archive, not several unrelated files one after another. Recovery and forward publication hold the same lock and compare the expected edition identity.
- A reader pins one open archive generation. A local filesystem may permit replacement while that handle remains open, preserving the old readable generation; Windows sharing rules may refuse replacement instead. On refusal, old current remains intact and stage cleanup/retry is explicit. Never interpret refusal as permission to delete the current file or its active lock.
- `fsync` on a stage file does not make a cross-platform power-loss/directory-durability guarantee. Process-death before/after replacement tests prove only their observed process-level boundary.

## Supported operational envelope

Use a local filesystem with functioning exclusive locks and same-filesystem atomic replacement, normal Python file access, and sufficient storage for explicit stage/checkpoint operations. Files should remain under one cooperating workflow, without an external writer concurrently editing the objects or manifests. Network shares, cloud-synced folders, FUSE-like remotes, hostile directory replacement, cross-device rename, unusual sharing/antivirus behavior and quota/exhaustion edge cases require their own verification; they are not covered by the present blanket claim.

An observed lock error is fail-closed. In build 217 the low-level lock wrapper classifies every locking `OSError` as `Busy`, so that label alone is not proof that another writer exists: unsupported locking, permissions or I/O failure can also surface there. Do not automate indefinite retry based solely on `Busy`; inspect the underlying exception/environment. This is a diagnostic limitation, not an unlocked fallback. No lock failure permits publication.

## Evidence matrix

- Linux: build-217 synthetic suite 217/217, including Unicode/path handling, exact original bytes, lock lifecycle/process death, candidate publication/recovery and indexed reads. Same-build real-corpus replay could not be run with the currently available access paths; see the concrete checks below. It is not implied by this suite.
- Windows: build-217 suite 216 passed/1 directory-symlink permission skip; full real-corpus source, candidate, old/new CLI, static links and rollback replay passed. See WINDOWS-217-VALIDATION.md for exact scope and timing.
- macOS: not tested, deliberately deferred. The Unix implementation is a portability design basis only.

The architecture is platform-independent in its data model and chosen standard-library mechanisms within this envelope. This does not mean all platforms are empirically certified, nor does platform validation grant literary acceptance or perform a formal cutover.

## Standard-library contract references

- [pathlib host path semantics](https://docs.python.org/3.12/library/pathlib.html)
- [subprocess argument arrays and binary capture](https://docs.python.org/3.12/library/subprocess.html#subprocess.run)
- [Windows msvcrt.locking](https://docs.python.org/3/library/msvcrt.html#msvcrt.locking)
- [Unix fcntl.flock](https://docs.python.org/3/library/fcntl.html#fcntl.flock)
- [os.fsync](https://docs.python.org/3/library/os.html#os.fsync) and [os.replace](https://docs.python.org/3/library/os.html#os.replace)

Independent review reran 35 focused platform/lifecycle/publication/multi-member/reader tests successfully under the package's documented import setup. It found no architecture-level platform-safety defect. WSL and Windows must not write the same store concurrently: this review does not prove interoperability between their different lock mechanisms. A WSL validation, if available, must use its own isolated writable destination and only read the formal source checkout.


## Linux real-corpus availability checks (2026-11-17)

The Windows computer has no installed WSL distribution/runtime; Docker/Podman executables, common installations and matching services were not found. No feature, software, daemon or image was installed or enabled.

Saved cloud configurations contain only a default environment without a repository. A cloud `git ls-remote` of the known repository failed because no GitHub username/credential was available in that command environment. The connected GitHub service remains useful for small source-code reads but did not supply the full novel: a bounded `fetch_file` request for the first two lines of the known-commit original returned empty content and the blob identity; `fetch_blob` for that returned identity failed with transport closed; the service's supported raw-file fetch returned HTTP 400, explicitly identifying an oversized/unsupported content response. These are actual checks, not an assumption that the repository is missing.

Consequently **Linux real-full-book validation is unrun**, while Linux 217 synthetic tests and Windows same-code real-full-book validation are completed. No reverse Drive transfer of the full repository, credential extraction, software installation or substitution of synthetic data was used to hide this boundary. The implementation method is portable within the stated standard-library/local-filesystem contract; a full Linux workload claim awaits an allowed environment with complete real inputs.

A final Linux rerun of the unchanged 217 Python source set passed all 217 tests in 4.221 seconds. All 50 Python source files were compared byte-for-byte with the exact `d6dc508470272413d4ae9419aa24a9f1c0cfd05a2da8c9206518094ba269fe32` archive that passed the Windows full-book run. This confirms the code-version comparison, not missing Linux corpus coverage.
