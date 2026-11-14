from pathlib import Path
import json,hashlib
r=Path(__file__).parent
H=lambda b:hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest().upper()
research='''# SU1525 P23 — 法輪 correspondence sources

Actual reader/producer `/root/resume_1331_1338_drafts`; accessed 2026-10-31, 13:24–13:25 UTC. Intended permanent note `data/research/m5/local-20261031/1525-dharma-wheel-P-sources.md`. No existing English novel edition or platform catalog used.

## W1 — Chinese lexical range

[MOE Revised Mandarin Chinese Dictionary, 法輪](https://dict.revised.moe.edu.tw/dictView.jsp?ID=33695&la=0&powerMode=0), actual entry body lines 29–35 read. It explains the wheel metaphor for Buddhist teaching and also records a Daoist use connected with pure, tranquil teaching. This supports a real cultural word, not an exclusive Buddhist identification of every fictional wheel. It does not establish the novel's direct borrowing, doctrine, sect affiliation, wheel geometry, or the identity of its wielder.

## W2 — professional English correspondence

[DILA glossary search, 法輪](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E6%B3%95%E8%BC%AA&utf8=%E2%9C%93), actual leading entries lines 4–132 read, not the entire concordance. The Digital Dictionary of Buddhism entry gives “wheel of the Dharma”; the Kumarajiva Lotus glossary gives “the Dharma-wheel”; the Soothill/Hodous entry gives Wheel of Law. These support the professional correspondence while leaving a genuine choice among English forms. They do not resolve this scene's magical mechanism or prove it is a ritual object.

## W3 — material professional usage

[Metropolitan Museum of Art, Dharma-wheel pilaster, 2008.503](https://www.metmuseum.org/art/collection/search/75200), title, description lines 22–29 and object details lines 60–68 read. The museum uses Dharma-wheel for a Buddhist teaching-wheel motif. That attests the English form, not this novel's particular seven-colored apparition, its spoke count, lions, artistic provenance or an actual pilaster.

## Application and limit

The source itself calls the rotating light formation 法轮. Proposed **Dharma wheel** retains that cultural image in a fictional supernatural display without requiring doctrinal identity. **magical wheel** would keep a clear genre function but strip the marked cultural noun; **wheel of the Law** preserves another professional route while risking a modern legal reading. Neither non-Buddhist surroundings nor lack of an exact mythological identity automatically disqualifies the attested correspondence. No explanatory reader note is proposed: the body supplies a wheel of light, and the plot requires no newly taught doctrine.

This note supplies no whole-term precedent for 道圣. That separate source term remains unexplained in the madman's speech; its complete P retains uncertainty and a short disclosure note.
'''
p=r/'1525-dharma-wheel-P-sources.md';p.write_text(research);rb=p.read_bytes()
src=json.loads((r/'SU-001525-source.json').read_text()); ens=(r/'SU-001525-en.txt').read_text().strip().split('\n\n')
texts={23:ens[22],35:ens[34]}
notes={23:None,35:'The madman uses daosheng (道圣, literally “Dao sage”); the term is not explained here.'}
parts=[f'''# SU1525 — two bounded cultural/name carriers

Actual producer `/root/resume_1331_1338_drafts`, same continuing P; 2026-10-31. Proposed permanent `data/editorial/m5/local-20261031/v10-1524-1531/local-issues/producer/1525-wheel-daosheng-P.md`. Root placement and my byte confirmation precede freeze. This is not a complete chapter acceptance or a detached headword approval.

Necessary research: `data/research/m5/local-20261031/1525-dharma-wheel-P-sources.md`, {len(rb)} B / `{H(rb)}`. The source is generated `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. Both paragraphs have no patches. All SU1525 Chinese and the complete first English draft have been read; the whole-chapter English reread is not yet complete at this P's composition.

## P23 — real cultural image, not a new sect claim

The madman boasts that his brother drove the woman's husband away, solicits her, then demonstrates seven-colored light that dimly forms a huge 法轮. I propose **Dharma wheel**, an actual professional correspondence supported by the retained MOE/DILA/Met sources, as a cultural image adapted into this magical scene. It is not a newly capitalized artifact title, a Buddha identification, Buddhist allegiance, a doctrine demonstration or proof of a specific historical motif. No shape beyond a wheel, no spokes, ornaments or material object are added.

**magical wheel** is a viable plainer alternative: it makes the supernatural context legible but weakens the marked cultural noun. **wheel of the Law** is professionally attested too and preserves the law/teaching metaphor, with a more legal English ambiguity. **falun** would preserve sound and opacity, not automatically solve meaning or naming responsibility. The presence of Daoist/cultivation imagery is not itself evidence against the cultural rendering. The body remains a huge rotating formation of light, with a roar, not a tangible ritual implement. No reader note is needed for plot comprehension; no absence of note is used as an exemption from review.

The existing **little lady of Seven Colors** is inherited from exact persons `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md:123`, SHA `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`, together with the current PERSONS item/A binding and original A `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1`. The exact row explicitly covers mad speech in 1525–1534; I read that row and the whole original A. English adds no actual wife-name or early spouse identity not present in this paragraph. “come to me instead” carries the sexual/partner proposition without pretending a marriage ceremony is stated. The husband's expulsion is the madman's claim, not an omniscient biographical ruling. **seven-colored arts** remains descriptive plural for 七彩之术, not wholesale renaming of a separately owned technique.

## P35 — unexplained 道圣, genuine interpretive cost retained

This source says 道圣. My finite exact-string check in the generated corpus found this independent whole occurrence; other hits within 天门道圣女 or 第五道圣旨 do not explain it. That is a bounded lexical observation, not a proof of no cultural or historical precedent. Current PERSONS/TITLES/TECHNIQUES selections and the term table yielded no applicable complete naming choice in the checked range. I do not silently correct it to 道灵 or another item, and I do not claim to have proven an authorial typo or established the intended referent.

I propose **a Dao Sage**, with the mandatory short note below. This follows the visible 道＋圣 construction and his extravagant worth-comparison; it selects a person-like sage/title reading and thus is NOT neutral about ontology. It does not create a cultivation stage, identify a known sage, claim Confucian/Daoist sainthood, or certify that his blood is objectively worth more. **a Dao Saint** is a real competing cultural rendering: Saint can retain extraordinary sacred eminence, but may lead an English reader toward formal canonization, which this context does not establish. That risk is not a prohibition. **daosheng** would avoid a definite sage/saint choice and leave the unclear referent more opaque; it would also lose the immediately intelligible 圣 element. **a sage of the Dao** is a more explanatory possible rendering, but it implies a fuller relation than the bare compound. The chosen capitalized compound reads as an unexplained category/title in his speech, not as an approved global rank.

The note discloses the actual written form and absence of explanation; it does not undo the person-like choice, make the body lossless, or permit an otherwise unsound reading. The P asks the independent C/A to judge that tradeoff and the entire single-line carrier. No missing complement is invented; no Chinese patch or global table change is proposed.
''']
for n in (23,35):
 x=src[n-1]; t=texts[n]; note=notes[n]
 parts.append(f"\n## Complete SU1525 P{n} carrier\n\n`{x['paragraph_id']}`; recorded source line {x['source_line']}; critical SHA256 `{x['critical_sha256']}`; patch_ids {x['patch_ids']}.\n\n> {x['zh_critical'].strip()}\n\n> {t}\n\nEnglish SHA256, no terminal newline: `{H(t)}`.\n\n")
 if note:parts.append(f"> {note}\n\nMandatory note SHA256: `{H(note)}`.\n")
 else:parts.append('Reader note: **none**.\n')
parts.append('\nOnly these two complete carriers and their exact note/null are submitted. Five personal/household-name carriers are separately locked under 1525-1527-madman-names-P.md; neither chain pre-accepts the other.\n')
p=r/'1525-wheel-daosheng-P.md';p.write_text(''.join(parts));
(r/'culture-carriers.json').write_text(json.dumps({str(n):{'english':texts[n],'note':notes[n]} for n in texts},ensure_ascii=False,indent=2)+'\n')
for p in [p,r/'1525-dharma-wheel-P-sources.md']:print(p.name,len(p.read_bytes()),H(p.read_bytes()))
