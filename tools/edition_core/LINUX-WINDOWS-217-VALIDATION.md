# Same-build Linux and Windows real-work validation

Build 217 has now completed real full-book isolated replay on both Linux and Windows. The implementation did not change between runs. This supports the platform-independent implementation within the local-filesystem/Python contract in PLATFORM-SUPPORT.md; it does not certify every platform or replace literary acceptance. macOS remains deliberately untested.

## Input and version control

With explicit user permission for this round only, the Windows task captured the actual read-set of the unchanged 217 replay: 2,150 necessary tracked files, 148,950,595 original bytes. Two temporary ZIPs carried source, existing domain translations, dictionaries, the actual reader, required acceptance records and the three formal masters used as read-only oracles. No `.git`, repository history, credentials or unrelated untracked files were transferred.

Both archive hashes and all per-file hashes were verified on Linux before use. Both packages carried an identical transfer manifest. An independent reviewer reread and rehashed every input after the run: zero changes. The original Windows HEAD is `f8a22e368f749be87b925dc216e5224ab3ea0aca`. The Linux temporary snapshot's Git HEAD is explicitly synthetic, used only for before/after preservation checks, not presented as the original history. This distinction is recorded in LINUX-WINDOWS-217-RESULT.json.

All 50 Python source files match the exact Windows-tested package SHA256 `d6dc508470272413d4ae9419aa24a9f1c0cfd05a2da8c9206518094ba269fe32` byte for byte.

## Results

| Step | Linux seconds | Windows seconds |
|---|---:|---:|
| Source-first full import | 10.783 | 9.959 |
| Existing decision to candidate install | 7.370 | 7.852 |
| Archive consumer bundle | 0.514 | 0.609 |
| Real legacy/candidate/snapshot entrypoints | 2.962 | 3.353 |
| Explicit rollback | 0.326 | 0.329 |

These are individual runs, not performance guarantees or controlled benchmarks across identical hardware. Linux used Python 3.12.14 on Linux 6.18.57, with the isolated destination on tmpfs; Windows used Python 3.13.7 on NTFS (the C: fixed drive held the repository and test temporary directory).

Both runs produced 122,799 records, preserved 1,164 historical corrections, verified 7 static member links, and measured 84,400,006 bytes for the optional explicit snapshot. That snapshot is not an automatic extra copy on the normal publication path.

The four actual canonical CLI outputs had exactly equal lengths and SHA256 on both platforms:

- Chapter: 8,172 bytes.
- Metadata: 3,270 bytes.
- Deferred-note view: 1,015 bytes.
- Original note: 616 bytes, including exact UTF-8 content; SHA256 `8399e457fd69496fb36d3812b1e2c125cb020c47f936762e3b4fd4245f07a6a9`.

The candidate CLI and self-contained snapshot CLI matched their pinned edition in all four views, and rollback restored the old edition. Cross-platform exact-output comparison covers the four recorded canonical views; the two full ZIP files are not claimed byte-identical (edition identifiers are newly generated), and this report does not invent an unrecorded cross-platform hash comparison for every master member. No real formal path was repointed. The formal Windows data and Git state remained unchanged; the Linux copied inputs and isolated Git state remained unchanged as independently verified.

Linux's 217-test suite passed without skips. Windows passed 216 and skipped one directory-symlink case because its current account lacked that permission; no privilege escalation was performed. Standard-library contract review and 35 focused platform/lifecycle checks also passed. The known fail-closed Busy diagnostic limitation and filesystem concurrency/durability boundaries remain documented in PLATFORM-SUPPORT.md.

## Cleanup and remaining boundaries

The Linux temporary corpus replica, synthetic Git data, temporary generated outputs and both downloaded corpus ZIPs have been removed and absence verified. Only compact result metadata is retained as architecture evidence. The Windows temporary transfer/download/generated directories have also been removed, and its original HEAD/status rechecked unchanged. After the user explicitly confirmed permanent deletion of the two named temporary ZIPs, both Drive deletions succeeded and each subsequent metadata lookup returned 404 NOT_FOUND. No other Drive objects were changed. Cleanup of this round's input copies is complete.

The experiment reuses the previously reviewed two-sentence local preference. It does not judge a new literary decision, relax the accepted M7 locks, install a new formal manifest, or perform a production cutover. No software or OS feature was installed, and this temporary transfer does not establish a normal data-exchange channel.
