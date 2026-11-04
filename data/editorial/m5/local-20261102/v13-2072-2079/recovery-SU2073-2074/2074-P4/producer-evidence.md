# SU-002074 P4: keep the source note visible in the actual output

Producer: `/root/draft_unit_2074`. Date: 2026-11-04 UTC. I confirm P4 candidate SHA-256 **68BF00CEC57338CD9CCFFE77226DD2049A3F205F7889132A87E5A94DA60D2C4A**. This is a bounded output-visibility and note-placement successor to P3, not a new source interpretation or chapter rewrite. Source hold remains; independent translation C/A must decide this exact placement.

## Why a successor is needed

The parent identified that `build_expected_master_artifacts` exports each segment's `en`, not its management `notes` or an external reader-note file. I inspected the actual implementation in `scripts/novel_pipeline.py` and tested it without altering the code. P3's separate reading view carried the note, but the existing canonical output function emitted only the superscript marker. That misses the prior A's express condition that every reader delivery must carry the note, even though the P3 wording and separately supplied note were valid as a combination.

The relevant domain originals are under:

`data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/`

The base is `2074-P3/SU-002074.candidate.json`, SHA `025977330DB517DBC051232332566D43101C24DEE5E4A6F88B290E5E5AE828D6`. Its complete evidence and reader note remain preserved. I previously verified every placed P3 file against my own exact original and read `2074-A/adjudication.md`, SHA `05068B229A334A9418EAF04F2D6D3479871F4B054C79F3EE45CB25C417AD3F15`. Its A01 requires actual note delivery and explicitly does not certify an untested renderer. I accept that condition. This change seeks C/A disposition of the altered placement; it does not silently extend the earlier A to new bytes.

The original P1/P2 reasoning, C/C2 and P3 interpretation remain effective for unchanged content. Source P/C/A still retain the Chinese reading and uncertainty, forbid treating 后→吼 as established, and do not release formal source hold. No further corpus search or source adjudication was needed or performed here.

## Minimal actual change

P0001's complete P3 narrative, including **¹**, remains byte-for-byte intact. It is followed within the same `en` string by:

- a blank line;
- the explicit heading **Source note** and a newline;
- the existing complete note beginning **1. The source reads…**, without changing any word or punctuation.

The exact note remains:

**1. The source reads “似凄后,” an unclear comparison. “似凄吼” (“like a mournful howl”) is a plausible conjecture, not an established correction. This translation retains the image of ghosts weeping and the mournful quality suggested by 凄, but the second comparison could not be recovered with confidence.**

This now travels through the same actual field as the marked paragraph. The separate `reader-note.txt` remains an exact reference copy, not a runtime requirement for showing the explanation. P4's `reader-text.txt` is generated solely from its title and `en` fields: it contains the note once after P0001 and no duplicate endnote at the chapter's end.

Only three JSON pointers change from P3: `/segments/0/en`, `/segments/0/notes`, and `/notes`. The explanatory changes remove the obsolete reliance on a chapter-end sidecar. All other 53 complete segment objects are identical to P3, including the exact P0052 correction. IDs, hashes, chapter title, status and source are unchanged. The note remains editorial apparatus explicitly labeled as such, not a claim that these English explanatory sentences translate additional Chinese source prose.

## Coherence and the placement tradeoff

I read the actual output's P0001, note, and ensuing P0002–P0009 continuously after rendering. Compared with the former chapter-end arrangement, the note is encountered earlier and briefly interrupts the mounting action. That is a real reading cost, not a zero-cost packaging change. The cost is bounded: the complete opening paragraph reaches its sentence-level conclusion before the note appears; the heading identifies a short editorial aside; P0002 re-enters the scene with a clear Ancient Clan location and arriving participants. No narrative sentence, reported speech or causal chain is cut in half.

This is preferable to a dangling marker, hidden management note or silently omitted limitation. Appending the note to an unrelated later segment would expand the delta and obscure its source association. A new segment placed at chapter end but aligned back to P0001 could also break ordered alignment. The present one-paragraph association is explicit, schema-compatible and demonstrably carried by the existing output. These practical reasons do not automatically approve the reading experience: the independent C/A must examine this exact display and may require another authorized bounded solution if it finds the interruption unacceptable.

The note still preserves the actual source form, labels 似凄吼 as conjecture, and states the second comparison's loss. The natural P3 narrative does not become a reconstructed second comparison. No actual ghost, mourner, new witness or typing-error mechanism is introduced. No later plot knowledge is added.

## Actual output-function probe

`probe_export.py` invokes the repository's unchanged **build_expected_master_artifacts** on a one-unit fixture containing the actual SU2074 source object, all 54 actual paragraph objects, and the existing V13 heading translation. Only its input file locations are redirected in-process to a disposable temporary directory. The rendering implementation and metadata-source builder are not replaced or rewritten.

The fixture's unit and candidate hashes are passed as fixture identity values, not claimed as whole-book source or translation snapshot hashes. Returned manifest bytes are not installed or treated as a formal master. `command_master`, `run_build`, milestone gates and M7 production were not invoked; no official `build/master` file was written. The function-only test is authorized verification of the present delivery requirement, not circumvention of the later master gate.

With the same function:

- **P3 negative control:** the English output contains one ¹ marker and **zero** copies of the note; its bilingual P0001 record also lacks the note.
- **P4:** the English output contains one marker and the exact note **once**. The bilingual P0001 `en` contains the identical full marked paragraph and note. All other 53 paragraph outputs equal their unchanged candidate strings.
- The output has 54 paragraph records; the source note has not been fabricated as an extra Chinese source paragraph.

The repository script used for the function call has SHA `67DC5192E24FA3C4DD36B78FC2E50A0B98BBB9F66805DF6A2D9D7E6014EA00C5`. Exact P4 probe output identities:

- `export-probe.en.txt`: `BA39D98AF8FEF35CC22A532592FFFF7D4631BDB01A0E6FE550C95B3DFF4C68C3`.
- `export-probe.bilingual.jsonl`: `5A281EFE0960676614E23674EB39B868302A6BD5CE7E6AE98920A1C0D53E6E02`.

`export-probe-report.json` records both controls and the narrow test limits. The fixture temporary input directory was removed after execution. The probe outputs are test exhibits, not published or approved masters.

## Handoff conditions

`delta.json` and `candidate.diff` provide exact old/new payloads. `verification.json` checks the three-field delta, unchanged narrative prefix and note, untouched other 53 segments/P0052, schema, source hash, 54/54 ordered nonempty coverage, and actual output visibility. These are mechanical facts, not independent literary acceptance or full-book QA.

P4 is an unfrozen temporary successor. Source hold remains unchanged; no issue is marked repaired and no formal stage is advanced. Exact placement/display needs independent translation C/A; formal domain placement and producer confirmation remain required. I have written only `m5-redo-su2074-p4/`, not the official repository, predecessors, source, governance ledgers, receipts, Git or remote content. No upload, publication or M6/M7 production was performed.
