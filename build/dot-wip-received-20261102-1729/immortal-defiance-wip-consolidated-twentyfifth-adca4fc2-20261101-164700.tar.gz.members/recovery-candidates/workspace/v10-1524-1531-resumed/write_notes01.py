from pathlib import Path
import json,hashlib
r=Path(__file__).parent;repo=r.parent/'immortal-defiance-translation'; H=lambda b:hashlib.sha256(b).hexdigest().upper();u=json.loads((r/'SU-001524.json').read_text());b=(r/'SU-001524.json').read_bytes();us=json.loads((r/'source-units.json').read_text());base='data/editorial/m5/local-20261031/v10-1524-1531';loc=repo/base/'local-issues';locks=[]
for sub,f in [('producer','1524-lingdong-planet-P.md'),('counter-review','1524-lingdong-planet-C.md'),('adjudication','1524-lingdong-planet-A.md')]:
 bb=(loc/sub/f).read_bytes();locks.append((f'{base}/local-issues/{sub}/{f}',len(bb),H(bb)))
assert H(u['segments'][16]['en'].encode())=='C23242E9EF89D4F29A80192FD8D7EC950358BDF906E379DB116F3840C37C6830'
assert H(u['segments'][45]['en'].encode())=='C1B2A185FFF2AF98DF34A537C4BF04E70B78E52696E9E949B164FCC64622F0E4'
assert 'notes' not in u['segments'][16] and 'notes' not in u['segments'][45]
s='''# M5 V10 SU1524–1531 — continuing producer notes

Actual producer: `/root/resume_1331_1338_drafts`, unchanged identity. Date: 2026-10-31. Intended canonical original: `data/editorial/m5/local-20261031/v10-1524-1531/production-notes.md`. Root alone places formal artifacts, allocates IDs and commits. These are complete M5 drafts with producer self-checks, not independently approved whole translations or M5 completion. No M6/M7, publication, other English edition or platform catalog used.

## Actual assignment, inputs and reading

Unique new scope SU1524–1531 only. TR-V10 remains SU1468–1603, 136 units / 8010 paragraphs; this assignment is eight units / 437 paragraphs. Source display numbers are preserved, not replaced with internal ordinal. SU1523 is read-only preceding context, not a ninth new delivery. AGENTS read at13:10 (recovered again13:31); current production contract `docs/workflow/translation-production.md` read fully13:11. Previously completed valid style and nomenclature readings are inherited under their real old responsibility, not claimed as newly reread.

Generated source: `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, 80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. Manifest: `data/source/history/source-units-8E0A7047DCB2.jsonl`, 1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. All 56 paragraphs of SU1523 and all437 assigned generated Chinese paragraphs read at13:11; the output-clipped SU1529 tail and SU1530 beginning were separately recovered and read13:11:36. This source-reading claim is not a claim that all eight English drafts were complete then.

| Unit | Source heading | Paragraphs | Unit critical SHA256 |
|---|---|---:|---|
'''
for x in us:
 if 1524<=x['ordinal']<=1531:s+=f"| {x['source_unit_id']} | {x['heading_critical']} | {x['paragraph_count']} | `{x['critical_sha256']}` |\n"
s+='''
Every heading is normal, occurrence1, with no heading anomaly. This does NOT mean all paragraph patches are empty: later SU1528 P1 carries PATCH-GLOBAL-0001, SU1529 P27 PATCH-GLOBAL-0112, SU1530 P59 PATCH-GLOBAL-0111. Their actual critical/diplomatic application must be kept at those chapters’ delivery; this first delivered SU1524 has no paragraph patches. No source file is modified.

## Delivery01 — SU1524 Searching, 65 complete paragraphs

'''
s+=f"Final complete JSON `{u['source_unit_id']}.json`: **{len(b)} B / `{H(b)}`**. All65 target segments map one-to-one to P0001–P0065; status `draft`; notes point to this canonical formal path. Root installs exact bytes, not an English-text reconstruction.\n\n"
s+='''### Self-check already completed and preserved

All65 paragraphs were compared individually with generated Chinese at13:19. An independent continuous English reading of the completed text finished13:19:51 after the prefreeze corrections. The later local A did not require prose changes; at13:40 I compared the two accepted carrier hashes and null note states with this complete JSON. I did not repeat or newly claim the 65-paragraph reading merely because the chain closed.

Corrections made before this first whole-unit byte lock: P46 has separate Xi Zifeng/Luotian and Xie Qing/Planet Lingdong locatives, not two people on one planet; P10 restores the release/unleashing action; P21 has one swirling black hole, not a vortex plus a second black hole; P64 says far north without adding an edge. P60 retains direct future recognition uncertainty and does not identify the blue-dressed woman.

P18 says strength had not been much revealed, not that it had not been depleted. P30's outside/within mist locatives remain different as written; no Chinese correction is asserted. P32’s public fame recap says killed Yunluo without a clone qualification, while P9/P28 retain the explicit clone and P9 uncertainty; English preserves the source's distinct statement scopes rather than harmonizing them into an objective whole-person death. The chapter's movement from battle aftermath and collective reverence to intimate searching, mosquito lament and the beast's terrified absurdity is kept, including the repeated searching voices. No extra narrator explanation resolves the hidden survivor for the characters.

Numbers remain local: dozens of tribes, over a hundred thousand dead, thousands of Cloud Sea survivors, nearly seven tenths of the Yao School, ten thousand Kunxu cultivators. Three days of drunken laughing/weeping are not expanded into nine elapsed days. Thirteen departs first; Big Head and Lei Ji follow the next day. Master/teacher, owner and brother relations are not collapsed. The mosquitoes’ lost-child simile remains a simile, not biological parentage. Their master’s continued life is each believer’s conviction, not proof they know where he is.

### Actual bounded root consumption

Current family reading views and exact selections are used through `scripts.editorial_delta.read_evidence_selection`, with their original path/SHA binding; an exact pinned Git byte version at `340d9c4e502b9ae3a60f0f9593f50b4d82941674` supplies a retired original where required. No missing build tree is recreated, and no whole-history absence is asserted. Below are actual applicable readings, not a generic declaration that all current tables were reread.

- PERSONS current P `M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json` binds original `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`; current A `M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json`, `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`. Actual entries35 Big-Headed Boy / Big Head,77 Venerable Lingdong and143 Thirteen read, with exact old `M3-persons-20261007-complete/current-decisions.md` L35/47/61, `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`. Whole old `adjudication.md`, `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1`, read13:12. Big Head is the permitted short form, not Bighead; Lingdong is the person and does not pre-license a planet.
- 0080 current P `M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json` binds `D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692`; current `M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json`, `90C8F9E90978252ADD0820036D604B6EBCD63CC2308379A46CEB9D7F991BBEA4`. Complete applicable records and A30 Zhou Ru,35 Lei Ji,65 Zhan Konglie,68 Xi Zifeng,133 Xie Qing and136 late wolf-clan Zhou Jin read; do not consume126 early War God Temple same-name person for this Zhou Jin. Surname/given structure and current owner limits remain.
- Shengong Hu belongs to0078/4, not guessed0080: exact original `M3-N2N4-20261011-0078.final-m2-20261015.producer.json`, 512793 B / `40F771FC8945E16F997A1D27CB0EEEC772D1552B77771F20106C69B24C04E666`, and current `M3-N2N4-20261011-0078.final-m2-20261015-adjudication/adjudication.json`, `1E4EC7984E46F836EDFC44AB53C3B2E48F3CB1BA5AF927B0D6B7B64ABB53B67F`, item4 actually read. Whole old `M3-N2N4-0078-20261007-representation/adjudication.md`, `272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501`, read13:13. Exact actual P47 fullname use read13:14 at pinned Git340d9c4 above, `M3-N2N4-20261011-0078.final-m2-20261015/actual-use-current.jsonl` physical L1873, full file6295646 B / `FDF791115898231B029DBC5A088857550E4FDBD9815ED8552DE57C3F8F84F996`. Shengong is the compound surname, not Shen plus Gong Hu.
- PLACES current `M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json`, original `D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`, and same-stem `-adjudication/adjudication.json`, `CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10`: actual145 Zhaohe Star Domain and70 Luotian Star Domain read; Cloud Sea full/short local interface inherited from my earlier actual applicable readings, not merely truncated from a headword. Kunxu/Alliance reference is not treated as two different homes. New Planet Lingdong is governed only by the local chain below.
- Previously read valid PERSONS55 Master Lu/61 Dao Venerable Lanmeng and the actual Hongshanzi, Situ Nan, Mu Bingmei and Nanyunzi interfaces continue with their established scope. TITLES81 Venerable Nanzhao is a person, not an imported geographic polity. SPECIES29 nether beast stays lower case, without prematurely forcing a later lineage identity; Ancient God class/body and lower-case ancient god blood material retain their separate accepted scopes. ABILITIES1 supernatural powers and4 spiritual consciousness are used only for the actual source terms, not every English art/awareness or every神念.

All abbreviated M3 paths in the preceding list are relative to `data/nomenclature/batches/attempts/`. This is a record of inherited valid roots and the actual local reading, not a newly authored replacement for any original P/C/A. Earlier authors’ all-use readings, claims and limitations retain their own responsibility.

### New local P/C/A — complete consumption

'''
for path,size,sha in locks:s+=f"- `{path}`: {size} B / `{sha}`.\n"
s+='''
P is this actual producer; C `/root/review_1334_source_control`; A `/root/adjudicate_1416_1420_surfaces`, three distinct real identities. P was placed by root and personally cmp-frozen13:19. I have now read the complete formal C and complete formal A at13:39–13:40, including all new reasoning, restrictions, source references, accurate full accepted English and both null states. Their own new source/root/external reading is not claimed as my reading.

P46 is exactly `Xi Zifeng in the Luotian Star Domain and Xie Qing on Planet Lingdong believed their master still lived!`, English SHA `C1B2A185FFF2AF98DF34A537C4BF04E70B78E52696E9E949B164FCC64622F0E4`, no note. Source line93882 / `3A87E9D1B61D8407B21A7B4124AF3D01D272FDEB5C8D7EFB8C7929E6AD8649AD`.

P17 is exactly `The few thousand survivors took on the burden of teaching the next generation. They spread out, drawing the old, sprawling assortment of sects together and reorganizing them into what would become the Cloud Sea's ten schools!`, English SHA `C23242E9EF89D4F29A80192FD8D7EC950358BDF906E379DB116F3840C37C6830`, no note. Source line93853 / `2784DC950A1BDC61C89435AAFB388E5F455FEAB290772FD262AA772C8C89452B`.

Substantive final limits consumed, not replaced by “accepted” shorthand:

1. Planet Lingdong is a new complete local geographic rendering, not permission inherited from Venerable Lingdong or the Lingdong Great Demon Realm. Homophony neither proves a namesake nor proves no relation. Planet selects a habitable-world reading without certifying modern astronomy; Star remains a real competing broader class word. Pinyin loses the immediate flexible/lively sense; Lively Planet, Spirit-Motion Planet and Spirit-Stirring Planet remain real but differently committing alternatives. A's new MOE靈動 lookup is its own bounded evidence, not a new etymological claim by me. No-history-negative and unknown-motivation arguments do not make pinyin mandatory.
2. in narrows 罗天星域的 from possible affiliation/origin to current location, supported by this montage and same-chapterP56 but not a proof of strict simultaneity. Each location modifies its own person; no same-planet assertion, new migration, or location of Planet Lingdong within Luotian is added. their master does preserve a real shared local address/relationship, with respectful尊 compressed; it does not certify a whole discipleship biography. believed/still lived preserves the characters’ conviction, not narratorial proof of rescue or known whereabouts.
3. The Cloud Sea's ten schools is a real definite future collective, not a meaningless count made safe by lower case. No ten-member league, central government or membership list is invented. Ten Schools of the Cloud Sea is a genuine more title-like alternative, not a prohibited spelling. sects→schools retains a real register shift toward teaching/lineage communities; teaching the next generation compresses moral formation and repeated cultivators, without turning the pupils into biological children. few thousand survivors depends on preceding Cloud Sea survivors, not all life remaining in the whole domain. Spreading out, drawing sects together and reorganizing are all retained. what would become unfolds future formation while preserving actual reorganization, not a mere wish and not a fully completed ten-member constitution already established.
4. Both entire accepted carriers remain exact, each without a note. No note is required to explain an unasserted etymology or invented institution. The local A is not whole-chapter approval and provides no substitute prose for other paragraphs. Existing65-paragraph self-check is inherited unchanged, with no new repeat-reading gate.

### Mechanical handoff

The standard `scripts.novel_pipeline.validate_translation_units` is used in validation-only mode on temporary candidate projections, not a bypass installer. The accompanying candidate QA can include other complete but locally held chapters; a valid count never marks those chains accepted. Only SU1524 is ready in this delivery01. Root first places these notes at the canonical domain, then I cmp and confirm the exact complete unit/notes combination for installation. Old drafts and locked local P/C/A are preserved byte-for-byte.
'''
p=r/'production-notes-01-1524.md';p.write_text(s);print(p.name,len(p.read_bytes()),H(p.read_bytes()))
