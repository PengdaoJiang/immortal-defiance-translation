# Twentysecond independent recovery — candidate only

**39/39 small synthetic transport/Git/history/deployment cases + 4 production-size-policy metadata cases PASS. Actual six-input whole-byte locks, ordered lineage, current-scope preservation and root-confirmed safe-volume boundary PASS. No real bundle, consolidation, restore, upload, remote proof or default switch was performed.**

Root-confirmed safe delivery: **`92057f2b8f8f9c5d2d6e6d1212ef0b8cd0646aff`**, tree **`a47aeb3fd202aaff674a0b81b8a0f22334d23700`**; **1613 complete draft files / 94399 source paragraphs / 11 of 14 M5 packages produced**, including TR-V10 producer receipt `RCP-20261101-0001`. M5 is not completed; M6 remains not-started. `0687e7ed78b05914664e76310a97cc5262cdab78` is only the previous backed-up HEAD, **not** the new target. Root may choose a later exact target/tree/count boundary explicitly before actual execution; never infer it from the clock, current uncommitted work or previous receipts.

## Authoritative old inputs: twentyfirst standalone + five actual post21 deltas

`inputs-twentyfirst-plus-five.json` SHA256 **`365bde1547b87babda34b8c5b0eee2d61408221d7d761ff888b543ed27816b51`** binds exactly six archives, not nine and not any retired chain:

| Input | Whole bytes | Whole SHA256 | Actual Drive locator |
|---|---:|---|---|
| twentyfirst standalone 195500 | 53369632 | `bb260a304775b13e2e35608e2271d689847e35c8de94ae4738b3ac1fe6840be4` | logical manifest `private-drive-a8a48729745af95f04` |
| 2003 | 91626 | `99f6099fedf817e346200c0426e7f8845e7202e73585f98a6243a617fc574666` | `private-drive-c5cd507f2ac010713b` |
| 2022 | 2004972 | `7e4f1a94e4b382eaf5d71454bf9d20e39a68e62c5696bbf3dd20bb64ae2c2d6d` | `private-drive-1d9108e243d37d07f1` |
| 0444 | 502326 | `99d2d59d0567255b612e6660035cab0c900b61d6e44c9d7885d094e83c3f78cb` | `private-drive-f47d81e8873f423190` |
| 0527 | 1525593 | `53557bc92d6dc0ba2294bdb718214acc586054862c73dddcd17a43c2ec19ee82` | `private-drive-8c9c09728ec5d5a2f6` |
| 0619 fifth | 1271617 | `af4fdbcad2feb7d02ce9664be749ccda5e29d623cb07c7c09b32edd79d060428` | `private-drive-bb6458c4fe2b10c7fa` |

The base's completed transport manifest is **2170 B / `0ca5ca20d788bb2685a41dd9f60b55216c18b38fd8f781b2ae21cb1d8ffff502`**. Its logical ID is never a binary-part ID. Ordered parent hashes/sizes/IDs match all five actual manifests. In fifth 0619, the first four parent archive paths use the exact canonical-repository-relative `../backups/...` spelling rather than absolute spelling; the metadata checker explicitly accepts only those two exact spellings, with all other parent identity fields unchanged. No frozen manifest is rewritten.

`CHECK-bindings-and-scope-20261101-0638.json` actually streamed and rehashed all six whole archives. Metadata plan: **11193 old member instances / 11169 unique old paths / 11193 distinct path-hash versions / 24 additional prior destinations / zero collisions / 108 inherited exact historical Git references**. This is not the later new-archive payload preservation audit. Runtime consolidation still rereads and hashes all old members; the separate old-input auditor must prove every old byte version survived the actual new archive.

## Scope and immutable reference

`[historical staging path omitted]` remains the sole live source of `selected_files` and `stable_read`. This directory's reference was captured as **55664 B / `ce50d1803f269d61f33d289738410bcd23e3272472c8dc761a39aa5d8cbbf1f9`**, including the initially declared `review-1619-artifacts` key. Root subsequently corrected that key's nonexistent workspace-sibling address to the actual `immortal-defiance-translation/review-1619-artifacts` directory. The checker permits only this exact root-authorized correction, verifies old address absent, actual `C.md` present and no old six-input archive members under that key; it records the exception without copying a tree. All other roots/files remain subsets. It is never deployed back over the actual tool. Checker preserves both original twentyfirst reference and this newer reference as root/file subsets and checks all function ASTs unchanged. Later reviewed exact additions are allowed; whole-script byte equality with an old reference is not a scope ceiling. All then-observed **9823 selected paths** were checked as a bounded inventory, not a future file-count cap or atomic snapshot.

Only this new preparation directory was written. Its runtime successor functions, historical-byte preservation loop and cumulative thin-pack construction are unchanged; four source files have round labels/date bindings only, with consolidator additionally narrowing its actual input count to six and correcting its description. Transport helper and separate old-input auditor are byte-identical to twentyfirst. `SOURCE-PROVENANCE.json`, `SOURCE-DELTA-CHECK.json` and `DIFF-vs-twentyfirst.patch` expose the changes. The metadata checker newly takes explicit formal-boundary arguments and permits the verified exact relative path spelling described above.

`ROOT-ALLOWLIST.json` is a **proposal** for exact compact evidence only. No actual scope/default changes are made here. Seven exact runtime sources are retained by the consolidator's existing `BACKUP_SOURCE_NAMES` under `tools/backup/`; never scan a whole prep, audit, fixture or cache tree as a new addition. Preserve all already selected roots/files and all inherited old archives/cache scope. The earlier pending boundary and first fixture run remain local history, not alternative execution inputs. A separate technical auditor must create its own verdict/evidence; no independent verdict is supplied here.

## Root-only actual execution, after separate technical audit — NOT run here

Use a new never-used stamp and never run with `python -O`. Do not overwrite or remove old archives, restored directories or failure remnants. Require separate audit, root-reviewed exact prep/audit additions to **then-current actual snapshot**, and a fresh frozen actual snapshot SHA. Hold the selected formal HEAD until capture ends. Per-file stable reads and terminal enumeration are not a globally atomic snapshot; important changed/new/uncaptured work needs a later unique stamp.

The five target variables below must be populated by root from its exact final boundary. The confirmed safe-delivery values above are one valid boundary only while HEAD still equals it. A later fixed boundary requires its own accurate tree/count values. Do not use `git rev-parse HEAD` to silently substitute a new target or count uncommitted drafts.

```sh
export PYTHONDONTWRITEBYTECODE=1
W=[historical staging path omitted]
P="$W/twentysecond-backup-prep"
B="$W/backups"
: "${STAMP:?root chooses NEW YYYYMMDD-HHMMSS}"
: "${TARGET:?root-confirmed exact target commit}"
: "${TREE:?root-confirmed exact target tree}"
: "${DRAFTS:?root-confirmed formal draft-file count}"
: "${PARAGRAPHS:?root-confirmed pinned-index paragraph count}"
: "${PRODUCED:?root-confirmed produced-package count}"
: "${SNAPSHOT_SHA256:?fresh root-frozen actual snapshot hash after exact additions}"
INPUTS="$P/inputs-twentyfirst-plus-five.json"
test "$(git -C "$W/immortal-defiance-translation" rev-parse HEAD)" = "$TARGET"
test "$(git -C "$W/immortal-defiance-translation" rev-parse "$TARGET^{tree}")" = "$TREE"
test "$(sha256sum [historical staging path omitted] | cut -d' ' -f1)" = "$SNAPSHOT_SHA256"
python "$P/check_bindings_and_scope.py" \
  --report "$P/CHECK-root-execution-$STAMP.json" \
  --target "$TARGET" --tree "$TREE" --drafts "$DRAFTS" \
  --paragraphs "$PARAGRAPHS" --produced "$PRODUCED"
# Root reviews/retains the named new check report by exact path if needed;
# re-freeze actual snapshot SHA if its exact allowlist is then amended.
python "$P/build_m5_cumulative_twentysecond_20261101.py" \
  --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_twentysecond_20261101.py" \
  --inputs-json "$INPUTS" --output-dir "$B" --stamp "$STAMP" \
  --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"
CUM="$B/immortal-defiance-cumulative-e237f01b-twentysecond-$STAMP.bundle"
SUM="$B/WIP-consolidation-twentysecond-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-twentysecond-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-twentysecond-$STAMP.git" # must not exist
WIP_RESTORE="$W/independent-twentysecond-wip-$STAMP" # must not exist
python "$P/verify-cumulative-twentysecond-20261101.py" \
  --target "$TARGET" --tree "$TREE" --drafts "$DRAFTS" \
  --paragraphs "$PARAGRAPHS" --produced "$PRODUCED" \
  --increment "$CUM" --dest "$GIT_RESTORE" \
  --report "$B/VERIFY-cumulative-twentysecond-$STAMP.json"
python "$P/verify_consolidated_wip_twentysecond_20261101.py" \
  --summary "$SUM" --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" \
  --report "$B/VERIFY-wip-consolidated-twentysecond-$STAMP.json"
python "$P/audit_wip_input_preservation.py" \
  --summary "$SUM" --inputs-json "$INPUTS" \
  --report "$B/AUDIT-wip-old-byte-preservation-twentysecond-$STAMP.json"
for ARCHIVE in "$CUM" "$WIP"; do
  python "$P/archive_transport.py" prepare \
    --archive "$ARCHIVE" --manifest "$ARCHIVE.transport.json"
  MANIFEST_SHA256=$(sha256sum "$ARCHIVE.transport.json" | cut -d' ' -f1)
  python "$P/archive_transport.py" verify \
    --manifest "$ARCHIVE.transport.json" --manifest-sha256 "$MANIFEST_SHA256"
done
```

Original full baseline is **`e237f01bb8ce60911514b29dbae5487f9e495177`**. Full bundle SHA256 **`50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe`**; historical LFS archive SHA256 **`22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b`**, original paths inherited unchanged. Build only TARGET minus this complete original baseline. Recover into one new empty bare with **original full + exactly one new cumulative bundle**; never active-repo objects, alternates, hardlinks, old cumulatives, or the five Git increments. Actual content/history/LFS/fsck/isolation checks remain mandatory.

Pure standalone WIP restoration reads only **new WIP + successful new isolated bare**, with `required_wip_base=None`, `required_wip_deltas=[]` and zero externally read old WIP archives. Exact historical commit/path/blob/size/hash references are not rewritten to TARGET. The separate old-input audit reads all six authoritative inputs, proving all old members and same-path historical versions survived; those old inputs must not become restore fallbacks.

## Upload and remote-only reconstruction

Root alone uploads to private Drive folder `private-drive-e1183a6a53f816037b`, with permissions unchanged. All archives **>=33554432 B**, including exactly 32MiB, retain the whole and use ordered **16777216 B** binary parts plus a logical completed manifest. Apply this to either cumulative or WIP if threshold is reached. Never truncate history to fit.

Raw-download/size/hash/byte-compare **every actual returned remote binary file** before writing a new completed manifest with its real `transport_files[].drive_id`. Upload and raw-verify that completed manifest too, recording its actual logical ID separately from all part IDs. An uncertain upload outcome must be inspected before retrying. The local draft manifest is not evidence of a remote upload.

Start new download-only directories containing just remotely downloaded completed manifest and declared ordered parts (or the remotely downloaded single file for small mode). Do not place the local original whole there. For each archive:

```sh
: "${REMOTE_COMPLETED_MANIFEST:?downloaded actual completed manifest path}"
: "${COMPLETED_MANIFEST_SHA256:?actual completed manifest hash}"
: "${NEW_REMOTE_ONLY_WHOLE_ARCHIVE:?NEW absolute reconstruction path}"
python "$P/archive_transport.py" assemble \
  --manifest "$REMOTE_COMPLETED_MANIFEST" \
  --manifest-sha256 "$COMPLETED_MANIFEST_SHA256" \
  --output "$NEW_REMOTE_ONLY_WHOLE_ARCHIVE"
```

The helper verifies ordered parts and whole size/hash before tar/bundle restoration. Then run cumulative verification again with `--increment` set to reconstructed remote cumulative and **new** empty bare/report paths; run standalone WIP verification with a new summary copy changing only `path` to reconstructed remote WIP and new empty WIP/report paths. Preserve original summary hashes, target and manifest lock. Neither local original whole nor old inputs may fill a gap.

Root may switch defaults only after actual build, original-full+single-cumulative empty-bare restore, pure WIP restore, separate all-old-byte audit, every remote raw check, remote-only reconstruction/recovery, independent technical audit and accurate final receipt all pass. Retain every old archive. No GitHub push/sharing/publication, desktop awakening, literary acceptance, M6/M7 or restoration of running processes is implied.

## Small bounded rerun

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  [historical staging path omitted] \
  --small-fixtures \
  --dest [historical staging path omitted]
```

The destination must not exist. `--small-fixtures` temporarily scales only the imported test module's policy to 32KiB/16KiB during transport payload tests and restores it before other tests; the runtime helper file remains byte-identical and 32MiB/16MiB. Four additional metadata-only cases verify actual production thresholds 32MiB−1 / exactly32MiB / 32MiB+1 and reject exact32 unsplit. No real 32MiB transport payload was exercised by this run. Additional exact input-count tests accept six and reject five/seven. Six synthetic authoritative inputs exercise base+five historical versions, separate preservation audit and pure recovery with old archive paths unavailable. Original full/LFS production restoration has not been run here. The final fixture tree occupies less than 2MiB; no cleanup/deletion was used.
