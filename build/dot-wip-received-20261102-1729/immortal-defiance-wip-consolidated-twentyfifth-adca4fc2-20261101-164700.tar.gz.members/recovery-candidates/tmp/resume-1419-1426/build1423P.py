import json,hashlib
from pathlib import Path
R=Path('.');D=Path('[historical staging path omitted]');p=D/'SU1423-working.json';d=json.loads(p.read_text());src={int(x['paragraph_id'][-4:]):x for l in (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open() if (x:=json.loads(l))['source_unit_id']=='SU-001423'}
notes={9:'The source writes 剧痛 (“intense pain”), not 剧毒 (“virulent poison”). “Agony spread like ink” retains that pain-image. The nail is explicitly poisonous in the surrounding passage, and a poison reading is a strong alternative, but the Chinese wording is not corrected here.',14:'The source writes 缩地成此, ending in 此 (“this/thus”), rather than 寸 (“inch”). The English identifies the escape with Shrink the Earth to an Inch, named in P2 and again in P17 within the same pursuit. This is a local continuity reading, not a correction of the written 此 or a general permission to replace it.'}
for i,n in notes.items():d['segments'][i-1]['notes']=n
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
s='''# SU1423 — bare heading and two complete source-surface carriers

Actual producer `/root/resume_1307_1314_drafts`; M5, 2026-10-30 22:17 UTC. Proposed formal domain `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/producer/1423-heading-and-surfaces-P.md`. Root placement and my own cmp/bytes/SHA confirmation are needed before different C and A. Three objects only: actual whole heading/no-note state; complete P9+whole note; complete P14+whole note. No whole-unit independent acceptance or global change to the Fengtian Wolf Clan/technique heads.

I personally read all 58 generated Chinese paragraphs and the actual chapter 1434 heading at 22:12. Full draft completed 22:15:39; complete paired bilingual author pass 22:16:26; separate continuous-English read 22:16:56. Subsequent joint notes locally reread. Those complete checks remain valid after local closure; only these actual interfaces remain pending.

## Exact source and bounded inherited edges

Generated `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, 80836528 B / SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; unit critical `47654923B453F3992BC7B943651AD27C76CA2D157333739F601B2042E3D2A906`. Heading from `data/source/history/source-units-8E0A7047DCB2.jsonl`, 1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`: 第1434章 奉天狼. Source anchor SHA256 `BB49EC851E02A0A8EE9B89A4F37BBE3945418A4D7CA135B216BD1EA0D6D94FBA` is the unit source-anchor field, not falsely labelled a separate heading-byte hash. Stable source unit remains SU-001423, not declared chapter 1423. No Chinese patch.

Current exact roots personally read for this scope:

- ORGANIZATIONS cultural-20261022 /100 NOM-001177, Fengtian Wolf Clan, whole meaning/selection/design/current item A. P2899365 B / `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`; A175551 B / `F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`. The current whole clan is positively established in this actual P22 and later branch scenes; neither all wolves nor every wolf-form is thereby a clan member. Its current cultural A accepts the retained Fengtian sound-root without falsely claiming that a semantic cultural alternative is impossible.
- Actual original `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/item-opinions.tsv` L102, SHA `91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6`, read at explicit Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` through the evidence reader: full Fengtian Wolf Clan and the specifically reviewed short 奉天族/Fengtian Clan, not an automatic acceptance of every bare 奉天狼 heading or beast name.
- Retained exact original same-domain `producer-inherited.md`, SHA `9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`, L65 personally read. It licenses a Fengtian Wolf clansman / a branch settlement of the clan, keeps Fengtian/Wolf/Clan components and warns that the clan head does not automatically accept a Fengtian Wolf beast or technique name. That is why this actual bare heading is submitted rather than silently made a global species or shortened-form rule. Its old blanket suggestion that the semantic alternative is premature is not revived against the current cultural acceptance/rationale.
- TECHNIQUES m5-eight-source-20261023 /23 NOM-000285, Shrink the Earth to an Inch, complete meaning/selection/design/current item A: P4243690 B / `E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB`; A `ECDFDDF3FB0B7E81558AE4996D1DC7793858E7027C1F3DFEA196759950D49959`. It is the distance-compressing supernatural art, not ordinary fast running, earth escape at its earliest elementary level or every spatial journey. Current selection alone does not correct 此; P14's exact actual source relation is proposed below.

The original current P files are `data/nomenclature/batches/attempts/M3-N2N4-20261011-<FAMILY>.<stem>.producer.json`, read through exact matching `.producer.reading.json`; current A is at the matching `-adjudication/adjudication.json`. I do not call the reading representation another author's new conclusion. The existing PERSONS /74 Venerable Dahuang and ART /91 Ancient-Breath Leaf were also actually read in full applicable current rows; they contextualize the adjacent sequence but are absent from these two English paragraph objects and are not new names for C to design. All other current roots remain documented in the whole-unit author record, not independently accepted by this thin P.

## Object 1 — actual entire heading, explicit no-note state

Complete source heading: **第1434章 奉天狼**.

Complete proposed `chapter_title_en`: **Fengtian Wolf**.

No public heading note is proposed. No new JSON title-note field is created; ordinary top-level notes remains the production-record pointer.

The bare source has no 族. P22 names the Fengtian Wolf Clan; P21/P48 have wolf marks and P58 a manifested illusory blue wolf behind the pursuer. These give the title a deliberate local wolf-and-clan resonance without forcing it to be only a zoological species name or solely an organizational label. I retain the accepted Fengtian/Wolf root but do not add Clan to the actual shorter title. This is a local title choice, not proof that 奉天狼 is always a free short form of the clan, a newly named technique, a separate metaphysical species or Sirius.

“Fengtian Wolf Clan” is a real, clear competitor focusing the chapter's introduced organization, but adds the unwritten 族 and narrows the title's possible creature-image resonance. “Fengtian Wolves” could suggest the clan collectively but introduces plural number not expressed here; “The Fengtian Wolf” specifies an individual more strongly. A full semantic Heaven-Serving Wolf remains a cultural literary route in principle, not forbidden by religious association, but would change the already effective name-root for this same local constellation of references; no substantive reason is offered for reopening that accepted choice. I prefer the compact bare title and no explanatory public note: the chapter itself supplies the clan, man, mark and manifestation without authoritatively collapsing them.

## Exact complete paragraph objects

'''
for i in [9,14]:
 z=src[i];e=d['segments'][i-1];s+=f"### {z['paragraph_id']}\n\nSource critical SHA256 `{z['critical_sha256']}`.\n\nComplete Chinese:\n\n{z['zh_critical'].strip()}\n\nComplete proposed en:\n\n{e['en']}\n\nEntire mandatory segment.notes:\n\n{e['notes']}\n\n"
s+='''## Necessary actual neighboring source

'''
for i in [2,6,7,8,10,11,15,16,17,21,22,26,58]:s+=f"{src[i]['paragraph_id']}: {src[i]['zh_critical'].strip()}\n\n"
s+='''## P9 — literal pain retained; poison is not ruled out

The received text writes 剧痛, so agony is a positive lexical rendering, not an invented substance. Ink is the source's own simile; pain spreading like ink is intelligible figurative prose even when the medium is not stated. The sequence retains penetration of the palm, nail shattering, instantaneous spread through the whole hand and movement up the arm. It does not turn the nail into a permanently reusable blade or declare the actual pursuer dead when the manifested arm dissolves.

Poison is a strong contextual competitor: P7 expressly calls the nail deadly poisonous, P10 turns the arm to black ash, and P26 says the right arm is poisoned and the girl's help expels it. I do not claim these facts somehow prohibit reading 剧痛 as a mistaken 剧毒. They make that suspected reading quite plausible. But “poison spread like ink” would replace the written pain with the agent causing it, and a public-facing exact-source translation need not normalize that image to make the scene work. I therefore retain agony with the entire note exposing the poison alternative. “The poison's agony” would add a causative compound; “black poison” would add an explicit color/material identification in this sentence. Neither is needed to preserve the surrounding explicit poison facts. The note does not make the pain interpretation certain; it transparently retains this choice and its actual competitor.

## P14 — named escape at a 此 surface

The same immediate pursuit begins with the attacker's prediction of Shrink the Earth to an Inch in P2. P14 has Wang step forward and merge with heaven and earth, then leave; P16 has him emerge, and P17 says 再次缩地成寸, another use of the established art. This is positive continuity evidence, not merely visual similarity between 此 and 寸. I therefore use the inherited full technique name for this actual escape while preserving 此 explicitly in the whole note.

“Shrinking the earth thus, he departed” is a genuine literal/deictic competitor retaining 此 as this/thus. It is intelligible, but changes the phrase into an unnamed descriptive action and loses the recognized Inch component connecting the named uses around it. “He escaped” would avoid the name but delete 缩地. “Shrink the Earth to This” would preserve the graph at the cost of creating an unexplained alternative English technique name. No route is intrinsically impossible; the chosen local co-reference is the most supported here. I do not assert a Chinese emendation, global free spelling equivalence or a new maximum travel distance. The roar precedes the step, departure is instantaneous, and the leaf remains behind until the separate three-breath delay in P15.

## Handoff boundary

The three objects are the exact whole title/no-note state and two exact complete paragraphs with their two whole mandatory notes. A different actual C and a third actual A must judge these local choices and real alternatives. Do not reopen the accepted full clan name, all wolf mythology, the whole technique history or the already completed 58-paragraph author checks. Other 56 paragraph work continues, as do 1424–1426. Root alone places and dispatches; this scratch candidate is not frozen or accepted. No Chinese patch, independent whole-unit acceptance, external cultural claim, English-edition use, M6 or M7.
'''
p=D/'1423-heading-and-surfaces-P.md';assert not p.exists();p.write_text(s)
for p in [p,D/'SU1423-working.json']:print(p,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
