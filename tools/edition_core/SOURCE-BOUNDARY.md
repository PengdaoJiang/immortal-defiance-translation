# Checkpoint 08: restore the corrected-source boundary

The main start is **corrected Chinese source**, not an already-produced bilingual master. The endpoint is the complete candidate master. Immutable raw baseline plus approved corrections are a short upstream extension, not the optimization objective or an extra mandatory literary pipeline.

## Actual change

`Core(..., repo=...)` now defaults to `SourceBookAdapter`. On cold import it reads the canonical immutable `仙逆.txt`, the existing approved anchored ledger, and reconstructs the corrected source with stable IDs through the book's existing parser. It then explicitly reuses `translation/en/units/`, metadata, dictionaries and note originals. It never reads `translation/en/master/` to derive Chinese or English input. `BookAdapter` remains an explicitly chosen historical frozen-master maintenance reader, not the default source boundary.

The adapter can expose corrected source work before any target is loaded. Existing unit source hashes and metadata source hashes are checked on the exact target documents supplied to the renderer; source-basis drift refuses reuse until a literary re-evaluation supplies correctly bound targets. This is a cold-import check, not repeated historical admission. It does not generate translation automatically. Missing translations or missing/duplicate/mismatched source coverage cannot count as a complete master. Existing literary decisions and translated domain artifacts can be reused; restoring the starting boundary does not mean retranslating the entire completed novel.

The existing deterministic book renderer is reused for note fidelity. Its imported module is the old book-specific pipeline, but no historical milestone admission, audit/review chain, build directory reconstruction, receipt replay or periodic full checks are called. The source parse and full coverage check are cold import work. The field-delta preparation/publication path does not rerun them. Extracting the parser/renderer into a smaller standalone adapter can be done later; this checkpoint is not a fully independent second-book engine.

Source baseline/critical/ledger identity and 1,164 actual corrected source-item records travel in the same version's correction output. `source_basis.critical_sha256` identifies the imported corrected basis, not a claim that later overlays have that same whole-source hash. Further short corrections keep original baseline and anchor metadata, and still need explicit source/translation decisions. Incremental paragraph split/merge remains unsupported; cold source parsing does apply already-approved structural corrections.

## Real replay

`python -B run_source_replay.py --repo .`

Git input: f8a22e368f749be87b925dc216e5224ab3ea0aca. During generation, all master-directory reads were forbidden by the harness. Result: 2,079 source units, 120,697 paragraphs, 2,079 domain target files read, 122,799 complete candidate rows. Source-to-complete-isolated-output took 17.000 seconds: source admission 3.902, target reuse/import 8.096, archive 4.078 seconds plus session/control work. Only after generation, a one-off 1.911-second oracle compared all normalized rows and continuous English to the existing master. They matched. This is reconstruction with existing translations, not freshly generated translation or new literary acceptance.

A genuine already-approved correction, SU-000001-P0006 at immutable line 25 (PATCH-GLOBAL-0014), was traced from raw wording through corrected source to SU-000001-T0006 and the installed correction record. This is historical correction replay, not a newly discovered typo or a new adjudication. It demonstrates the raw/correction short extension alongside the restored main corrected-source path.

The store was 84,431,479 file bytes and its complete compressed candidate archive 27,345,761 bytes. No additional persistent raw or corrected full-text copy was created. These are checkpoint file sizes, not peak RAM, physical disk or power-loss guarantees. Only the small code/results package is backed up, not another book copy.

173 tests passed in 10.068 seconds, including twelve new coverage/provenance tests; the existing suite contains repeated inherited methods, so this count is not 173 independent literary cases. Tests and the one-time oracle are development verification, not a new production gate.

Formal source/target files and accepted master remain unchanged. No new production installer or formal literary acceptance was added. The universal 5+2 goal remains unproven. The remaining literary bottleneck is finding and judging the actual dependencies of a proposed change, not this mechanical replay.

## Independent review and remaining boundary

Independent code review identified a missing existing-target source-binding check; it was fixed before the final replay. The same read document now supplies both the source-hash check and renderer. A focused positive and stale-source negative test exercise that loader injection path, not only the hash helper. No shared pipeline globals are mutated.

A changed unit or metadata source basis raises Pending before stale translation reuse. This does not create a persistent review queue or perform literary retranslation automatically. There is no newly adjudicated real typo in this checkpoint: genuine historical approved correction replay and synthetic incremental correction tests are distinct evidence. Do not claim a new real source correction has completed literary adjudication and formal installation.
