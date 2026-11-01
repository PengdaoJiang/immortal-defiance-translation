# Source-patch scope clarification — SU1620–1623

Actual author `/root/resume_1307_1314_drafts`; stage M5. Prepared2026-11-01T07:14:53Z. Formal target `data/editorial/m5/local-20261101/v11-1620-1627/source-patch-scope-clarification.md`. This is a new accountable process clarification, not a retroactive rewrite of frozen notes/P, a Chinese correction, a new fullchapterselfcheck or a new localC/A judgment.

While consuming1621's complete effectiveC/A, I checked the actual source objects and confirmed that the SourceUnit's `patch_ids: []` does not imply every Paragraph has an empty patch list. My1622 production note's unqualified “Patch IDs are empty” was insufficiently scoped: it accurately describes the unit metadata, but must not be consumed as a claim that all58paragraphs are unpatched. Its source/English were actually read from the correct generated critical text throughout. The corresponding unit-level empty-list references in1621/1623 localP introductions have the same metadata scope; their actual disputed paragraphs are indeed unpatched. Their frozen originalbytes remain unchanged.

Actual paragraph-level facts from the exact generated snapshots already used for writing:

- SU1620: unit.patch_ids=[]; unit critical `EBDA0DBBB5C080F3A30784DF88774C3F3F78304F36985ED6B49D8AA1D61D9DBD`.
  - No paragraph patch IDs in this exact unit.
- SU1621: unit.patch_ids=[]; unit critical `1C5D072C4DBE89FA7BBB1D1BCE179E450A352FBD7C285192C69EF277682B3821`.
  - `SU-001621-P0013`: PATCH-GLOBAL-0132; actual critical text: 时间似在这一刹那缓慢下来，王林始终闭着双目，从容的向前走出半步，右手在其中一个古神的拳头上轻轻一拍，轰鸣之下，那古神全身一震，拳头不由得落下，被王林走到身前，手掌在其胸口按去。
  - `SU-001621-P0055`: PATCH-GLOBAL-0001; actual critical text: 这青年无论是样子，神色，气息等等一切，全部都与他一模一样，不分彼此！
- SU1622: unit.patch_ids=[]; unit critical `7C7E0972AE937BC45176818CA6679337DDF9C28D7DAF8C7D2FBD5CC9176009EE`.
  - `SU-001622-P0013`: PATCH-GLOBAL-0001; actual critical text: 那白发青年神色如常，同样向着王林走去，右手五指成掌，做出与王林一模一样的动作，这一幕诡异至极，若是有外人看到，定会触目心惊。
  - `SU-001622-P0014`: PATCH-GLOBAL-0001; actual critical text: 两个无论是样子，神色，衣着等等全部都一模一样之人，施展着一样的神通，在这苍茫的天地内，如两道流星一样在那呼啸之下越来越近。
  - `SU-001622-P0023`: PATCH-GLOBAL-0001; actual critical text: 退后中，二人甚至就连想法都一模一样，竟然同时把各自手中以因果印抽出的对方本源一掌拍在眉心，融入体内以此来弥补之前本源的损耗。
- SU1623: unit.patch_ids=[]; unit critical `B686EAD882315F9F5CCCAD29275C93C6CC326DB53614695E9E7A6D0F3A1E4A3F`.
  - `SU-001623-P0001`: PATCH-GLOBAL-0186; actual critical text: 故而他在一次次的验证中，施展了这定神术，以此术定住彼此神识，定住思绪，亦或者说是封死了自己的思绪不被人感应。
  - `SU-001623-P0043`: PATCH-GLOBAL-0001; actual critical text: 若非如此，想要完全的杀死这与他一模一样几乎没有任何差别的本我之劫，将会更为艰难，即便是如此，王林也还是没有办法在极短的时间内将那白发青年灭体，此人难杀的程度，王林体会极为深刻，与自己战斗，这样的感觉，让他很不适应。
  - `SU-001623-P0048`: PATCH-GLOBAL-0001; actual critical text: 这一掌落下，其右腿一震之中血肉模糊，骨头发出不堪承受的嘎吱之声，仿若要断开一样，与此同时，那白发青年凄厉的惨叫骤然而起，却见其右腿扭曲，血肉崩溃，赫然出现了与王林一模一样的伤势。

SU1621's disputedP15/P53 andSU1623'sdisputedP22/P23 each have paragraph.patch_ids=[]; none of these neighbor patches resolves the actual unamended source-surface disputes. The settled global patches are inherited, not reopened. No Chinese byte, English paragraph, segment note, unit metadata or sourcecriticalbinding changes in consequence of this clarification. There is no newly missing source text or newly stale prose. Root need only retain this companion process record in the existing batch subject and its future consumption; no reinstall of unchanged English is requested.

The snapshot sources are `data/source/history/source-units-8E0A7047DCB2.jsonl` (SHA8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141) and `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` (SHABFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD). Whole-fileidentity is not a wholebookreadclaim. This clarification has its own current author/date and does not assert that I had checked every paragraphpatchlist before the original note froze. Only this actual newly checked metadata scope is being corrected; valid prior bilingual/Englishreading remains its actual performed work.
