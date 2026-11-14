# Qingshui source-bound preflight — candidate only

Result: ten focused boundary tests passed. The actual old SU1092 candidate is
rejected at segment 44 / `SU-001092-P0044` (two spaced-name occurrences); the
producer's frozen r2 passes. No automatic translation changes are performed.

## Exact candidate

- `install_frozen_m5_batch.py`: **8873 bytes**.
- SHA256: `0054C4A368F15C437D74B1A6700B744BB66D06EA11D876AE527D7AB529FB1832`.
- Pinned original `[historical staging path omitted]`: 8037 bytes,
  SHA256 `58557DEFE4BCE4C53C6E56CFE54AE122FE1D6322A15FAA2078A46712231C1D2F`.
- `candidate.diff` contains only the added function and its two calls.
- This directory is an uninstalled technical candidate, not literary approval.

## Rule and limits

Only body `segments` are examined. Reject when a segment's own mapped
`zh_critical` contains `清水` and that same segment's English matches
`\bQing\s+Shui\b` case-insensitively. The diagnostic returns the issue to the
original producer; it never edits English. `Qingshui` passes. Ordinary
`清水` rendered as `clear water` passes. Paragraphs outside the segment, other
segments, notes, titles, arbitrary fields, separate Qing/Shui words, word
substrings and other names do not trigger this rule. No Yan Leizi rule exists.
Existing source-alignment validation remains responsible for complete mappings.

This guard recognizes the specified regression signature; it is not a general
person-name classifier, a requirement to name all clear water Qingshui, or a
new literary/nomenclature judgment. Existing original `current-decisions.md`
line 31 (NOM-000744) and the current `ENT-0309` Qingshui row were read; no
spaced-name exception was found within those inspected inputs. No whole-book
exception search, English scan, literary re-review or old full test suite ran.

## Verification performed

`test_qingshui_preflight.py` extracts and executes only the new function's AST;
the installer top-level body is never imported or executed. Ten test methods
cover exact and multi-paragraph same-segment rejection, case/whitespace,
punctuation/possessives, the joined root, ordinary clear water, absent or
unmapped source roots, cross-segment isolation, non-body fields, substrings,
separate words and unrelated names. Outcomes also preserve input objects.

AST checks confirm that the five old guards, `verify()` and the atomic replace
call are unchanged. Removing exactly one new function and two calls yields an
AST identical to the pinned original. Both existing replacement/new branches
call the new function immediately after the prior Tianyunzi guard. The
candidate compiles without executing installation.

For real evidence, only SU1092's 47 generated paragraph records and its single
unit manifest record were selected from the existing history JSONL files;
no corpus rebuild was called. Source P0044's `zh_critical` hashes to
`46CAA98A8EB0E9741EFB304C8B70A3B37A504ECD787E00F8E9101AE432CBE4CF`,
matching its record. Source-unit SHA is
`1DCFD3DC9BF281A0CC68E415FD419B06908D46890C5E887792B520790CC5832D`.
The supplied full-file history pin was not rehashed; the selected paragraph
hash was independently computed.

Old payload: 17509 bytes,
`DFC372095ECB0084882F617CA68E77D5F46E173397BBC1033210ACD105739FAD`.
r2 payload: 17507 bytes,
`7666C7674C78FD86888FEE2953DC355E864A03D9C199A5C82BB78584B280E352`.
Both identities, 47/47 source mapping, the two old spans, r2's exact two-span
producer change, old rejection and r2 acceptance were mechanically checked.

Formal root tool, translations, Git and registry were not modified by this
work. Candidate checks do not install anything or replace independent
literary acceptance. The pinned-original check intentionally fails if the
formal wrapper changes; do not blindly install this candidate over new work.

## Repeat focused verification

```sh
python [historical staging path omitted] \
  --root . \
  --payload-dir [historical staging path omitted]
```

Captured output: `test-results.txt`. No new platform, service, permanent
registry or helper task was created.
