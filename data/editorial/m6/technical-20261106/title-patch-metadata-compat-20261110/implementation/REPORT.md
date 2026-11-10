# V08 frozen title source-patch metadata compatibility

## Result and boundary

The proposed reader consumes the actual, unchanged V08 SU-000907–SU-000922 A into an in-memory plan and candidate bytes: **15 operations = 13 en + 1 complete notes field + 1 title**, covering 16 units and 908 source paragraphs. The exact producer SU-000914 P54 notes payload and SU-000912 title `after` payload remain intact.

This is **not a successful formal prepare**. No entry invocation, pipeline QA, candidate-tree construction, Git object write, installation, receipt or new literary decision was performed. Plan and payload bytes were not persisted. Formal QA calls remain **0** for this work. The former failed-prepare log was only read; its requested formal output directory remains absent.

Only this new sibling directory was written. Repository code, original P/C/A, source, formal target files, locks, Git/index and receipts were not changed. There was no commit, upload, spawned helper, peer contact, cold admission, source rebuild or cache deletion. The P/C/A root pins and all 16 formal target files were compared byte-for-byte before and after the actual-reader observation.

## Minimal implementation

`MINIMAL.patch` has two hunks in `scripts/optimized_translation/combined_adjudication.py`, replacing one line and adding six lines. The complete suggested source is `combined_adjudication.py`.

1. `_title_delta` still requires every formerly required title field. Its only admitted additional field is exactly `patch_ids`. All other unknown keys and aliases remain rejected. No title, body or source field mutation route is added.
2. When that optional field exists, `_title_operation` validates both the candidate value and the authenticated `SourceUnit.patch_ids` as exact lists of nonempty exact strings with no duplicates, then requires exact list equality, including order. A malformed or missing source metadata field fails closed when the candidate explicitly declares metadata.

Legacy title records without `patch_ids` follow the existing path unchanged, including all previous heading, source unit, base, identity, content and selection checks. No naming regex beyond the existing source patch schema's nonempty-string rule was invented. Normalized operation shape remains unchanged; the selected original title document remains pinned in plan provenance. Metadata is verified before normalization, not silently discarded on input.

## Authenticated source binding

The authoritative source metadata is the already admitted row in:

`data/source/history/source-units-8E0A7047DCB2.jsonl`

It is read through the existing externally pinned index and `scoped_source.read`, after the existing snapshot admission and source-basis checks. No alternate source or patch inference is used.

The actual source schema establishes the boundary:

- `scripts/novel_pipeline.py` lines 3114–3134 construct `SourceUnit` and assign `patch_ids=list(heading_record.patch_ids)`.
- Lines 20003–20006 serialize source units with `asdict(unit)` into source-units JSONL.
- Lines 4654–4661 build a **different evidence summary**, combining heading and body paragraph patch IDs. That summary is not the source-units row and is not used by this change.

Thus the reader binds to heading patch IDs only. It neither substitutes any paragraph's patch IDs nor collects a unit-wide union.

Exact bounded SU-000912 observation:

- Source line: 57572.
- Heading: `第926章 千丈巨魔自崩溃`.
- Heading patch IDs: `[]`, exactly matching the frozen producer title change.
- Heading anchor SHA-256: `8FB656F049A28A6D5EF478EBE0DBE6851BC4BF1AEDD471F31BED4174C18DD7E0`.
- Unit critical SHA-256: `30D86C3A46792473853E80F615601032D06E439B8A634AAAA507909DDFB036CB`.
- Single-unit selected source read: 37,202 bytes, including its paragraph range; no source JSONL whole-file scan.

## Verification

`test_title_patch_metadata.py` is a portable, entirely synthetic narrow suite. It accepts explicit `--repository` and optional `--candidate-modules`; it does not depend on this directory or an H/proposal permanent path and can be retained under the repository's existing optimized-translation tests.

**20 tests passed**, including subcases for:

- Legacy omitted metadata; explicit empty and nonempty matching heading metadata.
- Exact list and nonempty-string membership; malformed values and members; duplicates in either candidate or source; missing source metadata; exact ordered equality.
- Heading-only binding despite body patches; refusal of a heading/body union.
- Unknown-key and alias refusal; mandatory fields; existing heading/base/content/direct-source guards; no input mutation.

The unchanged reader was used for a **single synthetic negative-control test**, not a real-A replay or old-suite rerun. It rejects the explicit empty metadata case at the original exact-fields guard, as expected. `NEGATIVE_CONTROL_OUTPUT.txt` records that expected failure. No existing 39/100 or old notes/title suites were rerun.

`observe_real_a_reader.py` then consumed the exact real A once through the proposed module. Its `Snapshot.git` wrapper permits only `cat-file`, `ls-tree` and `rev-parse`; QA is guarded to fail if called. Results:

- Source-range read calls: 1; selected bytes: 622,379.
- Snapshot selected-domain-original bytes: 755,998.
- Units/paragraphs: 16 / 908.
- Operations: 13 en / 1 notes / 1 title.
- Exact complete P54 note and title payload checks: passed.
- Imported pipeline/entry/installer: none.
- QA, formal prepare, tree construction and installation: not run.

See `REAL_A_READER_OBSERVATION.json` for exact role identities, pins and the 10 hypothetical target-output identities. These identities describe in-memory bytes, not installed Git objects or formal files. No `prepare_tree`, `entry.main` or pipeline validator result is claimed.

Every project import used `python -B -X pycache_prefix=<new /tmp prefix>` after checking that the prefix did not exist. Each run used a distinct prefix. The scripts additionally check `-B`, the configured prefix, and absent/non-symlink prefix before project imports.

## Reproduction and handoff

The implementation has not been applied. The parent should obtain independent review, check the exact original source pin, and apply the approved minimal change through the existing authorized outlet. This report does not authorize or perform the parent's eventual single actual QA.

Portable synthetic invocation, with R the exact repository and D this proposal directory:

    test ! -e "$P" && test ! -L "$P"
    python -B -X pycache_prefix="$P" "$D/test_title_patch_metadata.py" --repository "$R" --candidate-modules "$D"

After installing the same test and source in their existing repository locations, omit `--candidate-modules` to use `$R/scripts/optimized_translation`.

`PINS.json` records exact input identities, source-range identity, output sizes and SHA-256 values. Important implementation pins:

- Original source: 37,567 bytes; SHA-256 `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`.
- Proposed source: 38,169 bytes; SHA-256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`.
- Fixed HEAD: `ebeb1e88a76b5088b9d53142773bc9957bde04f2`.

No unresolved technical blocker was encountered within this narrow scope. Full formal prepare and QA remain deliberately untested here.
