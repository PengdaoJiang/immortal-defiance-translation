# Standalone23 recovery — preparation only

**39/39 small synthetic cases + 4 production-policy metadata cases + 5 tiny preflight-gate AST cases PASS. Nine exact whole-input locks, ordered actual lineage, 12,069 old member instances/byte versions, 47 historical same-path destinations (zero collisions), 126 inherited exact Git references and all 10,680 latest-observed current paths PASS metadata preflight. No actual standalone23 backup, large archive, full restore, upload, remote proof, deletion or default switch was performed.** Independent technical audit is still required; this preparation does not supply its own independent verdict.

## Blocker and honest boundary

`CAPACITY-current-20261101-1035.json`: free **2,439,069,696 B**, while two new empty bares plus two new pure WIP expansions need at least **2,714,528,598 B** of inherited payload alone, excluding new cumulative packs, manifests and allocation overhead. If later authorized cleanup removes old test trees, the capacity helper uses the exact locked historical measurement only as a planning budget, never as a restore input or cleanup authorization. The four retained standalone22 test trees total **2,888,630,272 B** allocated. Conservative planning budget (prior measured restores + five estimated archive/transport/raw-verification copies + 256 MiB reserve) is **3,618,919,898 B**, short **1,179,850,202 B** at observation. Planning estimates are not exact future output bounds. Refresh before execution and after actual sizes are established. **Actual execution remains pending for capacity and independent audit.** Root subsequently reported user approval for one verified cleanup round. Root alone audits/deletes eligible exact paths; no deletion was performed here. Capacity is still pending until an actual post-cleanup gate passes; do not weaken isolation or delete unique proof to fit.

Observed Git HEAD **`67cc213da578c41b1b8d91717cf426f8499423e3`**, tree **`0258ea0416cdbf8776f3e649b1c5a24b005402bd`**, is read-only provenance, **not a root-fixed execution checkpoint**. `ROOT-EXECUTION-BOUNDARY.pending.json` has null target/tree/counts. Root must later create the exact fixed-boundary file described below; never infer it from an old backup or silently substitute current HEAD.

## Exact inputs and scope

`inputs-twentysecond-plus-eight.json` is exactly standalone22 + **eight** post22 deltas, in order **0701/0721/0744/0825/0847/0909/0923/0952** on 20261101. Input count is exactly nine; eight or ten are rejected. No ninth increment is allowed.

Standalone22 whole: `backups/immortal-defiance-wip-consolidated-twentysecond-9c092b8f-20261101-064600.tar.gz`, **59,845,713 B**, SHA256 `96ced984ada1e8c08ac9ed02cde208ba523e6af408e016f98e60f5b4a331b0c4`. Its completed manifest `.complete.transport.json`: **2,192 B**, SHA256 `0e827a114f8f9cbad770bef4bb2c1698cdb264d3febb3565f50532c2fd79e0d4`, logical Drive ID **`private-drive-7c3557839857a3df28`**, not a part ID. Each delta's exact bytes/hash/Drive identity is locked in the input JSON and its root receipt. Whole archives were streamed/rehashed read-only here; payload member rehashing and remote statements are inherited from root's actual verified receipts, not newly claimed by the metadata checker.

**Only `[historical staging path omitted]` supplies runtime `selected_files` and `stable_read`. Never replace or overwrite it.** The immutable reference here was copied from the then-live tool: **71,873 B / SHA256 `aca45c56440ab7606d2f67aa88c51603351edd2bf532b9e4868facfe3c75c980`**, preserving its standalone22 defaults. It is an archive reference, never a deployment source. Root subsequently added exact evidence to the live collector; the latest `CHECK-live-additions-20261101-1034.json` confirms this captured scope remains a subset and every function stays unchanged. The snapshot diff compares predecessor22 reference to this exact captured current reference, not a later live edit. All live functions remain AST-identical to predecessor21/22 and this copy; old roots/files remain subsets, with only the already proved historical1619 address correction inherited.

The predecessor's formerly nonexistent workspace `review-1619-artifacts` now holds new C2 under the distinct live `review-1619-p2` key. The original key still points to repo `review-1619-artifacts/C.md`; the checker locks root22's exact historical correction proof, requires both current roots, and checks inherited C.md bytes. It neither drops a root nor makes a new correction.

`SOURCE-PROVENANCE.json`, `SOURCE-DELTA-CHECK.json`, `DIFF-vs-twentysecond.patch` and `SHA256SUMS.json` expose exact candidate/source locks. Core changes are round/path bindings, exact nine-input gate and eight-delta description only. Historical-byte preservation, thin-pack construction, content/history/LFS/fsck/isolation and pure-recovery logic remain unchanged. Transport and separate old-input auditor are byte-identical to predecessor22. Checker bindings, explicit pending/fixed boundary and inherited historical scope-proof handling are separately disclosed; capacity checker is new, read-only and fail-closed when requested.

`ROOT-ALLOWLIST.json` proposes **exact compact evidence only**. Root reviews it and the real separate audit before adding approved exact files to the then-current live collector. Never scan the preparation, fixtures, audit or cache tree. Only the seven exact runtime sources are added by the existing consolidator source list. Fixture forests are excluded; only their compact REPORT may be proposed. Every prior selected root/file, old archive and historical Git reference remains retained.

## Small bounded checks — safe now

```sh
W=[historical staging path omitted]
P="$W/twenty-third-backup-prep"
export PYTHONDONTWRITEBYTECODE=1
# Choose NEW report/fixture names; never overwrite prior evidence.
python "$P/test_candidates.py" --small-fixtures --dest "$P/synthetic-tests-NEW-UNIQUE"
python "$P/test_preflight_gates.py" --report "$P/PREFLIGHT-GATE-NEW-UNIQUE.json"
python "$P/check_bindings_and_scope.py" --report "$P/CHECK-NEW-UNIQUE.json"
python "$P/check_capacity.py" --report "$P/CAPACITY-NEW-UNIQUE.json" --require-pass
```

Capacity failure exit3 is expected while blocked. Synthetic transport payload tests use test-process-only32KiB/16KiB limits, restored afterward; production helper remains32MiB/16MiB. Four metadata-only cases cover32MiB−1/exactly32MiB/+1 and reject unsplit exact32MiB. No actual32MiB payload was generated. Nine tiny authoritative archives exercise nine versions at one path, omission detection by separate authority, exact historical commit/path reads including deletion at TARGET, and pure WIP restoration with old archive paths unavailable. Full original-baseline/LFS/canonical-content restoration has **not** been run here.

## Root-only actual local execution — NOT RUN, blocked until capacity/audit resolved

Require fresh sufficient capacity, actual separate technical audit, root-reviewed exact additions to live collector, then fresh collector SHA; use new never-used stamp/paths, no `python -O`, and hold selected HEAD through capture. Per-file stable reads plus terminal inventory are not a globally atomic snapshot; changed/newer work needs later capture, not a fabricated checkpoint.

Root copies the pending JSON into a **new** `ROOT-EXECUTION-BOUNDARY.json` preserving receipt locks, sets `state` exactly `ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY`, and sets accurate target/tree/drafts/paragraphs/produced. Root fixes five matching environment variables explicitly; no automatic HEAD substitution. Add that exact file and exact new check report to allowlist only after review, then refreeze live collector SHA if amended.

```sh
set -euo pipefail
W=[historical staging path omitted]; P="$W/twenty-third-backup-prep"; B="$W/backups"
export PYTHONDONTWRITEBYTECODE=1
: "${STAMP:?root chooses NEW YYYYMMDD-HHMMSS}"
: "${TARGET:?root-confirmed exact40-hex commit}"
: "${TREE:?root-confirmed exact40-hex tree}"
: "${DRAFTS:?root-confirmed formal draft count}"
: "${PARAGRAPHS:?root-confirmed pinned-index paragraph count}"
: "${PRODUCED:?root-confirmed produced-package count}"
: "${SNAPSHOT_SHA256:?fresh frozen actual collector SHA after exact additions}"
test "$(git -C "$W/immortal-defiance-translation" rev-parse HEAD)" = "$TARGET"
test "$(git -C "$W/immortal-defiance-translation" rev-parse "$TARGET^{tree}")" = "$TREE"
test "$(sha256sum [historical staging path omitted] | cut -d' ' -f1)" = "$SNAPSHOT_SHA256"
python "$P/check_bindings_and_scope.py" --report "$P/CHECK-root-$STAMP.json" \
 --target "$TARGET" --tree "$TREE" --drafts "$DRAFTS" --paragraphs "$PARAGRAPHS" --produced "$PRODUCED"
python "$P/check_capacity.py" --report "$P/CAPACITY-root-$STAMP.json" --require-pass
# STOP on either failure; do not proceed by bypassing checks.
python "$P/build_m5_cumulative_twentythird_20261101.py" --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_twentythird_20261101.py" --inputs-json "$P/inputs-twentysecond-plus-eight.json" \
 --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"
CUM="$B/immortal-defiance-cumulative-e237f01b-twentythird-$STAMP.bundle"
SUM="$B/WIP-consolidation-twentythird-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-twentythird-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-twentythird-$STAMP.git"
WIP_RESTORE="$W/independent-twentythird-wip-$STAMP"
python "$P/verify-cumulative-twentythird-20261101.py" --target "$TARGET" --tree "$TREE" \
 --drafts "$DRAFTS" --paragraphs "$PARAGRAPHS" --produced "$PRODUCED" \
 --increment "$CUM" --dest "$GIT_RESTORE" --report "$B/VERIFY-cumulative-twentythird-$STAMP.json"
python "$P/verify_consolidated_wip_twentythird_20261101.py" --summary "$SUM" \
 --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" --report "$B/VERIFY-wip-twentythird-$STAMP.json"
python "$P/audit_wip_input_preservation.py" --summary "$SUM" --inputs-json "$P/inputs-twentysecond-plus-eight.json" \
 --report "$B/AUDIT-wip-old-byte-preservation-twentythird-$STAMP.json"
for ARCHIVE in "$CUM" "$WIP"; do
 python "$P/archive_transport.py" prepare --archive "$ARCHIVE" --manifest "$ARCHIVE.transport.json"
 MH=$(sha256sum "$ARCHIVE.transport.json" | cut -d' ' -f1)
 python "$P/archive_transport.py" verify --manifest "$ARCHIVE.transport.json" --manifest-sha256 "$MH"
done
```

Use a fail-fast shell (`set -euo pipefail`) for the actual command sequence. A passing initial planning gate does not replace checking exact resulting archive/transport/restore size growth and remaining capacity. Do not delete failed remnants or any old proof without separate authorization.

Original baseline remains **`e237f01bb8ce60911514b29dbae5487f9e495177`** at unchanged verified `[historical staging path omitted]` paths: `immortal-defiance-e237f01b.bundle` SHA256 **`50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe`**, `immortal-defiance-lfs.tar.gz` SHA256 **`22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b`**. Do not duplicate these large originals. Cumulative is TARGET minus that original complete baseline only. First new empty bare uses original full + exactly one new cumulative. No active repo objects, hardlinks, alternates, shallow history, old cumulative or small Git increments. Content/history/LFS/fsck/isolation remain mandatory.

Pure WIP recovery uses only new WIP + successful new independent bare, `required_wip_base=None`, `required_wip_deltas=[]` and zero externally read old WIP archives. The separate preservation audit must read all nine authoritative inputs and prove all their member byte versions survived; those inputs are not fallback restore dependencies. Historical Git commit/path/blob/size/hash refs stay exact, never rewritten to TARGET.

## Root-only remote transport and second independent recovery — NOT RUN

Private Drive folder remains **`private-drive-e1183a6a53f816037b`**, sharing unchanged. Every archive **>=33,554,432 B**, including exactly32MiB, uses ordered **16,777,216 B** binary parts and a logical completed manifest; retain the original whole. Apply to cumulative too if it crosses threshold. Never truncate history to fit.

Upload each actual transport file, raw-download/size/hash/byte-compare every returned remote binary before writing completed manifest with its **actual** part/file Drive IDs. Upload and raw-verify completed manifest; record its actual logical ID separately from parts. Inspect uncertain upload outcomes before retrying. Draft local manifest is not remote proof.

Start new download-only directory with just downloaded completed manifest + declared ordered parts (or downloaded single small file); do not place local original whole there. For each archive:

```sh
python "$P/archive_transport.py" assemble --manifest "$REMOTE_COMPLETED_MANIFEST" \
 --manifest-sha256 "$COMPLETED_MANIFEST_SHA256" --output "$NEW_REMOTE_ONLY_WHOLE_ARCHIVE"
```

Assembly verifies ordered parts and whole bytes/hash before restore. Run cumulative verifier again using reconstructed remote cumulative with **second NEW empty bare/report**. Make a new summary copy changing only `path` to reconstructed remote WIP, preserving target, whole and embedded manifest locks, then run pure WIP verifier with **second NEW WIP directory/report** and that second bare. Local original whole/old WIP inputs must not fill gaps.

Default switch is root-only **after** local and remote-only independent Git/WIP recovery, all-old-byte preservation audit, every remote raw check, actual independent technical audit and accurate final uploaded/raw-verified receipt PASS. Retain all old archives and unique evidence; root may remove only exact duplicate proof trees eligible under the user-approved one-round verified cleanup. No GitHub push, sharing changes, desktop wake, literary acceptance, M6/M7 or process-state restoration is implied.
