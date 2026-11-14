# Narrow candidate-note assembly audit — SU1588–1595

Auditor: `/root/audit_candidate_note_assembly`; 2026-10-31 UTC.
Technical reading, extraction and exact mapping only. No literary disposition,
P/C/A acceptance change, formal-script modification, or installation condition.
SU1595 was not gated by this audit.

## Result

- The actual input has four mandatory strings under nested ordinal keys
  (`1589`/`1591`) and four under flat paragraph IDs. Current `assemble.py`
  **2372ECC56D780C7BC7E5F39DF8A2962798669EE5112DBA8A7E6E4D78815215A4**
  uses the candidate-only normalizer to retain all eight exactly.
- Independently extracted all **17** scoped carrier objects from their own
  authoritative frozen P sections, checked each payload's declared length/hash,
  and matched the current candidate's source ID, target ID, complete English and
  note state. All **8 mandatory whole notes** and **9 explicit-null decisions**
  are exact. Local P copies equal the authoritative domain originals.
- r2 adds only `notes` at **1589P9/P10/P16 and 1591P27**. All English across
  those **118 paragraphs**, and every other parsed JSON field, are unchanged.
  Both r2 byte hashes match the producer's declared versions:
  - 1589: 19312 B / `531E1CCCD77360207845BBB2279E8736564A1B715DB954A44D8A3122570384A4`
  - 1591: 19786 B / `DFDC9FCFB5851C0373961029D36EC6A3912C68623A1E58B1E5595B7C1D79CF95`
- Executed copied assembler code only against virtual scratch paths, with all
  candidate writes disabled and captured in memory: all eight current candidate
  JSONs reproduce byte-for-byte. Owner candidates were never written.

## Concrete finding and settled repair

Old checker **268D801F26DEE5947F8C50E8A9DC612BADBB66FF70C80A98411489691901BA87**
accepted P9 with P16's note, or P16's English, because each payload/hash occurred
somewhere in the same multi-object P. Both witnesses were independently reproduced
and reported. Initial completion was withheld when the code changed.

Settled checker **A945D580D6AC68ADA56C1854FAD5FE0FD073E0A6738F206DBB129E3A780DD3EA**
binds the source anchor/hash/line/text to its own P section and compares exact
fields. Independent retest rejects both swaps and agrees with the independent
extractor on all 17 real objects. No further narrow flaw was found in this scope.

## Tests and limits

The scratch audit records 218 successful assertion events: 26 positive and 192
expected rejections. These include every mandatory anchor's missing, empty,
whitespace-only, null, mismatched and trailing-byte note; every explicit-null
carrier gaining a note field; flat/nested conflicts in both orders; exact-byte
preservation; source/target/source-lock mismatches; and both historical swaps.
The settled producer 31-case script was also rerun with report writes intercepted;
its report reproduced exactly. All 49 pinned input hashes and mtimes were
unchanged before and after the final run.

Native segment `notes` is an optional string: absence and an empty string are
type-valid; JSON null is not. The current P's *explicit-null editorial decision*
maps to absence, not to an empty-string/null field. No signed note payload was
trimmed, normalized or reinterpreted. Native structure QA is not verification of
mandatory literary notes. This fixed-scope technical test is not a new acceptance
framework, literary review, or full historical revalidation.

## Necessary audit files only

Retain `AUDIT.md`, `audit.py`, `audit-results.json`, `input-manifest.json`, and
`legacy-checker-268D801F.py`. Do **not** include `snapshot/`, expanded local logs,
or copied P/fixture trees. The script reads the already retained owner/domain
inputs listed by hash and mtime in `input-manifest.json`; it writes only audit
outputs in its own directory. Optional positional arguments select owner and
repository directories for relocation. Re-running requires the same pinned
inputs (including observed mtimes), not arbitrary later candidate versions.
