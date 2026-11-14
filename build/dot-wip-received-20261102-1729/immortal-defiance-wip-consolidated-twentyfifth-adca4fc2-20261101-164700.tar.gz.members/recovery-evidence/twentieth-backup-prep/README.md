# Twentieth recovery bundle — mechanical preparation, not a completed backup

## Verified preparation

- Fixed root-confirmed formal target `0fdbb0c82a7f622552332a055c4671284b98a456`, tree `203b306135738770f559d55e5d174da7ec508cbb`: **1555 draft paths / 91020 source paragraphs**, 10/14 M5 packages produced, M5 not completed, M6 all not-started. Counts use the pinned source-unit index and control metadata, not a repeated literary/body audit. Later working-tree deliveries are not part of this formal target.
- `synthetic-tests-20261031-1648/REPORT.json`: **36/36** existing bounded cases (15 transport, 21 Git/byte-preservation/deployment); stderr empty. Exact 32MiB and >32MiB archives were assembled from ordered 16MiB parts in synthetic download directories without their original whole archive. Bad locks/order/duplicates/missing/bad parts/overwrite/wrong logical IDs are rejected.
- Four runtime builder/verifier sources are whole-file nineteenth successors with **round-name replacements only**; every runtime function, old-version loop and thin-pack construction is unchanged. Transport and independent old-input byte auditor are byte-identical. Tests change only current/prior source bindings and labels. `SOURCE-PROVENANCE.json`, `SOURCE-DELTA-CHECK.json`, `*.diff`, and `DIFF-vs-nineteenth.patch` record exact source and candidate hashes. The bounded metadata checker separately changes fixed bindings, four newest root checks, and disables bytecode.
- Actual snapshot reference is **36324 B / `fc4143c3519e5600ae9a4d9af136cba963f9563a7ecb193a8340fbad29b8bcbe`**, copied byte-for-byte, **not deployed**. The final read-only observation selected 8570 paths, all 40 recovery roots and 123 exact recovery files, including all observed regular files in 1540–47, 1548–55, 1556–63, and **1564–71**. This count is not a future scope limit or an atomic capture claim.
- `CHECK-bindings-and-scope-20261031-1651.json`: final nine actual manifest lineage and `parent_archives` fields/lengths pass; base completed-manifest lock and logical/part distinction pass. Metadata preservation plan: **9776 old member instances / 9689 paths / 9776 path-hash versions / 87 additional prior destinations / 0 collisions / 72 inherited Git refs**. This does not replace the post-build independent byte-preservation audit.

No canonical project files, index, refs, commits, actual snapshot source, old preparation/audit source, backup archive or remote object was changed. No actual build, restore, upload, deletion, default switch, literary P/C/A judgment, second construction task, helper or automation was performed. One early read-only import emitted Python bytecode caches under this prep and `[historical staging path omitted]`; they are excluded from every proposed allowlist. Later imports/tests disable bytecode. The actual `[historical staging path omitted]` snapshot source stayed at the exact hash above.

## Exact inputs and boundaries

`inputs-nineteenth-plus-eight.json` SHA256 **`e23ce18b715778e7cbaf31b0540777148a00cff170ad81dd7b7c158e53f034b4`** contains only:

1. Nineteenth whole standalone WIP `immortal-defiance-wip-consolidated-nineteenth-2ed2fe9c-20261031-140100.tar.gz`: **44219433 B / `3b13f56cc5af8690711346c373f3da28a5da05d0bbba50fc252ae9d95f584ed3`**. Logical completed-manifest Drive ID **`private-drive-1c26d483ac784b1b94`**, not any binary part. Adjacent `.complete.transport.json`: **1907 B / `1a60afed1490a53ff3424324fbd65929fc9a0d843bf560bf0962f2cde0ffa4d2`**.
2. Ordered deltas **1419, 1438, 1456, 1510, 1531, 1611, 1630, 1648**; exact sizes, whole SHA256s and actual Drive IDs are in the config. Root confirmed all actual uploads/raw comparisons; this preparation does not claim another remote audit.

Final eighth WIP: **303080 B / `33531299b67459323606970a85a18c8cb51007d3fb415e44dbde13b8daa8945c`**, Drive `private-drive-927f723dbd6c2dfbba`. Final eighth receipt: `RESTORE-increment-0fdbb0c8-20261031-1648.md`, **1448 B / `c367343a584da2a49234f310b3e0f852aa41c60fa3f980391e9b55d1db49f12c`**, Drive **`private-drive-4ccfc8d2b80b5d39c6`**; root confirmed receipt/Git/WIP remote raw cmp and all 58 WIP data members.

`ROOT-EXECUTION-BOUNDARY.json` records the fixed formal target. The earlier `inputs-nineteenth-plus-seven.pending.json` is explicitly non-executable historical preparation, not an alternative build input. There are now eight post-base deltas: **do not run snapshot to create a ninth old-chain increment**. No eighteenth chain, nineteenth cumulative, or small Git increment is a new build or restore fallback.

## Exact scope additions — proposal only

Root independently reviews `ROOT-ALLOWLIST.json`, adds only its exact compact files to **the then-current actual snapshot**, preserves every existing root/file, and then pins the new actual snapshot SHA. Seven exact runtime source files are already retained by the consolidator's unchanged `BACKUP_SOURCE_NAMES` under `tools/backup/`; do not duplicate a whole prep tree. `AUDIT-ALLOWLIST-PROPOSAL.json` describes six eventual independent-audit files: add them only after an actual separate audit creates and locks those bytes. No audit result is supplied or impersonated here.

**Never deploy this reference snapshot over actual `[historical staging path omitted]`**: actual scope may have advanced. Never scan this entire prep, the eventual audit directory, fixture directories or bytecode caches. Only the single compact synthetic report inside the fixture tree is allowlisted. All fixture binaries/Git objects remain local test evidence, not recovery inputs.

The metadata checker requires its exact original snapshot reference and fixed HEAD and is a pre-addition check; after root appends exact files or roots, use the independent auditor's explicit reference-subset / unchanged-function checks instead of rolling actual scope back to make a byte-equality test pass.

## Root-only real execution (NOT run by this preparation)

Use a never-used root-chosen stamp. Do not run with `python -O` or concurrently for the same stamp. Hold formal HEAD at this target until real capture ends. WIP may continue to receive uncommitted work: capture uses existing stable reads, terminal additions and explicit unstable/vanished/changed-after records, **not a globally atomic instant**. Important uncaptured changes require another new stamp; preserve failure remnants and old archives, do not overwrite.

```sh
export PYTHONDONTWRITEBYTECODE=1
W=[historical staging path omitted]
P="$W/twentieth-backup-prep"
B="$W/backups"
TARGET=0fdbb0c82a7f622552332a055c4671284b98a456
TREE=203b306135738770f559d55e5d174da7ec508cbb
INPUTS="$P/inputs-nineteenth-plus-eight.json"
: "${STAMP:?root-chosen NEW YYYYMMDD-HHMMSS}"
: "${SNAPSHOT_SHA256:?root-frozen then-current actual snapshot SHA AFTER reviewed exact allowlist additions}"
test "$(git -C "$W/immortal-defiance-translation" rev-parse HEAD)" = "$TARGET"
test "$(git -C "$W/immortal-defiance-translation" rev-parse "$TARGET^{tree}")" = "$TREE"
test "$(sha256sum [historical staging path omitted] | cut -d' ' -f1)" = "$SNAPSHOT_SHA256"

python "$P/build_m5_cumulative_twentieth_20261031.py" \
  --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_twentieth_20261031.py" \
  --inputs-json "$INPUTS" --output-dir "$B" --stamp "$STAMP" \
  --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"

CUM="$B/immortal-defiance-cumulative-e237f01b-twentieth-$STAMP.bundle"
SUM="$B/WIP-consolidation-twentieth-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-twentieth-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-twentieth-$STAMP.git" # must not exist
WIP_RESTORE="$W/independent-twentieth-wip-$STAMP" # must not exist
python "$P/verify-cumulative-twentieth-20261031.py" \
  --target "$TARGET" --tree "$TREE" --drafts 1555 --paragraphs 91020 --produced 10 \
  --increment "$CUM" --dest "$GIT_RESTORE" --report "$B/VERIFY-cumulative-twentieth-$STAMP.json"
python "$P/verify_consolidated_wip_twentieth_20261031.py" \
  --summary "$SUM" --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" \
  --report "$B/VERIFY-wip-consolidated-twentieth-$STAMP.json"
python "$P/audit_wip_input_preservation.py" \
  --summary "$SUM" --inputs-json "$INPUTS" \
  --report "$B/AUDIT-wip-old-byte-preservation-twentieth-$STAMP.json"

python "$P/archive_transport.py" prepare --archive "$WIP" --manifest "$WIP.transport.json"
TRANSPORT_MANIFEST_SHA256=$(sha256sum "$WIP.transport.json" | cut -d' ' -f1)
python "$P/archive_transport.py" verify \
  --manifest "$WIP.transport.json" --manifest-sha256 "$TRANSPORT_MANIFEST_SHA256"
```

Cumulative construction is explicit TARGET minus original full **`e237f01bb8ce60911514b29dbae5487f9e495177`**. Independent Git restore imports **only original full plus the single new cumulative** into a new empty bare, never active repo objects, alternates, hardlinks, old cumulative or small increment supplements. Original full/LFS paths and exact hashes are inherited unchanged. Git/content/source coverage/history/LFS/fsck/isolation checks remain mandatory and do not confer literary approval.

Standalone WIP restore reads **only the new whole WIP and the successful new independent bare**; `required_wip_base=None`, `required_wip_deltas=[]`, old archives externally read zero. The separate preservation auditor independently reads all nine authoritative old inputs and verifies **every old member and every historical byte version** in the new standalone; these nine inputs are audit authority, never pure-restore fallback. Existing historical Git references keep their exact commit/path/blob/size/SHA, not silently rewritten to current TARGET.

## Multipart and remote-only recovery

For any archive **>=33554432 B**, including exact 32MiB, preserve the complete original archive and make ordered **16MiB** binary parts plus logical manifest. A part is never a tar/bundle. Run the same prepare/verify for cumulative if it reaches the threshold. No size-driven trimming or historical-version loss.

Only root uploads. Verify every returned remote part's raw bytes first. Put actual `transport_files[].drive_id` values into a **new completed manifest**, lock its bytes/SHA, upload it, and raw-verify its actual returned logical manifest ID; logical ID is not a part ID. After an interrupted upload, inspect whether it succeeded before retrying.

In a new independent directory containing **only downloaded parts and completed manifest, not any local whole archive**, run:

```sh
python "$P/archive_transport.py" assemble \
  --manifest "$REMOTE_COMPLETED_MANIFEST" --manifest-sha256 "$COMPLETED_MANIFEST_SHA256" \
  --output "$NEW_REMOTE_ONLY_WHOLE_ARCHIVE"
```

Only after ordered parts and reconstructed whole size/SHA pass may the original tar/bundle verifier read that reconstructed whole. For remote-only WIP, make a new summary copy pointing `path` to the reconstructed archive while preserving the successful original whole/manifest hashes and fixed target; use a new empty WIP destination and new report. Do not let the local whole archive or nine old input archives mask a remote transport defect.

Root may change backup defaults **only after** actual construction, isolated full+single Git restore, standalone WIP restore, separate old-byte audit, remote raw verification, parts-only reassembly and independent recovery, and accurate final receipt all pass. Preserve prior backups and failure remnants. No sharing changes, publication, GitHub push, desktop awakening, M6/M7, literary acceptance, or restoration-of-running-processes claim.

## Bounded synthetic rerun

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  [historical staging path omitted] \
  --dest [historical staging path omitted]
```

New fixture destination must not exist; do not remove old fixtures. Synthetic/preparation PASS is not actual twentieth backup completion. The independent audit must use its own separate fixtures and actual own identity, not inherit this preparation's execution claim.
