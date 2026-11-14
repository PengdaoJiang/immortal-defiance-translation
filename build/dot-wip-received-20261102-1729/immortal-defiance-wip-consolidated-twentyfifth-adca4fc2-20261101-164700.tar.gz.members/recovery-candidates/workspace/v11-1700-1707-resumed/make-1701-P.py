from pathlib import Path
import json,hashlib
s=Path(__file__).resolve().parent;src=json.load(open(s/'SU-001701.source.json'));d=json.load(open(s/'SU-001701.working.json'));p=src['paragraphs'][45];q=d['segments'][45];f=chr(96)*3
H=lambda b:hashlib.sha256(b).hexdigest().upper()
L=lambda t:f'{len(t.encode())} B / {H(t.encode())}'
t='''# SU1701 P46 — twenty-four, the brow, and the stars: complete joint

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001701-P0046 complete English paragraph and complete mandatory note only
formal_target: data/editorial/m5/local-20261101/v11-1700-1707/local-issues/producer/1701-twenty-four-surface-P.md
status: candidate awaiting root placement and personal domain cmp; not frozen in scratch, not accepted

## Proposed result

I propose “the purple glow of his twenty-four stars deepened” in the full paragraph below, with a mandatory note exposing actual 二十四颗眉心. I retain twenty-four and the intensifying purple, refer back to the already described stars, and do not put all twenty-four at his brow or give him twenty-four brow-centers. This is a real contextual choice with a real cost: the narrative omits the local brow-location word and supplies stars, while the note keeps the source's wording visible. It is not a Chinese correction or a claim that annotation makes the reading neutral.

Only this joint awaits independent C/A. The other54 paragraphs and actual title have completed my full production checks; they are not assigned to the reviewers or given whole-chapter acceptance through this local choice. Other units do not wait for this issue.

## Exact source and actual reading

Actual heading 第1711章 古道逆, SU-001701/V11,55 paragraphs/3108 Chinese characters, lines104298–104353. Unit critical DD456825D090AACEC6DA695ADABE1AAF88425AFC60FBF33A633B4919484EAAAE; source anchor4C56833DDBA75CDC1A5952B1779DB19C9E6C3217FCA6F7DA97BCE977BF28C07D. Native extraction13:25:55.714182Z. Unit.patch_ids and every paragraph's patch list are separately empty. No Chinese edit, replacement witness or altered source segmentation is proposed.

All55 source paragraphs were actually read13:48:47Z. P1–20 distinguish ordinary blood, inherited bloodline and soul blood. P21–26 distinguish unconscious original body, still avatar and the new hazy dream. P35/P42 explicitly locate the stars. P45–47 place the disputed sentence inside a demand for Yemo's arm, its resistance and eventual incorporation.

'''
t+=f'P46 source line{p["source_line"]}, diplomatic{p["diplomatic_sha256"]}, critical{p["critical_sha256"]}, paragraph.patch_ids{p["patch_ids"]}:\n\n> {p["zh_critical"].strip()}\n\n## Complete proposed English\n\n{f}text\n{q["en"]}\n{f}\n\nExact UTF-8 without terminal newline: **{L(q["en"])}**.\n\n## Complete mandatory note\n\n{f}text\n{q["notes"]}\n{f}\n\nExact UTF-8 without terminal newline: **{L(q["notes"])}**.\n\n## Complete necessary neighboring source\n\n'
for i in [35,36,40,41,42,43,44,45,47,48]:t+=f'P{i}: {src["paragraphs"][i-1]["zh_critical"].strip()}\n\n'
t+='''## Independent reasoning and alternatives

### 1. Why refer to stars, and why not all at the brow?

P35 explicitly gives eight ancient-god stars at the brow, with yao/devil stars in the eyes. P42 explicitly gives twenty-four stars distributed at brow and eyes, spinning as the purple power goes through the hand into the arm. The intervening P43–45 narrate the arm's resistance, Wang Lin's changed power and his quiet demand. P46 then repeats twenty-four and growing purple, but the counted noun is absent or displaced in 二十四颗眉心. That makes an aggregate reference to those stars persuasive.

This does not prove a source error. A compressed ellipsis, local anatomical inconsistency, displaced word sequence, or other unusual source expression remains possible. In this fantasy, extraordinary bodily changes cannot simply be ruled out as impossible; however, this local text announces no new twenty-four-brow anatomy. I therefore prefer the established star aggregate rather than manufacture that new body. Nor does an earlier distribution logically forbid a later source inconsistency: the competing all-at-brow reading remains real.

The EN preserves the number and intensification but removes this clause's brow location from the narrative. The note explains the choice and the exact source expression; it does not magically restore that spatial word to the prose. It also does not falsely claim that the source literally says stars. The source keeps its original bytes.

### 2. Literal or differently economical alternatives

“His twenty-four brow-centers grew more purple” would make the actual counted-brow wording conspicuous, but would posit an unintroduced multiple-face anatomy and shift attention away from the arm confrontation. It could be retained as deliberate strangeness; I do not dismiss it through an assumption that all fantasy anatomy must be ordinary.

“The twenty-four stars at his brow grew more purple” keeps the local brow and recovers the implied star noun, but puts all twenty-four at one location contrary to P35/P42. That might faithfully expose a local inconsistency, at the price of replacing one ambiguity with a firm anatomical assertion. My chosen aggregate does not do this.

“The purple at his brow deepened” keeps the location and smooth English but loses twenty-four, a concrete number tied to the bodily power. “The purple glow of his stars deepened” loses the number too. I prefer retaining it rather than using a general glow as a way around the problem.

“The purple glow at his brow and eyes deepened” reconstructs the earlier distribution explicitly in the narrative, but adds eyes to a sentence that does not give them and still removes the number unless expanded further. I keep the location explanation in the note rather than overfill the active sentence.

An unannotated twenty-four stars would hide the actual source surface. An inline “[stars]” or “[sic]” would break the calm demand more aggressively and could suggest a settled repair. I propose a separate complete note, while accepting its cost: a technical-textual interruption amid an otherwise forceful scene. C/A must consider that cost rather than merely certify the word stars.

### 3. The rest of the complete paragraph remains part of the decision

Wang Lin speaks slowly and calmly, without emotional fluctuation. The sentence presents two appearances: self-address, or speech to the dead Yemo in the unseen. I do not resurrect Yemo or make a proven afterlife conversation. The aura issues from Wang Lin's soul, not merely his palm, and would frighten Yemo even if he were alive. That counterfactual remains counterfactual.

The purple deepens as the words are spoken; the hand's next pressing and the actual suppression belong to P47. The new paragraph must not move the complete merging into P46, or claim that the old inheritance was perfect. P43 calls it incomplete; P44 explains why the formerly difficult action has become negligible after the blood ordeal. No new mystical number, real-world chakra doctrine or external anatomy is added.

## Existing roots and actual permitted combinations

I do not open new cases merely because a source token lacks a per-use table row. This local issue is the real number/location interface. The inherited names and conditional roots retain their existing P/C/A.

- Current MATERIALS NOM1285/NOM2259, read for1700 with complete original relevant rows, preserve ordinary Ancient Ancestor blood, blood essence, soul blood and Ancient-Lineage Firmament Blood. This chapter's ninth ordinary drop and then soul drop are not conflated. The fourth-son comparison is explicitly 相当于, not new literal parentage or immediate political succession.
- Current PERSONS NOM1166 and original current-decisions.md L46 preserve whole-name Yemo; Daogu is the lineage qualifier, not a new surname or reversal to Gudao. Current political Imperial Venerable of Daogu remains distinct from a cultivation rank. Those complete conditions were actually consumed in1700 and are unchanged here.
- TECHNIQUES.m5-eight-source-20261023 original4243690B/E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB, exact current117/NOM1224 and122/NOM1264 were fully read13:49:31Z through the current reader at Git340d9c4e502b9ae3a60f0f9593f50b4d82941674. Nine Melodies and Three Manifestations is an appearing phenomenon, not nine castable spells; the dream speaker's promised future is not already fulfilled. Heaven-Rending Art has the explicit cry “Tear Heaven!” rather than a new ad hoc shout. The retained data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv L119/L124, with complete applicable A G1/G2 read13:49:52Z, preserves those distinctions; full A7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6 is inherited.
- Same effective dispositions L110/L574/L580 and A G9 were actually read13:50:30/13:53:48Z. Dreaming the Dao is the allowed body-text form for the later self-created technique, distinct from the earlier悟境 and Dream Back to Antiquity. P26 explicitly contrasts this hazy dream with that art; it does not convert every dream into a deliberate technique. I preserve the personal 他 surface with “His awareness,” without correcting it to 它 or importing lucidity.
- Current0079/item52 NOM1056 is Emptiness-Mystery Realm. The full effective emptiness-family P/C/A and short-form conditions were actually consumed in my earlier1644/old-family restoration work; the original exact records remain cited in data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1644-four-surfaces-P.md and its production chain. They are inherited, not newly signed here. P52 is actual cultivation early/mid-stage use; it is not ordinary emptiness or a new stage. The threshold is a claimed capability, not an additional slain cultivator in the scene.
- ALLUSIONS.cultural-20261022 original2162422B/662F3E6CF0034D1A17905DB6E67FA5A760A1A88F81641135EEC2B1C761889C73, current/item4 NOM9 and/item149 NOM3113 read13:50:30Z. Crucially, I consumed complete actual A U003/U109, not merely a slogan head, in data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/usage-adjudication.md at13:49:52Z. U003 explicitly covers1701P33 and keeps the later defy-immortals/become-Ancient clauses separate from the opening aphorism. U109 explicitly gives1701P33 “Defy the immortals, become an Ancient!”; complete G01/G17 were read13:50:30Z. U00349E5E596F2FD7B01249CE6A823170AA489B20E544230BB4D9A97CEEDD349CA66; U10934D4A9BF3A769130EC6DC24598685706580964004D033B00502208031B62BF1F. No new general recipe for immortality or whole-clan permanent enmity is created by inheriting the dream speaker's rhetoric.
- Title “Defiance of the Ancient Dao” is the actual 古道逆 thematic heading, connected to the dream's ancient way and P38's defiance, not silently swapped to 道古 or treated as a new declaration by the named person Gudao. It does not add an English chapter number different from the source's1711.

No fresh external cultural claim is required for this exact counted-body discrepancy. The source's own repeated stars and location supply the necessary evidence; I did not browse English translations or invent an external dictionary correction. No outside research is claimed for this P.

## Whole-chapter production checks and limits

Actual full source read13:48:47Z;55-paragraph English first draft written13:52:10.500576Z. Every source/English pair and the initial full P46 joint were actually read13:52:33Z. Before the independent continuous-English read I made bloodline richness explicit inP11/P14/P15/P19, retained both reverence and bowing inP37, untangled the Daogu possessive inP41, and made early-stage explicit inP52. These are unfrozen original refinements, not edits to old accepted carriers.

All55 revised English paragraphs plus title were separately read continuously13:53:18Z. P46's final note was refined to gloss 眉心 as the center of the brow rather than suggest eyebrow anatomy, then the entire final EN/note was directly reread13:53:48Z. The quiet statement, power escalation, formal dream anaphora and return to the resistant arm remain distinct. P2's overview of five drops and P3 onward's sequential detail are not harmonized into a new physical chronology. The marrow explanation is fictional narration, not medical advice or an added biological theory. The silence-until-awakening rhetoric does not mean ten thousand years have elapsed.

NativeQA13:53:48Z is valid55/55,55nonemptysegments,titlepresent,errors[]/warnings[], validation_onlytrue with false entry/production flags. It does not approve meaning. Original whole-chapter self-checks remain valid while this single joint awaits actual C/A. Root alone places formal evidence, then I personally compare and freeze; root alone installs the eventual complete unit after exact final combination.

'''
t+=f'Current whole working JSON: **{len((s/"SU-001701.working.json").read_bytes())} B / {H((s/"SU-001701.working.json").read_bytes())}**. Native QA: **{len((s/"qa-SU1701.json").read_bytes())} B / {H((s/"qa-SU1701.json").read_bytes())}**. These locks preserve completed work, not formal installation or a temporary-address literary freeze.\n'
p=s/'1701-twenty-four-surface-P.md';p.write_text(t);print(len(p.read_bytes()),H(p.read_bytes()))
