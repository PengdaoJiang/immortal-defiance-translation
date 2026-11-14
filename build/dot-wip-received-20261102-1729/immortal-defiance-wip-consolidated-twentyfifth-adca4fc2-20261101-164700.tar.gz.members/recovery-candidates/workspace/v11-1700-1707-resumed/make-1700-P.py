from pathlib import Path
import json,hashlib
s=Path(__file__).resolve().parent;src=json.loads((s/'SU-001700.source.json').read_text());d=json.loads((s/'SU-001700.working.json').read_text());f=chr(96)*3
H=lambda b:hashlib.sha256(b).hexdigest().upper()
lock=lambda x:f'{len(x.encode())} B / {H(x.encode())}'
research=s/'20261101-su1700-three-surfaces.md'
text='''# SU1700 — two source surfaces and one personal name: three complete joints

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001700 P10, P38, P48; three complete English paragraphs, mandatory notes on P10/P48 and absent notes key on P38
formal_target: data/editorial/m5/local-20261101/v11-1700-1707/local-issues/producer/1700-three-interfaces-P.md
status: candidate awaiting root placement and my personal domain cmp; not frozen in scratch, not accepted

## Actual result and scope

I propose three full joints. P10 reads actual 轿子 in praise context as “favored child,” disclosing the literal sedan-chair competitor and conjectural 骄子. P38 proposes the whole personal name Yedao for 烨道, without inferred surname division, kinship or English semantic epithet. P48 reads actual 少卿 as a brief thought interval, disclosing the office-word and a possible thought-object reading. These are independent new local literary choices, not name-table extraction or invisible Chinese repair.

The complete 58-paragraph chapter has undergone my original drafting, full source/English paired self-check and separate continuous-English read. Only these three joints await distinct C/A; no whole-chapter literary acceptance is claimed. My self-checks do not replace that independent chain. Other units are not held by these proposals.

## Source and exact input

Actual heading: 第1710章 一缕魂. This is SU-001700, not chapter1700. Native current extraction 2026-11-01T13:25:55.714182Z; 58 paragraphs/3024 Chinese characters, lines104237–104295. Unit critical 826E01CB07125AD3912C66080DEB63787D82A59399E94895098A10FD7F49B5BE; anchor 1D284E964357412B695971739A4310C3E0FEAE82380610ACEBDBA4CAD6737FD7. Unit.patch_ids and every actual paragraph patch list were separately verified empty. No source discrepancy, witness or patch is invented.

I fully read all58 source paragraphs and the necessary last six of1699 at13:25:59Z. Preceding 玄阳之力 is not substituted for1700P1 九阳之力. “A Wisp of Soul” preserves the partial soul without identifying the woman.

'''
for i in [10,38,48]:
 p=src['paragraphs'][i-1];q=d['segments'][i-1]
 text+=f'## Object P{i}: complete proposed joint\n\nSource line{p["source_line"]}; diplomatic {p["diplomatic_sha256"]}; critical {p["critical_sha256"]}; patches {p["patch_ids"]}.\n\n> {p["zh_critical"].strip()}\n\n{f}text\n{q["en"]}\n{f}\n\nExact EN UTF-8 without terminal newline: **{lock(q["en"])}**.\n\n'
 if 'notes'in q:text+=f'Complete mandatory note:\n\n{f}text\n{q["notes"]}\n{f}\n\nExact notes UTF-8 without terminal newline: **{lock(q["notes"])}**.\n\n'
 else:text+='**The notes key is absent**, not empty. The entire naming carrier and that absence are proposed.\n\n'
text+='## Necessary neighboring Chinese, actually read\n\n'
for i in [9,11,36,37,39,40,41,46,47,49,50,51,52]:text+=f'P{i}: {src["paragraphs"][i-1]["zh_critical"].strip()}\n\n'
text+='''## Independent reasons and real alternatives

### P10: praise, vehicle, and inheritance

The crowd speculates; no omniscient narrator confirms a reward. “And then” keeps the ascending enumeration; the final ordeal is the Gift of the Ancient Ancestor; “could be called” retains evaluative 堪称. The speaker dares not imagine the gain and ends with a question. The assertion that no one has gained the inheritance is expressly legendary and time-qualified. I do not say the inheritance is already obtained or the drop makes Wang Lin biologically the Ancestor's child.

如此认可 makes a favored-person reading persuasive. “Favored child” is stronger than neutral recipient but weaker than “peerless genius,” which inserts an ability-ranking claim. “A favorite” is possible and less familial, but loses the 子-shaped personal image; “prodigy” also gives innate talent not established here. My child remains metaphorical within the crowd's excitement.

Actual 轿子 is a sedan chair. “He could be called a sedan chair” keeps the concrete object but makes him a conveyance without specifying who rides. A deliberately extraordinary vehicle metaphor remains possible; context does not logically disprove it. Expanding to “a vessel of the Ancient Ancestor” supplies an occupant relation and smooths the image more than the source allows. P chooses praise and acknowledges that the vehicle is absent from the narrative. A note is not proof that the source is wrong or that both readings become equivalent.

The dictionary confirms lexical possibilities, not authorial error. Jiào/jiāo differ in tone. I claim neither exact homophony nor an externally corrected witness. Inline “sedan chair [sic]” would foreground textual oddity and imply a firmer diagnosis; unannotated favored child would conceal the source conflict. The mandatory note interrupts the excited monologue and gives space to a rejected-but-live image. That cost is substantive and remains for C/A, not a rule that every unusual metaphor needs a note.

### P38: Yedao, not an inferred surname or Yemo

The vocative is immediately answered by the old man's official submission in P39. This supports personal reference, not a named Dao technique, an address to the bead, or a poetic “radiant way.” It does not establish biography, clan name, or whether the man is created from light rather than appearing through the curtain. The whole paragraph keeps the ruler's slow speech and gaze at the bead.

I propose a whole two-character personal name Yedao. The ordinary yè reading has official character support; dào is the ordinary 道 component. I do not present this fictional whole as an attested historical person. Exact current PERSONS item/form/entity/term/alias checks yielded no 烨道 boundary decision. This is bounded, not a whole-archive absence claim, and does not override precise positive prior evidence that C/A might find. I have no confirmed Ye-surname evidence; Ye Dao would assert a surname–given-name division not supplied here. Conversely, one-word Yedao selects a whole-name analysis and is not merely neutral typography: that substantive choice is why it enters local P.

“Radiant Dao” retains imagery but imports an overt philosophical/religious epithet into an ordinary summons, suggesting that the name explains a power or status. The window provides no such explanation. It remains a real alternative; I prefer a speakable atonal personal name to that new English honorific. Shared 烨 with Yemo proves neither kinship nor shared segmentation. Yemo's existing rule is not blanket permission for Yedao. No reader note is proposed: adding an etymology would enlarge rather than resolve the actual naming sentence. Absence of the note is part of the joint.

### P48: duration, a deputy official, and hesitation

The paragraph gives assent, rising, intended departure, visible hesitation, thought, another hand-clasp and renewed speech. The EN keeps these in order. “After a moment's thought” selects duration; it does not make him already depart and return, or think for an hour. The later report remains qualified by the State Preceptor's possibly-true/possibly-not warning, not a predestined death certified by the translator.

Actual 少卿 can designate a deputy official; 寻思了...后 can conceivably take that official as a thought-object. No separate such person is introduced in this window. That makes temporal 少顷 attractive but not logically compulsory. My narrative does not emit the office noun. The note states the discrepancy and retains the object reading without changing Chinese. The compiled dictionary also lists a wild-duck alias; no local bird cue supports importing an animal or a zoological subplot into the note.

“After considering the deputy official” keeps the lexical official but supplies a determinate person with no local identification. “After considering Shaoqing” manufactures a proper name. “After thinking” avoids a specified duration but still drops the office-word without exposing the reading. Deliberate literal strangeness is possible, but would disrupt the report more heavily and still require explanation. I choose brief thought plus an honest mandatory note. Qīng/qǐng differ in tone; no homophone or general 卿→顷 rule is claimed.

## Required external evidence

'''
text+=f'Research proposed at data/research/sources/reading-extracts/20261101-su1700-three-surfaces.md — **{len(research.read_bytes())} B / {H(research.read_bytes())}**. It retains the actual access window, five precise URLs, minimal attributed excerpts/paraphrases, read limits and the distinction between official character evidence and compiled dictionaries. Root placement and my personal cmp of both research and P precede independent review. No existing English novel or platform catalog was consulted.\n\n'
text+='''## Inherited necessary roots and exact reading bounds

Current reading wrappers select precise domain originals at Git340d9c4e502b9ae3a60f0f9593f50b4d82941674 through scripts.editorial_delta.read_evidence_selection. This turn's necessary full current item/selection/approved-name/chain fields and actual original rows were read13:27–13:30. Earlier valid whole-package adjudications are inherited with their real authors, not newly signed by me. Printed truncated unrelated history was not treated as a completed read.

* CULTURE.cultural-20261022 /43 NOM409: original2525413B/F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851; actual P-CU-item-index.tsv L45 carries later Third Impairment ellipsis and two/two/three distribution. P9 三损有三劫 is the Third Impairment's three ordeals, not the whole Three Impairments reduced to three. Current the Heavenly Dao remains distinct from the local split-soul construction.
* 0079 /60 NOM1283 Ancient Dao’s Threefold Spirit-Splitting and /72 NOM1982 Gift of the Ancient Ancestor: original2480558B/A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B. Complete P-n-item-choices.jsonl L61/L73 and C-BF-counter-review.md L218/L230 read. Complete effective remaining A read this turn: data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md,66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC. Threefold is not a single split into three bodies; later gift facts do not become this crowd's established knowledge. Current Impairment successors supersede old Loss vocabulary.
* MATERIALS /59 NOM1285 the Ancient Ancestor's soul blood; /109 NOM2259 Ancient-Lineage Firmament Blood: original1907906B/21382EF533CFEF30D4B27F6162E8309AC0BBF56484D29CB28BDB9391EB590BCE. Complete P-choices.tsv L68/L118 and neighboring ordinary-blood L117 read. Blood, blood essence, soul blood and named ordeal stay distinct. Nine ordinary drops plus one soul drop is not ten soul drops; the tenth historical soul drop is a different count. Inherited full A C34B1FC0D4CC714286F568A23AE7EA290EC1DF1CBEB4CFA33C5971DA2000DACD.
* PERSONS /75 NOM1166 Yemo, /87 NOM1273 Xuanluo: original3574418B/766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E. current-decisions.md L46/L51 actual read,82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478. Whole ancient names are not invented surnames; this does not preapprove new Yedao.
* TITLES /58/66/86/89/116: State Preceptor, Imperial Venerable, Great Heavenly Venerable, Venerables of the Nine Suns, State Preceptor of Daogu. Original4662757B/8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D. The Nine Suns collective applies when holders are meant, not to every 九阳术法 or nine physical suns. P1's compositional nine-sun power follows actual 九阳 without asserting pooled power of all nine holders or correcting preceding 玄阳. State Preceptor of Daogu is not automatically the early Immortal-domain holder; 皇尊 is political, not a cultivation rank. FORM297 is the Imperial Venerable of Daogu. Your Majesty follows actual 陛下. Valid full titles A7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6 is inherited, not earlier returned C01 vocabulary.
* ORGANIZATIONS current Daogu/Jigu/Shigu lineages, Daogu Clan and School of the Seven Ways: original2899365B/52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16. Actual G06 and bounded use-review distinguish royal lineages from god/yao/devil bodily branches. M3-organizations-20261007-complete/producer.md L44 and use-review.md L281 additionally read13:38:02Z: later political Immortal Clan may share English without proving total membership identical to NOM833, or absorbing NOM3380's separate escapees. No new clan ontology is proposed.
* PLACES /146 NOM1226 Xiangang Continent, /152 NOM1286 Sky City: actual world/city owners, not all floating cities or just the Immortals' territory. Original5497456B/D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948. Complete current /149 NOM1248 original-P operation actually read13:37:34Z: embedded P L316 expressly selects the Abode World, allows an actual first explanatory sentence, distinguishes individual abodes and the Seven Ways head's single abode. I restored still-unfrozen1700P57 from cavern world to Abode World. This is current-root inheritance, not a source repair or global naming change. Root was separately notified of my known prior1674P49 same-root seam; the fresh draft does not conceal it. Full inherited places A4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93 remains effective.

These are necessary inherited dependencies and transparent neighboring decisions, not a demand that this C/A reapprove all58 paragraphs or whole packages. A genuine interface conflict must be resolved in its complete carrier, not evaded through lowercase or apparatus.

## Completed original self-check; pending local boundary

First58-paragraph draft physically written2026-11-01T13:36:24.831719Z. Full paired source/English reading13:36:39Z checked every paragraph, dialogue continuation, counts, conditions, source surfaces and disclosure. In the unfrozen working draft I replaced misleading P13 “meant far too much” with “was of immense significance,” refined P48's note from an overgeneric junior rank to “can denote a deputy court official,” and restored the current Abode World atP57. No frozen carrier or Chinese byte was overwritten.

Separate continuous-English reading of all58 paragraphs and title completed13:38:09.102665Z. It preserves public astonishment, sudden palace violence, the hesitant supplementary warning and the final return to Wang Lin. Repeated unnamed imperial-robed attribution does not prematurely disclose a personal name. Neither the woman nor the white-haired figure is identified. Foreknowledge is reported as uncertain, not a guaranteed prophecy. The servants' deaths are not softened into mere injury; the ruler's calm expression does not erase the destructive anger.

Native validate_translation_units returned valid,58/58coverage,58nonemptyEnglishsegments,titlepresent,noerrors/no warnings, validation_onlytrue, entry_authorizedfalse, production_authorizedfalse at13:38:22Z. This verifies structure, not independent literary approval. Only root can install the eventual whole unit after actual local closure and final-byte confirmation. I have written no formal repository output.

'''
text+=f'Working whole JSON: **{len((s/"SU-001700.working.json").read_bytes())} B / {H((s/"SU-001700.working.json").read_bytes())}**. Native QA: **{len((s/"qa-SU1700.json").read_bytes())} B / {H((s/"qa-SU1700.json").read_bytes())}**. These locks preserve original completed work, not an instruction to consume scratch as formal P. The final production note and final unit follow actual C/A closure.\n'
(s/'1700-three-interfaces-P.md').write_text(text)
for p in [research,s/'1700-three-interfaces-P.md']: print(p.name,len(p.read_bytes()),H(p.read_bytes()))
