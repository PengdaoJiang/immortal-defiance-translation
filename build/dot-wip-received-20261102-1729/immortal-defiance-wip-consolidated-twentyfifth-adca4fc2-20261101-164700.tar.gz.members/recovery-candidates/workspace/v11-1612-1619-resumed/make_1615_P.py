from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;r=p.parent/'immortal-defiance-translation';H=lambda b:hashlib.sha256(b).hexdigest().upper()
src=json.loads((p/'SU-001615-source.json').read_text());en=(p/'SU-001615-en.txt').read_text().strip().split('\n\n')[28]
note="An earlier account calls the maker Tianbao (天宝) and names Xuanbao (玄宝) as his junior fellow disciple; another calls the maker Duobao (多宝). Here the name is Xuanbao. The English preserves the differing attributions without reconciling them."
body=f'''# SU1615 P29 — maker attribution, literal source surface retained

Producer: `/root/resume_1331_1338_drafts`, same actual literary author. Date: 2026-11-01, about 05:49 UTC. Only one complete paragraph plus the complete mandatory note is submitted; no other author's prose, old named artifact or source correction is being signed. Intended formal domain: `data/editorial/m5/local-20261101/v11-1612-1619/local-issues/producer/1615-chariot-maker-P.md`. Root places these bytes; I personally cmp-confirm the formal domain before freezing. Pending independent C/A. Pinyin and explanatory notes do not automatically waive the local ambiguity.

## Why this is a real local interface

This is not a new global Xuanbao root or a request to reopen M1–M4. The actual current source says 雨仙界玄宝制造. The inherited God-Felling Chariot full P and A explicitly keep the competing 天宝/多宝/玄宝 maker attributions unresolved. I therefore do not silently use Tianbao or Duobao because it produces a cleaner history, nor treat a broad approved artifact head as approval of this new complete attribution. PERSONS41's Xuanbao title identifies a person in a different immediate encounter and does not by itself decide this maker relation.

## Exact current source and complete proposed combination

Source `SU-001615-P0029`, actual source_line {src[28]['source_line']}, critical SHA256 `{src[28]['critical_sha256']}`, actual patch_ids {json.dumps(src[28]['patch_ids'])}. Actual displayed chapter is 第1625章 往昔宝复. Whole SU1615 critical `AD47054F05E7EBB3A903C395EC64F1CD610A0B23BF25330903D835A5F20DDF3F`, 56 paragraphs.

Chinese, complete:

> {src[28]['zh_critical'].strip()}

Complete English carrier, **{len(en.encode())} B / {H(en.encode())}** (UTF-8 text value, no framing newline):

> {en}

Complete mandatory English annotation, **{len(note.encode())} B / {H(note.encode())}** (same counting convention):

> {note}

The annotation is part of the submitted literary object, not a defense that allows any English to pass. On acceptance it will occupy the actual P29 segment notes string, never null or a unit-level process note instead. If this paragraph is rejected, neither it nor the note is treated as accepted in isolation. The note's Tianbao/Duobao are transparent romanizations of the explicitly displayed Chinese names, included for readable comparison rather than proposed new canonical owners, titles or historical pronunciations. C/A can judge that annotation choice as part of the whole payload.

## Necessary complete Chinese evidence (not outside-range English production)

Primary source is `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, 80836528 B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD. The following exact paragraphs were read at 05:47:40 in a source-bounded query restricted to SU919 and SU1261. This is positive evidence of the competing claims, not a whole-book negative search. Source paragraphs neighboring P29 in SU1615 were read in the entire chapter; P28–30 are reproduced here only to establish recall/naming context.
'''
context=json.loads((p/'1615-maker-bounded-source.json').read_text());wanted={'SU-000919-P0024','SU-000919-P0027','SU-000919-P0046','SU-001261-P0001','SU-001261-P0005','SU-001261-P0021','SU-001261-P0045'}
for a in [x for x in context if x['paragraph_id'] in wanted]+[src[27],src[29]]:
 body+=f"\n### {a['paragraph_id']} — line {a['source_line']}, patch_ids {json.dumps(a['patch_ids'])}\n\nCritical SHA256 `{a['critical_sha256']}`.\n\n> {a['zh_critical'].strip()}\n"
body+='''
## Actual accepted interfaces, and what they do not authorize

- ARTIFACTS /46 NOM430 ENT0165: current selection God-Felling Chariot, original W retained full `data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md`, 225104 B / E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7. Complete L455 and465 were actually read on this turn at 05:44:18/05:45:10. L455 explicitly allows this local naming explanation “It had been named God-Felling,” but does not settle 1615's maker. All three chariots, their spirit/beast/butterfly manifestations, destruction and restoration remain distinct events.
- Governing old A `data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md`, SHA B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B, full applicable §7 read at 05:45:19: the maker-name variants remain bounded unresolved; the account of hurting Shuidaozi and the earlier conditional estimate are not forcibly harmonized. Other accepted unchanged chains remain inherited, not re-signed by me. Current exact C/A item46 was read at 05:48:00 and explicitly inherits actual old unresolved limits, not a blanket “accepted” without them.
- Current artifact P accessed via `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json`, P SHA 6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD; exact C file under matching `-counter/counter-review.json`, SHA 6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50; exact A under matching `-adjudication/adjudication.json`, SHA 32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6. The current item's explanatory Tianbao head is not permission to replace current source 玄宝.
- PERSONS /41 NOM824 ENT0356 current main Venerable Xuanbao, full selection/owner/item read at 05:44:43. Original `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-decisions.md` L138, SHA C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966, actually read at 05:45:10: short Xuanbao only in established context; the Earth-Mystery Hall elder is not certified a Buddhist monk, and subsequent incapacitated original spirit is not his voluntary cultivation. Old A `M3-persons-20261007-complete/adjudication.md`, SHA 3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1, and actual previous complete person-root readings remain inherited. That spelling is a positive precedent, but not authority to merge the contradictory maker attribution with that owner. This P submits that concrete new attribution for independent judgment.
- The Immortal Realm of Rain is the existing accepted place expression; it does not imply a real historical immortality tradition or locate a historical craftsman. Source 雨仙界 is retained, not the star domain below it. God-Felling is already an explicitly allowed local short naming expression; no new God-Felling artifact type is created. This single P does not reopen either root.

## Producer's substantive proposal and real alternatives

**Selected:** keep the stated Xuanbao attribution in the English body, with the exact discrepancy note above. 制造 gives a making predicate; 玄宝 occupies the maker position immediately after the domain expression. It is not merely a word for a profound treasure in this syntax: the thing being made is already 此物, and the nearby recapitulation is about this very chariot. The English “by Xuanbao of the Immortal Realm of Rain” makes the local relation explicit and readable. It preserves the actual fact of this narrator's assertion without pretending that the inconsistency has been solved. The source has no “allegedly” or “perhaps,” so those hedges are not inserted into the body; the competing evidence is disclosed separately. This is a positive syntactic interpretation, not a proof that 玄宝 cannot ever be a generic class of treasure.

**Tianbao instead of Xuanbao** is genuinely attractive. SU919 P24/27 and Wang Lin's own recognition in P46 clearly distinguish Tianbao the maker from Xuanbao the maker's junior fellow disciple. The older artifact head likewise records Tianbao. A normalized Tianbao body would harmonize this recollection with those explicit relations and avoid suggesting that the younger disciple made the chariot. But it changes the supplied current name and would need a justified source decision; no such patch or new witness is present here. A likely slip is not a license to repair the Chinese silently.

**Duobao instead of Xuanbao** is also a real competitor, not merely a dismissible typo guess: SU1261 repeatedly names Duobao as the creator of the third chariot and describes his fatal life-work and search for materials. That is more sustained maker evidence than this one short recollection. It still conflicts with the current 玄宝 surface and does not settle the Tianbao relation. I do not decide that all three are one immortal's aliases, that one is the other's earlier name, or that two different co-makers built the same object.

**“a maker of profound treasures” / a generic treasure-material reading** could preserve an evocative 玄宝 gloss and avoid a personal identification. Its advantage is restraint about personal co-reference. Its cost is not neutral: it replaces the compact apparent personal maker with an unexpressed occupational or material relation, erases the recognizable competing name surface and leaves the sentence's making agent less faithful. I therefore do not select it merely to avoid a name review. Likewise, omitting the maker or changing to “said to have been made” would conceal or weaken explicit source content.

**No-note literal Xuanbao** has the cleanest narrative flow and keeps the original discrepancy available to a very attentive reader. It also gives an ordinary English reader no signal that the maker is in active conflict with the earlier narrated elder/disciple relation. The mandatory note costs a pause in this fast restoration scene and introduces earlier names into the reader's attention. I judge that cost preferable here because the old independent A expressly retained this as a local unresolved attribution, rather than authorizing a quiet unified history. The note does not pretend to certify which original name the author intended.

The whole paragraph's opening retrospective strength claim, making/naming relation, boundless power and survival through earlier crises remain intact. “That alone” links to preceding P28's surprise/injury claim; it does not rewrite the earlier conditional statement in SU1261 as an independently verified identical injury event. No military rank, surname split, new craftsman title, historical prototype, etymological naming motive, extra maker or fabrication method is added. The newly proposed annotation also does not authorize any global Tianbao/Duobao/Xuanbao replacement.

## Precise hold and requested review

Only SU1615 P29's full English plus this entire annotation is pending here. The complete 56-paragraph draft has been produced; actual bilingual checking was completed through all56 at 05:46:59/05:47:22, while final continuous English reading/native validation follow separately. It is not ready for formal installation until this local chain is closed. Other full units and accepted artifact/ability roots are unaffected. Root alone installs after formal placement, my personal byte freeze, genuinely distinct C and A, exact full-carrier assembly and native QA. No old P/C/A or source bytes are overwritten.
'''
f=p/'1615-chariot-maker-P.md';assert not f.exists();f.write_text(body);b=f.read_bytes();print(f.name,len(b),H(b));print('en',len(en.encode()),H(en.encode()),'note',len(note.encode()),H(note.encode()))
n=json.loads((p/'segment-notes.json').read_text());n['SU-001615-P0029']=note;(p/'segment-notes.json').write_text(json.dumps(n,ensure_ascii=False,indent=2)+'\n')
