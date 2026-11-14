# Exact r2 metadata/path correction — narrow candidate, audit still required

The prior tool incorrectly used its technical author's ID as the actual preparer. This candidate corrects that attribution for root's real preparation; it does not claim the helper performed root's preparation or the volume producer's reading.

New files only: `preview_v10_m5_inputs_r2.py`, `install_v10_m5_producer_r2.py`, `verify_v10_metadata_r2.py`. All prior tools, manifests and evidence remain unchanged.

## Exact correction

The only accepted predecessor is the existing formal r1:

- `data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest.json`
-1279667 B / `A49295D30904DEB3A31EF13DF38403600114101ABB314F6EEBDB70212C993206`
- Actual original preparation time remains `2026-11-01T06:20:05.299889+00:00`.
- Subject remains `BF0C82348FEE9ED45BF1585C8CFC7B2977234EB5E085E9D723D59931160B22CA`.

Only the exact same-domain `volume-input-manifest-r2.json` is accepted. The only four parsed field differences are:

```text
prepared_by: /root
mechanical_preparer_task_id: /root
technical_tool_author_task_id: /root/prepare_v10_package_layout
proposed_domain_path: data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest-r2.json
```

All other field values, including original time, source-order subject, inputs, complete current JSON identities, scope, summary, responsibility and conditions, must equal the SHA-locked r1. Exact parsed JSON type checks also reject bool/int substitutions. No wildcard path, arbitrary revision, force mode, old-file overwrite or native bypass is introduced.

The metadata conversion itself creates no new QA/reading fact. Future root execution still runs the inherited native current-state validation before conversion, and native installer comparison/reception/atomic rollback remain unchanged. The newly observed validation timestamp is deliberately not substituted for the actual original preparation time. The r2 installer additionally validates the whole exact metadata successor, not just the old substantive-key subset; r1 remains a locked input during verification.

## Narrow checks

**48 narrow cases passed**, recorded in `R2-narrow-tests.json`. They cover exact positive r2 inheritance, four allowed fields, preserved time/subject, missing/extra/type/substantive field changes, fixed-path negatives, stale r1, frozen arguments, matching caller SHA with wrong content, exact sibling-code lock and old formal/code/evidence preservation. In-memory metadata fixtures only; no actual r2 manifest was generated or written.

AST comparison independently within this narrow harness confirms:

- Existing preview source/notes/native scoped QA/subject functions are unchanged. `content_candidate` adds only exact r2 conversion after native work.
- Existing installer execution/receipt/assembler/atomic verification/rollback logic and frozen dossier are unchanged. Frozen-manifest comparison adds only the exact r2 assertion; summary tooling_author_task_id now correctly reads the separate technical-tool-author constant while actual_executor_task_id_declared remains unchanged.

**Not run:** actual prepare/r2 generation; actual installer/default preflight; current native QA/233 rerun; literary review; receipt allocation/assembly/registration; formal write/install; Git/upload. Separate original independent auditor must narrowly review these exact new code bytes before actual use.

## Root commands after narrow independent audit

```sh
C=[historical staging path omitted]
REPO=.
python -B "$C/verify_v10_metadata_r2.py" --repo "$REPO"
MANIFEST=data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest-r2.json
DOSSIER=data/editorial/m5/local-20261031/v10-1596-1603/volume-producer-dossier.md
P=/root/resume_1307_1314_drafts
python -B "$C/preview_v10_m5_inputs_r2.py" --repo "$REPO" \
  --prepare-manifest --producer-task-id "$P" --input-manifest-path "$MANIFEST" \
  --output "$C/R2-volume-input-manifest.json"
# Root alone places the exact r2 at the new domain; never overwrite r1.
# Real P freezes exact r2 hash/domain and its actual confirmation timestamp.
python -B "$C/install_v10_m5_producer_r2.py" --repo "$REPO" \
  --producer-task-id "$P" --input-manifest-path "$MANIFEST" --input-sha256 "$R2_SHA" \
  --dossier-path "$DOSSIER" --dossier-sha256 "$DOSSIER_SHA" \
  --confirmed-at "$ACTUAL_P_UTC" --receipt-id "$ROOT_UNUSED_RECEIPT"
# Above is default preflight only. Only root may add after success:
#   --executor-task-id /root --execute
```

The real dossier input_sha256/domain and subsequent native receipt input_sha256 must bind r2, not r1. The source-order subject and original chapter responsibilities remain unchanged. No test timestamp, fake receipt or helper reading is eligible for that freeze.

## Independent-audit summary correction

Before any formal freeze/use, the original independent auditor found the summary still used the preparer constant for tooling author. Root authorized changing only that value to `q.TECHNICAL_TOOL_AUTHOR_TASK_ID`. The new narrow output assertion yields tool author `/root/prepare_v10_package_layout` and declared executor `/root` separately. Exact installer before/after SHA/bytes are recorded in `R2-summary-author-correction.json`; prior r2 identities are retained in `R2-code-artifact-identities-before-summary-correction.json`. No formal or old-final bytes changed.
