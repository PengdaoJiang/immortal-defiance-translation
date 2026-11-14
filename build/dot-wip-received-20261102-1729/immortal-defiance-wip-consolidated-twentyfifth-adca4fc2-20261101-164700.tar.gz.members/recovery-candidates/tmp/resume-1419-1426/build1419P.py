from pathlib import Path
import json,hashlib
repo=Path('.');r=Path('[historical staging path omitted]');f=r/'SU1419-working.json';d=json.loads(f.read_text());ns=[1,13,14,17,22,32,33,48]
d['segments'][21]['notes']='The critical text writes 地字一处, with 处 (“place”), not 出 (“come out”). “At the word ‘earth’” links the land’s appearance to the spoken sequence in P21–23, without asserting a written glyph or establishing a correction of the Chinese.'
d['segments'][47]['notes']='The critical text writes 不在瓦解, with 在 (“be at/in”), rather than 不再瓦解 (“no longer disintegrate”). The English reads the blood-soaked land as ceasing to crumble, following the interrupted collapse and its subsequent ascent to seal the vortex. This does not establish a Chinese correction or mean that its existing cracks disappear.'
f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
s={}
for l in (repo/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 x=json.loads(l)
 if x['source_unit_id']=='SU-001419':s[int(x['paragraph_id'][-4:])]=x
pre='''# SU1419 — two written surfaces and bounded ordinal title uses

Actual producer `/root/resume_1307_1314_drafts`; M5 only. Proposed formal target `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/producer/1419-surfaces-and-generations-P.md`. Root placement followed by my exact-byte domain confirmation required before C/A. This proposal covers eight complete paragraphs, with entire actual notes only on P22/P48; the six ordinal-title carriers have no proposed public note. No source correction, global new owner or whole-unit independent acceptance.

All61 generated source paragraphs and the heading were read, full61 drafted, complete bilingual comparison finished21:10:49 and independent continuous-English reading21:11:25. P14's final phrasing and these two complete notes were separately reread. Valid whole-unit author checks are not dependent on immediate acceptance of these eight local objects.

## Exact inputs and actual limits

Generated heading **第1430章 伞开灭世！！**, unit SU-001419, critical SHA256 `C301246FF6BEB4E5C7B1F671C4EB0353547912C821FFED79604AA1872781EDC4`,61 paragraphs, no patch. Source originals: `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; same-domain `source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. Critical text history SHA256 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`.

Actual current item meaning/selection/selected-design and complete applicable item A read: SPECIES.cultural-20261022 /99 **Vermilion Bird source spirit**; OTHER.cultural /53 **one's own Vermilion Bird spirit**; ORGANIZATIONS.cultural /244 **Sacred Vermilion Bird Clan**, with source-bound short **Vermilion Bird Clan**; TITLES.cultural /79 **Sixth Vermilion Bird** only in its actual scope, plus earlier actually read Ancestor and Ruling Venerable roots. Current reading views are the corresponding `data/nomenclature/batches/attempts/M3-N2N4-20261011-<FAMILY>.<stem>.producer.reading.json`, with actual A at `...<stem>-adjudication/adjudication.json`. SPECIES original P `ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA`, A `3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3`; ORGANIZATIONS original P `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`, A `F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`; TITLES original P `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D`, A `3D8D169E8DA9B892C0D419852AD672191B70D2A13220A31CBE04AD12C67D306C`.

For clan wording I personally read original `data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/P-choices.tsv` L35, SHA256 `685E8A2A2B70E01622DDF3DF75A6D0B025D3959BD62801297A3E899B39EEEFB7`, and its complete original `adjudication.md`, SHA256 `556C6708258D14399FDE547328855D4F26CC558C057AABDEFDAF9761F7A03BBC`, explicitly at Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` through the evidence reader. Same-domain `P-use-review.md` L78 and `use-adjudication.tsv` rows630–632 expressly cover1419P14/P33/P58: ordinary族 form has no added Sacred; the summoned real bird is not the cultivated personal bird; P33 is Wang's analysis, not a membership certificate. No School/lineage/clan merger.

The bounded current TITLES head/form inquiry did not locate exact First/Second/Third expressions. Root supplied the exact1401 independent C as a locator, not this chapter's A. I read it and actual current0079 /87–88 plus their A: /87 concerns Third Step, /88 Fourth Vermilion Bird Awakening. These are not generational offices and cannot be used as an ordinal-title proof. TITLES79's Sixth is likewise not automatic authority for first/second/third actual identities. No full-history scan or claim of global absence follows. Root has directed that if no precise inherited edge is known, the actual plain ordinal uses should be submitted together here rather than inventing a dossier per generation.

## Literary choices and genuine alternatives

### Plain generational labels, six complete carriers

P1 expressly says 一代朱雀 and 三代孽雀; P13/P14/P17/P32 repeat the first-generation figure, while P33 says 二代老祖. I propose **First Vermilion Bird**, **Third Vermilion Bird** with the explicit disparaging **wicked**, and **Second Ancestor**. These ordinals represent the written 代 sequence, not numbers of awakenings, cultivation Steps, the first actual bird ever created, bloodline depth or a newly invented rank. The First is the giver/strategist with a homeland; the Third is the killing target; the Second is the teacher Wang believes has helped him. The source supplies these distinct local roles. Nothing derives their identities from the current Sixth title or from the bird's fourth awakening.

**First-generation Vermilion Bird / third-generation Vermilion Bird / second-generation Ancestor** are genuine, more explicit alternatives. They retain 代 transparently but are heavier under repeated mention and can suggest literal biological cohorts. The compact title-like ordinals are natural in this already established succession context and keep those separate figures readable; the alternative is not forbidden. **First Patriarch / Second Patriarch** would compress the bird title and potentially import a patriarchal institutional role not written, so I retain the existing Bird and Ancestor heads. **Wicked** preserves 孽's condemnation instead of neutralizing 三代孽雀 into a polite title; **renegade** is plausible but adds a specific rebellion interpretation, while **illegitimate** could add a birth claim. None of those implications is declared impossible in the broader story, only unnecessary here.

No public explanatory note is proposed for the ordinals: the English directly gives the locally written sequence without asserting a speculative origin or surname. Their acceptance must still be an actual use decision on these six complete paragraphs. The First's facial resemblance to the living source spirit remains resemblance, not identity; his only feather does not mean his body has only one feather. P32 Wang's understanding and relative inferiority stay in his immediate perspective. P33's `must have` remains his inference about the Second's help.

### P22 处/出

The source writes 地字一处, not 地字一出. I choose **At the word “earth”**, linking the appearance of land to the spoken sequence: P21 explicitly has him utter earth/water/fire/wind, P22 follows with water rising, and P23 says fire leaves his mouth and wind is voiced. That gives an affirmative temporal/utterance basis without requiring a written magical glyph or a newly described location. The English does not reproduce a separate “place” component in this phrase; the entire note acknowledges the written 处.

**At the place of the character ‘earth’** would retain a locative reading, and a magical setting does not make a glyph-location interpretation impossible. But no written character or placement act is locally described, and that reading introduces a specific glyph-site relation beyond the spoken sequence. **As ‘earth’ came out** is fluent and context-supported but sounds as though the text had already been repaired to 出. I prefer the compact temporal phrase plus transparent note. No Chinese correction or general 处/出 equivalence is asserted.

### P48 在/再

The text writes 不在瓦解. The land has begun to crack and is about to disintegrate; blood mist soaks it, it rises again, and P49 still describes a fissured mass that successfully seals the vortex. I choose **ceased to crumble** for this interruption, without making the cracks heal or the land indestructible. The process stops here; the source does not announce permanent invulnerability.

**Was not disintegrating** can retain a state reading of 不在 without separately claiming a 再 emendation, and is a viable alternative; the transition under 立刻 and the preceding near-collapse support the more dynamic `ceased`. **Was no longer disintegrating** is also viable but corresponds more visibly to the unwritten 再. A bare locative `was not in disintegration` is interpretable but needlessly unidiomatic, not intrinsically more faithful. The actual note records 在/再 and the limited process reading. Neither this reasoning nor the note establishes a changed Chinese witness.

## Complete proposed objects
'''
t=pre
for n in ns:
 x=d['segments'][n-1];z=s[n];t+=f"\n### SU-001419-P{n:04}\n\nSource paragraph SHA256 `{z['critical_sha256']}`.\n\nComplete Chinese:\n\n{z['zh_critical'].strip()}\n\nComplete proposed en:\n\n{x['en']}\n\nEntire actual segment.notes:\n\n{x.get('notes','None proposed.')}\n"
t+='''
## Narrow disposition requested

Please independently counter-review all eight full paragraphs and the two entire actual notes, then have a distinct A dispose of the effective local combination. Naming roots, meanings and actual contexts are not accepted merely by capitalization, transparency or my full-unit self-checks. No future other-generation use is licensed by this scope. Current source spirit/personal spirit/clan distinctions remain in their exact applicable scope; no phoenix substitution or ontology merger. Other53 paragraphs retain their completed valid author checks and are not reopened by this local proposal. Root alone places, dispatches and installs. No English edition, source rewrite, M6/M7 or formal termbase change.
'''
p=r/'1419-surfaces-and-generations-P.md';p.write_text(t)
for q in [p,f]:print(q.name,len(q.read_bytes()),hashlib.sha256(q.read_bytes()).hexdigest().upper())
