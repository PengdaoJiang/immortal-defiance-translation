# TR-V11 exact technical input candidate — not a volume production signature

Only this workspace directory is new. No repository file, literary dossier, receipt, package state or Git was written. The actual selected native QA completed on 181 formal V11 drafts, 9999/9999 source paragraphs and 181 required chapter titles, with no errors or warnings. The final `check` and later intake recheck exact identities/native subject only; they inherit that QA rather than rerun the same181-unit QA. No old-unit QA, historical build or M1–M4/M6/M7 work ran.

## Exact proposed formal destination and current candidate

- Candidate: `volume-input-manifest.json` in this directory;1400315 B / `8B6BBEAD11335087EAE823B44825984B18AAD30F8CECF354EFB791ED69A17339`.
- Native M5 subject: `0D7853B5EA3219582FD9BFF53EFC233FE10D390F88A68A6D5527E0A09A3D1E45`.
- Proposed root-only formal destination: `data/editorial/m5/local-20261102/v11-1780-1784/volume-input-manifest.json`.
- Later real producer dossier destination: same directory, `volume-producer-dossier.md`. Neither file has been placed there by this task.
- `native-v11-qa.json` is the exact native scoped report; it grants no production authorization or acceptance.
- `v11_package.py` is a small adapter over the existing native scope/subject/unit validator, selected receipt validator, receipt assembler and atomic file-set replacement. It imports current repository native code directly; it does not clone V10's helper/script tree.
- `technical-checks.json` records11 bounded identity/transaction checks. Actual V11 intake preflight and formal execution have NOT run: no real V11 volume-P dossier/freeze/receipt exists here to receive.

## Actual responsibility, not dispatch inference

Mechanical preparation was really performed by `/root/inspect_v11_completion_route`, not `/root`, the V10 tool author, or a volume literary producer. `volume_producer_task_id` remains null. The original authors come from the unique actual owner declaration in each of125 currently referenced primary production originals, not from neighboring chapters or job assignment:

|Actual original author|Units|Source paragraphs|
|---|---:|---:|
|`/root/resume_1315_1322_drafts`|64|3600|
|`/root/resume_1331_1338_drafts`|69|3783|
|`/root/resume_1307_1314_drafts`|48|2616|

The manifest's per-unit original notes strings, all primary/successor paths, unit byte hashes, source-unit hashes,9999 source paragraph IDs and source-order native subject are exact. No wholesale transfer of authorship or new full-chapter reading is claimed.

## What the real volume producer needs — not a new whole-book assignment

Root selects one real task to own the NEW volume-level combination. Supply the concise current scope181/9999, actual current English/source material necessary for that combination, this exact manifest identity/subject, and the original production/conditions relevant to its real scope. The1.4 MB mechanical manifest is an exact index, not mandatory prose to read line by line. The producer must not claim fresh181-chapter bilingual/self-check work merely because native QA passed; valid original full-unit work is inherited with its actual owners.

Use the primary notes and their real current local P/C/A references for the actual interfaces the producer evaluates; the technical reference map does not select a literary verdict. In particular preserve these explicit later explanations instead of silently consuming earlier contradictory production summaries:

-1623P9/P53,1626P6,1627P5: `data/editorial/m5/local-20261101/v11-1620-1627/production-emptiness-successor-01.md` (existing Emptiness family; four paragraphs/five spans).
-1672P47,1674P33/P49,1675P5: `data/editorial/m5/local-20261101/v11-1668-1675/production-abode-world-successor.md` (Abode World; four name spans).
-1703P43: `data/editorial/m5/local-20261101/v11-1700-1707/production-SU1703-R2.md` (Qingshui; one name span).
-1756P9/P10/P18,1757P20/P35/P59,1759P5/P45: `data/editorial/m5/local-20261102/v11-1756-1763/production-current-roots-01.md` (existing supernatural power/Xiangang Continent roots; eight spans).
-1770P51: `data/editorial/m5/local-20261102/v11-1764-1771/production-SU-001770-P51-successor.md` takes precedence over its retained old explanation for the declared joint/narrative-ground correction.
-The whole actual latest production originals for1772–1779 and1780–1784 retain their real final appendices and exact local successor C/A paths. Earlier held states remain historical, not current gates; do not erase them or declare them once-ready retroactively.

The producer's FIRST actual volume delivery must personally state what new continuous-combination judgment/readings it really performed, how applicable disagreements/limits and current successors are disposed of, and which unchanged authors' work it inherits. It must confirm this exact manifest/hash, native subject, actual final dossier bytes and formal target, with the actual real task ID and confirmation time. A mechanical file/hash list, dispatch, native pass or candidate placement is not that personal literary signature. Do not create a new independent whole-volume M6 review or a fictional first confirmation.

## Reference-map limits / no new historical prerequisite

The manifest contains1306 unique cited-domain file bindings and1701 literal-reference navigation edges, not copies of their contents. References can include rejected/historical versions; only the substantive production explanation determines which verdict is effective. Relative unique-name resolution is bounded to that note's own actual batch and is labeled navigation-only, not semantic or role inference. Ambiguous/shorthand prose is not guessed into an active dependency.

Thirteen explicitly named originals are nonphysical at the current path; their production notes identify historical Git/reading-wrapper use. They are recorded transparently under `nonphysical_cited_originals`, not restored or treated as a new requirement to reopen upstream. When actually needed use the already explicit current `.reading.json`/pinned native reader and retained domain originals. No global hash search, path fallback or historical clone was performed. This technical pass does not certify every possible literary issue absent; the remaining required volume-level judgment/signature is real work, not a new approval gate.

## Commands

```sh
C=[historical staging path omitted]
REPO=.
# Exact identity/subject drift check only; no repeat181-unit QA or repository write:
python -B "$C/v11_package.py" --repo "$REPO" check \
  --manifest "$C/volume-input-manifest.json"
```

Only after root places the exact manifest, receives the real producer's actual signed/frozen dossier, and separately allocates an unused receipt ID:

```sh
MANIFEST=data/editorial/m5/local-20261102/v11-1780-1784/volume-input-manifest.json
DOSSIER=data/editorial/m5/local-20261102/v11-1780-1784/volume-producer-dossier.md
python -B "$C/v11_package.py" --repo "$REPO" intake \
  --manifest "$C/volume-input-manifest.json" \
  --producer-task-id "$ACTUAL_VOLUME_P" \
  --input-manifest-path "$MANIFEST" \
  --input-sha256 8B6BBEAD11335087EAE823B44825984B18AAD30F8CECF354EFB791ED69A17339 \
  --dossier-path "$DOSSIER" --dossier-sha256 "$ACTUAL_DOSSIER_SHA" \
  --confirmed-at "$ACTUAL_P_UTC_SECONDS" --receipt-id "$ROOT_UNUSED_RECEIPT"
```

No real P/hash/time/receipt value is fabricated here. Intake without`--execute` is preflight only. After actual successful preflight, only the real root may add `--executor-task-id /root --execute`. The only formal payloads are registry+control; existing registry prefix, other package rows, all M6 and V11 prose remain unchanged. The native replacement has verification/rollback. Successful reception would produce12/14 M5 packages, not M5 PROJECT acceptance. Review/adjudication IDs remain null; M6/M7 stay inactive.
