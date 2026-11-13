# Exact V11 rolling-after selection, read-only technical derivation

This is a selection/identity report, not a new literary decision, installation or QA result. Frozen role files and production code were not edited. No source file was read, no pipeline imported, no full-corpus verification run, and no commit made.

## Recovered exact selection

`SELECTION.json/actual_receiving_evidence` records the eight received slice plans from SU1612 through SU1784, including their exact component delta, accepted change pointers, producer/counter root and final adjudicator root identities. It also records the two early SU1604–1607 and SU1608–1611 installation documents and their precisely named complete 2- and 8-change deltas. The early delta SHA values agree with those documents; the actual early A roots match their documented SHA values 53d9e8… and 82a1c8… .

Together they select **254 distinct installed fields: 253 English fields plus one added complete paragraph note**. There are no duplicate addresses. `selected_installed_en` groups the exact 253 English selectors by immutable delta path, byte length, SHA-256 and `/changes` indices. This is a populated 11-delta selection, not an empty retention assertion.

Every one of these 254 old after-values was compared against only its exact current target field and matched byte-for-byte. For the 17 addresses also selected in final P338, the new complete object's before-value also matched the old installed after-value. No unselected target file was loaded for this check. The script performs field identity checks, not a second literary reading or general validation.

## Overlap and unchanged partition

- **236 old English values remain unselected by P338 and therefore unchanged.**
- **17 old English values have exact P338 successors.** The full old/new text, hash, old delta/index, new index and proposal reason are in `/overlap`.
- **One old added note remains unchanged**, SU1632P26, `/segments/25/notes`, 207 UTF-8 bytes, SHA-256 `324996eac5475ac3c5ecb233bd39d8c05739f06b3ad24c1818767e7da01ee04a`. Its true delta is `read-1628-1651-followup-kunxu-20261111/changes.json`, index10. Its companion EN field is among the unchanged 236 and must remain paired with this complete note. It is not the separate existing M5 note at SU1768P8 selected by P338.

The 17 old-address/new-index pairs are:

| Actual field | P338 index |
|---|---:|
|1628P15 EN|61|
|1660P32 EN|90|
|1680P6 EN|119|
|1685P4 EN|272|
|1697P9 EN|137|
|1704P33 EN|142|
|1718P41 EN|295|
|1718P45 EN|157|
|1718P48 EN|296|
|1719P56 EN|159|
|1739P19 EN|300|
|1757P20 EN|319|
|1757P25 EN|320|
|1760P16 EN|322|
|1763P3 EN|324|
|1770P18 EN|226|
|1761P14 EN|196|

These are installed rolling-after overlaps, not the different internal P-composition overlaps at 1615/1684/1764. Do not substitute the A's five-item internal `supersession` list for this 17-field rolling partition.

## What the genuine final A actually says

The actual frozen final A `volume-adjudication-restart-20261113/adjudication.md` begins:

> Accept the genuine final single P338 candidate, subject ABEFE4E4B50A2AC4503D58B1ECF35CD510F0A0C7445A8695BE820EE0F9D2469B, with 338 unique replacement fields: 337 complete English values and the one complete existing1768P8 reader-note value, across124 files. All338 objects are accepted; no additional mandatory change and no new proposal is authored here.

It also expressly states:

> The decision includes the already installed rolling V11 text as its authenticated base. Every unselected English value, title, unit.notes value, paragraph note and missing-note state remains as actually read.

And it records personal full-object responsibility for all338, including exact before/after identities, as well as the genuine current/previous naming and other literary judgments. Thus this report can mechanically connect each of the 17 exact accepted P338 objects to its exact older installed after, and connect the 236 unselected EN plus the note to the A's stated unchanged-base decision. This report does **not** author those decisions or infer approval merely from a count.

However, the frozen A does **not** contain a machine table enumerating all 17 older delta paths/indices, nor a native `retained_selection` JSON array. The existing wrapper expects that representation and currently cannot directly consume the prose plus exact accepted-object identity. A bounded representation adapter needs to pin the genuine A/P/C plus this recovered received-plan selection and prove the exact old/new mapping. If its contract requires a separately authored per-old-delta disposition instead, that is an explicit representation/evidence requirement to resolve with the real adjudicator; neither this report nor a zero-count shortcut supplies it.

## Other guarantees not replaced by this report

This selection covers actual rolling M6 deltas, not every M5 reader-note obligation. Preserve the wrapper's all-unselected-field protections, its existing-note complete replacement restriction, the SU1768P8 English/note joint and genuine A judgment, source/base identity checks, true role receipts, and the one real scoped final QA. The 1632P26 rolling note is additionally identified above so it cannot be silently omitted from joint protection.

`ROOT_IDENTITIES.json` records exact reference checks against the receiving plans and inventories the six early role roots. `derive.py` provides the bounded mechanical derivation. All artifacts are technical evidence only.
