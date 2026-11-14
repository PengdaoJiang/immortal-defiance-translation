# V07 narrow M5 package preparation — UNFROZEN

Root-confirmed producer `/root/complete_su220_draft`; exact domain:
- `data/editorial/m5/local-20261029/v07-860-867/volume-input-manifest.json`
- `data/editorial/m5/local-20261029/v07-860-867/volume-producer-dossier.md`

Existing V06 reuse sources:
- `[historical staging path omitted]`
- `[historical staging path omitted]`

External candidates here are narrow V07 parameter bindings of those tools, not a new pipeline. They retain native `validate_translation_units`, `translation_work_package_subject_sha256`, `assemble_task_receipts`, selected receipt validation and `_atomic_replace_file_set`. No old-volume unit QA, old-stage rerun, literary full-volume reread, Git or upload. Intake preserves seven existing producer receipt/manifest/dossier bindings and every other package/M6 row. Its exact final manifest SHA is supplied only from the real later P/root freeze; subject is read from that SHA-bound manifest and compared with the existing native recomputation and P dossier. No receipt identity is assigned here.

## Actual checks performed

Syntax and import/CLI help checked; inventory-only command run. No prepare-manifest, intake main/preflight, assembler, execute, formal write or ID allocation run. Inventory at preparation: 222 files marked draft /12631 source paragraphs; missing SU851,866,867,869–874 (9). This is not QA or completion. Full denominator231/13152;229 source headings;SU749/750 have no source title.29 existing production-note edges. Known whole-unit original-author partition (not a completion claim): P22056/3280; P22856/3108; P21956/3218; P27063/3546. P220 direct56/3280, inherited175/9872.

## Minimal commands

```sh
REPO=.
C=[historical staging path omitted]
M=data/editorial/m5/local-20261029/v07-860-867/volume-input-manifest.json
D=data/editorial/m5/local-20261029/v07-860-867/volume-producer-dossier.md

# Inventory only, safe before all files exist; no completion/QA claim.
python -B "$C/preview_v07_m5_inputs.py" --repo "$REPO" --output "$C/inventory-unfrozen.json"

# ONLY once all231 formal drafts and final cumulative notes are ready:
python -B "$C/preview_v07_m5_inputs.py" --repo "$REPO" \
  --prepare-manifest --producer-task-id /root/complete_su220_draft \
  --input-manifest-path "$M" --output "$C/volume-input-manifest.json"
```

The second command refuses missing formal units, applies native scoped source/schema/ordered-coverage/title/status QA, and emits an external candidate only. Root uses the existing formal placement route for unchanged manifest bytes, then the actual P consumes the exact completed combination and freezes its own substantive dossier. Root alone installs unchanged dossier bytes. Original authors remain responsible for their own prose; P220 must not inherit V06 reading declarations or claim to have newly read other authors' entire English/Chinese prose. Preserve real bounded new reading, original cumulative notes, usage conditions, notes and unresolved limits; no technical claim substitutes for literary responsibility.

Actual P dossier required scalar fields (one exact declaration each):

```text
task_id: /root/complete_su220_draft
role: producer
stage: M5
scope_id: TR-V07
input_sha256: <actual final manifest uppercase64HEX>
subject_sha256: <actual manifest native M5 subject uppercase64HEX>
formal_target: data/editorial/m5/local-20261029/v07-860-867/volume-producer-dossier.md
confirmed_at_utc: <actual P freeze YYYY-MM-DDTHH:MM:SSZ>
```

P also returns exact dossier bytes/SHA and confirms complete draft scope, true direct/inherited responsibility and absence of identified remaining delivery blockers; this is not accepted/approved, M6 or whole-book M5 acceptance. Root allocates the unused receipt ID only at the final safe point. Before real preflight, root obtains the normal independent technical narrow check of the candidate/intake and real bound output (not whole-volume literary re-review).

```sh
# ONLY with real finalized facts above; variables are intentionally not assigned here.
python -B "$C/install_v07_m5_producer.py" --repo "$REPO" \
  --producer-task-id /root/complete_su220_draft \
  --input-manifest-path "$M" --input-sha256 "${REAL_MANIFEST_SHA256:?}" \
  --dossier-path "$D" --dossier-sha256 "${REAL_DOSSIER_SHA256:?}" \
  --confirmed-at "${REAL_P_FREEZE_UTC:?}" \
  --receipt-id "${ROOT_UNUSED_RECEIPT_ID:?}"
```

Default is read-only formal-state preflight; native receipt assembly touches a temporary registry only. After successful real preflight and normal independent technical check, root alone may rerun the same command with explicit `--execute`; existing atomic verification/rollback replaces only registry+package control. Successful registration would be8/14 produced, not M5 accepted or M6. No new ID, future freeze/hash, receipt or completed scope is supplied by this preparation.

Remaining: last formal drafts/final notes, root's actual generated manifest placement, original P's substantive confirmation/freeze, independent technical narrow check, root's real preflight/ID/transaction. Preparation does not monitor those literary tasks.
