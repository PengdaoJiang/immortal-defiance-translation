import json,hashlib
from pathlib import Path
R=Path('.'); D=Path('[historical staging path omitted]'); p=D/'SU1424-working.json'; d=json.loads(p.read_text())
src={int(z['paragraph_id'][-4:]):z for l in (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open() if (z:=json.loads(l))['source_unit_id']=='SU-001424'}
d['segments'][9]['en']='An immense shock wave, mixed with countless fragments of rock, surged skyward amid the continuing collapse and thundered out in every direction.'
d['segments'][25]['en']=d['segments'][25]['en'].replace('Illusory-looking fire','Insubstantial flames')
d['segments'][34]['en']=d['segments'][34]['en'].replace('Fengtian clansman’s','burly man of the Fengtian Clan’s')
# Avoid the cumbersome stacked possessive while keeping the source's explicit burly man.
d['segments'][34]['en']='At the sight, the pupils of the burly man of the Fengtian Clan contracted sharply. His mind jolted, and a deep dread stirred within him.'
d['segments'][42]['en']=d['segments'][42]['en'].replace('the Fengtian clansman’s shoulder','the shoulder of the burly man of the Fengtian Clan')
notes={15:'The source writes 如天狼吞月一把, ending with 一把 (“a handful/a grasp”), not the usual comparative 一般 (“like/as”). The English reads the whole expression as a simile, supported by 如 (“like”) and the wolf’s opened jaws; it does not correct 把. The heavenly wolf is retained as an image, without identifying it as a particular star, deity, or named technique.',17:'The source writes 龟甲一处, with 处 (“place”), not 出 (“emerge”). “As the shell appeared” follows its explicit appearance in the preceding paragraph. A spatial reading, “at the shell’s location,” is also possible, but would organize the light around a place rather than this moment of emergence. The written 处 is not corrected.',39:'The source writes 地方的修为 (“the cultivation of the place”), not 对方的修为 (“the opponent’s cultivation”). The English takes the feared treasures and scheming, and the preceding thoughts about Wang Lin, as grounds for referring to the opponent here. The literal place-reading remains a competing reading; the Chinese is not corrected.',50:'“Three-soul life” retains the source’s 三魂之命. The girl attributes her survival to this property of the Fengmie Clan, and the narration says she has just died once. The phrase may suggest three lives or life sustained by three souls, but this passage does not explain a one-to-one mechanism or guarantee unlimited revival. It is not identified here with a separate three-hun-and-seven-po doctrine.',52:'The source writes 提放, not the usual 提防 (“be on guard”). The English takes vigilance as the sense in this warning after an ambush, especially as she immediately questions the purpose of the escape route. The two written graphs are retained in this note rather than silently corrected; a literal “raise/release” reading is possible at graph level but does not itself specify what is to be raised or released here.'}
for n,v in notes.items():d['segments'][n-1]['notes']=v
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
s='''# SU1424 — five local complete source-surface objects

Actual producer `/root/resume_1307_1314_drafts`; M5, 2026-10-30 22:31 UTC. Proposed formal domain `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/producer/1424-five-surfaces-P.md`. Five complete paragraphs P15/P17/P39/P50/P52, each with its entire mandatory note. Root placement and my exact domain confirmation precede independent C/A. This is not whole-unit approval, a Chinese correction, or a global naming revision.

All 57 generated Chinese paragraphs personally read 22:20; complete draft 22:23:47, complete paired bilingual author pass 22:25, separate uninterrupted continuous-English reading 22:28:37. Ordinary P10/P26/P35/P43 refinements and these five complete joint carriers/notes subsequently locally read. The full author checks remain valid; only the five actual interfaces await independent judgment.

## Source and exact inherited boundaries

Generated `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, 80836528 B / SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. Unit critical `725796665B6C8584D451B6987F7F06C4B3558E0AE82331B46F6ABDA7AF9C4CA2`. Actual declared chapter 1435 王林的伏击！！, stable SU-001424; title Wang Lin’s Ambush!! is ordinary full-title translation, not renumbered to 1424. Source metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`; unit source-anchor field `D829654582F75E35BE7C5F2E362E81E4F9FF84CF6D9D9AD504024B063D869D870` is not asserted as a heading-only hash. The exact actual metadata field is checked below before handoff.

Personally inherited/read applicable current roots through `data/nomenclature/batches/attempts/M3-N2N4-20261011-<FAMILY>.cultural-20261022.producer.reading.json` and their matching current adjudication originals:

- ORGANIZATIONS /79 NOM-001133 Fengmie Clan, full meaning/selection/design/current A, P2899365 B / `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`, A175551 B / `F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`. The current clan root does not by itself settle the new actual 三魂之命 wording. Real girl, older stolen-blood elder and later ritual membership are not collapsed into a biologically uniform race.
- Same ORG /100 Fengtian Wolf Clan and its specifically controlled Fengtian Clan short are used in neighboring prose. Exact retained `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md`, SHA `9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`, personally read L61/L65; L61 records Fengmie ritual membership and three lives in later actual context, not proof of an unstated mechanism in this girl's sentence. L65 expressly distinguishes clan/member forms from independently named beasts or arts. Thus 天狼 here is not automatically the Fengtian Wolf head or a global species.
- OTHER /36, current original P1405264 B / `32202908C1388C2217375D6D8CD060FD5E4B370FEA8269171DD8C570E5984F20`, current A `99B699A52B122948C61166EA12C6F57FC3655EA999BC7835A28184BF44881F9A`: actually read only as a boundary, not applied. Its three hun souls/seven po souls concern the Seven-Colored Immortal Venerable's particular division. This Fengmie girl's 三魂之命 is not certified as that structure. Bounded actual-root lookups did not yield this exact new phrase or 天狼吞月 as a ready accepted head; that is not an exhaustive claim that the project or Chinese tradition contains no relevant source.
- Current ABILITIES /28 immaterial fire and /24 supernatural power(s), current P1550878 B / `2B8F45C8A6AFCBCB0C89209A99EC96185AD746B36D2B661FF44D7B6345480955`, A122917 B / `11E33E1183839C29697B297ED07A91F00F7464AA6BB316D93889CA052232BB75`; retained old `data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-inherited.md`, SHA `F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412`, L851 actually reread22:21, explicitly this girl's sealing risk and the ambush. That neighboring root supports retaining the combat sequence, not accepting any of these five new lexical decisions. No external doctrine or star identification is asserted.

## Exact complete joint objects

'''
# Correct the provisional metadata spelling above to the actual recorded field.
s=s.replace('D829654582F75E35BE7C5F2E362E81E4F9FF84CF6D9D9AD504024B063D869D870','D829654582F75E35BE7C5F2E362E81E4F9FF84CF6D9DAD504024B063D869D870')
s=s.replace(' The exact actual metadata field is checked below before handoff.','')
for n in [15,17,39,50,52]:
 z=src[n];e=d['segments'][n-1];s+=f"### {z['paragraph_id']}\n\nCritical SHA256 `{z['critical_sha256']}`.\n\nComplete Chinese:\n\n{z['zh_critical'].strip()}\n\nComplete proposed en:\n\n{e['en']}\n\nEntire mandatory segment.notes:\n\n{e['notes']}\n\n"
s+='''## Necessary neighboring source

'''
for n in [14,16,18,36,37,38,40,41,43,44,45,47,48,49,51,53]:s+=f"{src[n]['paragraph_id']}: {src[n]['zh_critical'].strip()}\n\n"
s+='''## Actual alternatives and chosen limits

### P15: comparison, not a new named celestial object

如 positively introduces comparison. An enormous wolf with opened jaws is lunging at Wang; the devouring motion and moon-image are explicit. The comparative reading remains well supported even though the closing 一把 is not the expected 一般. I retain heavenly/wolf/moon rather than replacing the image with an ordinary ravenous animal. I do not infer that Wang literally becomes the moon or that a particular eclipse, star, deity or technique has been identified.

A graph-literal “like a heavenly wolf swallowing a handful of moon” is a real semantic experiment, but it redistributes 把 as a measure of an unstated quantity of moon, changes the written order, and sits awkwardly beside the whole open-mawed swallow. “A grasp” could suggest snatching, yet the source supplies a mouth rather than a hand. One might instead omit the terminal oddity in an ordinary simile without note; I reject silent normalization and retain the actual graph and comparison judgment in the entire note. A culture-based Sirius or eclipse label may have possible broader relevance, but none is established at this anchor by the actually read materials; absence of identification here is not a universal cultural exclusion. A different role may challenge the literal heavenly-wolf phrasing on actual evidence.

### P17: temporal emergence versus place

P16 expressly says a tortoise shell immediately appeared before Wang. P17 continues with 这龟甲一处 and then its light, illusory transformation and swelling. “As the shell appeared” connects that repeated demonstrative with the immediate prior emergence, not an independent invention of a shell or a Chinese patch. The following light extends ten thousand zhang and pierces all directions, like swords; it is not only a local spot or ten thousand distinct rays. The shell's becoming illusory is a process, not proof it was always fake; P18 supplies its identity as the Ancient Soul Restriction.

“At the shell's location” is a real literal/spatial competitor for 一处. It could begin a description of light concentrated at that point, then expanding. It is not grammatically or cosmologically impossible, and the surrounding emergence does not prove that the author wrote 出. I prefer the temporal continuity because the actual preceding appearance immediately supplies the event repeated by 这 and the ensuing transformation; the spatial version adds an organizing locative relation not explicit as 在 in the received clause. The whole note keeps this choice and its rival visible. Prior 1419 处/出 adjudication is not claimed to accept this different actual sentence.

### P39: opponent, without erasing the place-reading

P36–38 are the pursuer's thoughts about Wang's concealment of fire and sword, calculation and choice of victim. P39 continues 他的忌惮 and opposes cultivation to the limitless treasures/means and deep calculation of that same opponent. P40 immediately distinguishes Wang's own true reasons from the man's partial interpretation. This is positive referential support for opponent's cultivation, not just similarity of 地 and 对. It retains the contrast between raw realm and tactics, rather than upgrading Wang's realm or making the man's interpretation omniscient.

“The cultivation of the place” or “the local cultivation” is the direct graph-based competitor. It could in principle evoke the region's cultivators or the cultivated forces in that place, and is not discarded merely because places normally lack personal cultivation. But that reading would switch from the one opponent being analyzed to an unstated local collective or location's power and then back to personal stratagems, with no such collective introduced here. “His cultivation” avoids stating the referent but still suppresses the actual 地方 problem; it would not remove the interpretive responsibility. I choose the contextual opponent reading with the full note rather than silently rewriting 地方 or making its rival impossible.

### P50: a three-soul life, not a guaranteed system diagram

三魂 and 命 both matter. The present complete carrier gives the girl a conditional claim about what would have happened without her clan's property, while the narration says she died once. P43–45 supplies the concrete horror: a through-head wound, eyes briefly emptied, recovered light, healing and a permanent scar. Keeping “three-soul life” deliberately leaves a slightly unusual compound, preserving both source components rather than turning the scene into painless immunity or an externally defined afterlife doctrine. Her composed appearance and terrified mind remain simultaneous; neither this nor her seductive smile proves fearlessness.

“Three lives” is a strong, readable alternative, reinforced by the retained organization's later three-lives account. It would sharpen the death/recovery function but drop the present explicit souls and could imply an exact remaining-life count that this sentence does not state. “Life sustained by three souls” explains the noun relation fluently but adds the causal mechanics sustained by; “three souls” alone drops 命. A sound-based technical name would obscure transparent source components without a demonstrated need. The selected phrase is not lowercasing to evade a new term: this actual concept and its whole carrier/note are expressly submitted for independent C/A. Later ritual membership is not imported as a new biological claim here; no fixed mechanism, seven po, separate Seven-Colored identity, unlimited revivals or remaining two lives is asserted.

### P52: vigilance at 提放

The girl has just been killed once by a concealed sword; her hand still trembles. She demands continued pursuit, then warns about his cunning and suspects the escape direction has a purpose. These actual propositions positively support taking precautions against everything, not merely a character's unrelated action of lifting or releasing. The precise northeast distance remains her report and is not treated as a scientific coordinate system. The tentative route interpretation remains may, broken recognition remains unfinished, and only P53 names the graveyard.

提/放 can literally suggest raise/lift and release/put down. Such a rendering is a real graph-level competitor, but this received sentence supplies no object of physical lifting or releasing, no instruction to drop equipment, and no balancing alternating actions. “Everything must be considered” is more neutral yet removes the precautionary force inferred from the immediate danger. I choose “be on guard against everything,” while the entire note keeps 提放 and its literal limit. No silent substitution with 提防, no categorical claim that graph-literal language is impossible, and no inference that every future attack can now be prevented.

## Handoff

Judge only the five exact complete English carriers plus their five whole notes and the real alternatives above. Do not accept a clipped token detached from its sentence or treat the note as a loophole that automatically validates the proposed reading. Current nomenclature roots stay in force with their limitations; no new global equivalences are proposed. The other 52 paragraphs and the actual title have completed author checks, not independent M5 approval. Root alone places and dispatches; until my formal-domain byte confirmation this remains an unfrozen scratch proposal. Continue 1425–1426 and unrelated ready units. No English editions, new external-origin assertion, Chinese patch, M6 or M7.
'''
p=D/'1424-five-surfaces-P.md';assert not p.exists();p.write_text(s)
for q in [p,D/'SU1424-working.json']:print(q.name,len(q.read_bytes()),hashlib.sha256(q.read_bytes()).hexdigest().upper())
