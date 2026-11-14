from pathlib import Path
import json,hashlib,datetime
c=Path('[historical staging path omitted]')
s=json.loads((c/'SU-001705.source.json').read_text());w=json.loads((c/'SU-001705.working.json').read_text())
def H(b):return hashlib.sha256(b).hexdigest().upper()
def lock(p):
 b=(c/p).read_bytes();return f'{len(b)} B / {H(b)}'
def joint(n):
 p=s['paragraphs'][n-1];q=w['segments'][n-1]
 out=f"\n### P{n}: complete joint\n\nSource ID {p['paragraph_id']}; line {p['source_line']}; source critical SHA256 {p['critical_sha256']}; actual paragraph patch_ids {p['patch_ids']}.\n\n> {p['zh_critical'].strip()}\n\n"
 for k,label in [('en','Entire proposed English paragraph'),('notes','Entire mandatory segment note')]:
  b=q[k].encode();out+=f"**{label}: {len(b)} B / {H(b)}**\n\n"+chr(96)*3+'text\n'+q[k]+'\n'+chr(96)*3+'\n\n'
 out+='The note key is present, not null, empty or absent. The entire English and entire note are one proposed object. Neither receives separate automatic acceptance.\n'
 return out
t="""# SU1705 — three source-word interfaces in eye-threads and the journey's gains

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001705-P0014/P0028/P0050; three complete English paragraphs and three entire mandatory notes
formal_target: data/editorial/m5/local-20261101/v11-1700-1707/local-issues/producer/1705-three-surfaces-P.md
status: proposed for root placement and personal formal-domain comparison; not accepted

## One responsible proposal, not a Chinese emendation

I submit the three full joints below, not isolated word replacements:
1. P14 gives actual 被无穷禁制风暴明白 a surrounding-storm reading, “the endless storm of restrictions engulfed him.” The complete note expressly discloses that 明白 is an understanding word, not “engulf.” A sudden-understanding reading remains real; the proposal makes a substantive interpretive substitution, not a claim to have retained the actual verb's meaning.
2. P28 uses “almost nothing but” for actual 近是, retaining an approximation rather than silently installing 尽是. Near-complete coverage is still an interpretation of an awkward construction. An intended all-over description remains unresolved, not excluded.
3. P50 renders 可操劳魂魔舟 as a gained capacity to put the Soul-Demon Ship to use. The note keeps the actual labor/care word and admits the choice. Custody and capability are not identical: the already approved ship-name evidence does not by itself prove this particular verb, nor does its name license correcting 操劳 to 操控.

All three notes are mandatory if these proposed paragraphs are used. The other 53 segment note keys are absent. I do not ask C/A to approve the other 53 paragraphs or the whole chapter. Existing nomenclature is inherited within its actual owner/use conditions; a missing exact per-use head is not automatically a new issue. The title is a local comparison, not a new technique name. This dossier neither edits Chinese nor claims an authorial typo.

## Native source, completed production and exact candidate

Generated source: SU-001705, V11; actual heading 第1715章 目丝如则; 56 paragraphs / 3038 Chinese characters; source lines 104532–104588. Actual declared chapter 1715 is not replaced by unit number 1705.
Unit critical SHA256: E24B9A76CDA7F9E3A2E66C13D5ED49524E69705F8C08E60205E2EB71A8A3432A.
Source anchor SHA256: ABEB290BD5F613392A550C07C591C423143567DFFCA6B98679ADC6ADCDE83F23.
Native source extraction was 2026-11-01T13:25:55.714182Z. I separately checked unit.patch_ids and all 56 paragraph patch lists: all are empty. The latter is not inferred from the former.

I actually read all 56 Chinese paragraphs at 15:05:56Z, wrote all 56 English paragraphs at 15:11:10.771230Z, and performed the complete source/English paragraph-by-paragraph self-check at 15:11:45.371995Z. At 15:13:03.356610Z I refined the still-unfrozen prose and separately read the entire English chapter and title continuously, then all three notes. In particular:
- P1 keeps the enormous duration of 万万年 as ages upon ages, not a weak unspecified interval.
- P4 retains the it/he/she identity question without resolving the Heavenly Dao's gender or identity through the following creation question.
- P9 preserves “or” between changing worship and unchanging reverence. These are Wang Lin's reconstruction, not two asserted historical populations.
- P39 uses thudding instead of implying anatomical cracking. P41 does not add air to this starfield scene.
- P52/P54 retain nine heavens rather than silently flattening the number; this is a spatial image, not a newly classified cosmology.
- P55 makes the Daoyi speaker's territorial/group claim readable without equating every later Xiangang immortal with the older NOM833 genealogical group.

The English title is **Eye-Threads Like Rules**. 目丝 is linked by the source itself to pupils, blood-red threads and the ensuing comparison. “Rules” preserves 规则 rather than collapsing the title into 法则. My bounded current lookup found no direct title decision; that is not a claim that none exists anywhere, and does not alone create a hold. I use an ordinary local poetic comparison, not an invented capitalized art.

Working full JSON and native validation locks are listed below. Native validation is structural only: all 56 source paragraphs covered once in source order, errors[]/warnings[]. It does not adjudicate these three interpretations. The final chapter is still held for these actual interfaces.
"""
t+=f"\n- SU-001705.working.json: **{lock('SU-001705.working.json')}**.\n- qa-SU1705.json: **{lock('qa-SU1705.json')}**.\n"
t+="""
These are historical scratch candidate identifiers, not new permanent dependencies. Final ready prose, production evidence and QA will be separately handed to root after the local chain closes.

## Necessary actual Chinese windows

The following are complete source paragraphs, not repaired paraphrases. P10–17 retains the epistemic frame and the moment of discovery. P25–30 distinguishes cultivation, gaze, actual pupil threads and newly seen rules. P44–51 retains ownership, an explicitly imperfect Origin, further work and the closing list of gains.
"""
for a,b in [(10,17),(25,30),(44,51)]:
 for n in range(a,b+1):
  p=s['paragraphs'][n-1];t+=f"\n**P{n}, {p['paragraph_id']}, line {p['source_line']}**\n\n> {p['zh_critical'].strip()}\n"
t+=joint(14)
t+="""
### P14 — judgment, alternatives, limits and cost

The sequence remembers the sword opening the cloth, the resulting storm, and the discovery of using the eye's blood-red threads. The immediate thought-method clause is explicitly his. I choose an external engulfing event as the middle event because the actual preceding chapter and this paragraph place him amid the released restrictions, while the present construction starts with 被. The new English keeps the instant, sword action, torn cloth, endless restrictions and ensuing idea. It does not say the sword itself produced comprehension or that the restrictions taught him.

This support is contextual, not a lexical identity. 明白 normally supplies understanding/clarity, not enclosure. The phrase can therefore point toward a moment of understanding amid the storm; on that reading, my English loses an explicit cognition in the middle slot, even though “a method came to him” remains at the end. Those two cognitions need not be redundant, and the second cannot automatically replace the first. A deliberately personified reading in which the storm understands him would preserve 被 more literally but introduce a knowing storm not otherwise clearly established here. It is not grammatically inconceivable; I do not dismiss it simply because it is unusual.

“Surrounded” would be less forceful than “engulfed” and remain another contextual external-event repair. “Overwhelmed” risks saying he lost composure or control, at odds with his calm deliberate work. “Suddenly understood” would instead select the cognition route and need to account for the awkward 被 construction. None is accepted merely by appearing here.

The selected verb adds engulfing force beyond the literal word and chooses a scene interpretation. The storm scene supports the image but cannot certify an omitted 包围, 淹没 or any other lost characters. The note makes that cost explicit and keeps the understanding competitor live. It interrupts an emphatic discovery passage with editorial uncertainty; this is a real reading cost, accepted by me only as part of the proposed joint. I do not alter the generated source, claim that 明白 must be an error, or claim to know the intended original.
"""
t+=joint(28)
t+="""
### P28 — judgment, alternatives, limits and cost

P27 says the gaze has no color and that a hypothetical observer would experience a blood-red illusion. P28 moves to its source, the actual pupils. I do not turn that conditional observer into an actual witness or make the pupil threads merely imagined. The crossing threads are compared first to rules and then more strongly to laws; “more like” retains that gradation rather than declaring the two notions identical.

Actual 近 is “near,” and the proposal preserves approximate rather than total coverage. “Almost nothing but” is strong: it presents the pupils as nearly filled by threads. The source has no explicit numeric percentage, and near-complete filling is not the only possible interpretation of 近是. A less forceful “mostly” would reduce the proximity-to-total shade; a completely literal “near are threads” would leave the English spatial relation unclear. The neighboring descriptions of countless threads and all threads flashing do not prove that every part of the pupils is red or force an all-over reading.

An intended 尽是 remains a genuine competitor: that would give “nothing but/all threads,” without approximation. The two characters are not silently interchanged, and I do not say the source must have intended either one. This is not a medical claim about normal eyes; the fiction explicitly turns pupils and blood-red threads into an Origin construction. The note identifies both actual and competing characters, explains my interpretation, and leaves intention open. Its editorial pause in a forceful visual scene is a cost, not evidence that the wording is solved.
"""
t+=joint(50)
t+="""
### P50 — judgment, alternatives, limits and cost

This is a narrator's retrospective list of gains, not an imperative issued to the ship. It includes Daogu stars, late-stage Emptiness-Spirit cultivation, the sail, a relation to the ship and the Fanshanlu alliance. I preserve these as distinct gains: acquiring the sail does not itself equal owning or controlling the whole ship. “Put ... to use” leaves the scope of use open rather than inventing unrestricted command of every mechanism, complete ownership, immediate activation, travel to a new world or ability to violate the ship's stated conditions.

操劳 is an actual labor/care word. “Could toil over the Soul-Demon Ship,” or “could take charge of its care,” can make a real contextual reading: a valuable vessel can be a burden and a responsibility. A gains list need not exclude gained responsibilities. My proposal nevertheless takes the modal 可 and the list's dominant movement as indicating an acquired practical capacity, rather than work and fatigue. This is an interpretive shift; it is not a lexical gloss of 操劳. “Operate” would select machinery/control more strongly, and “command” would imply authority more strongly. I choose the broader “put ... to use,” with the entire note disclosing the labor competitor.

The existing artifact dossier's actual keeping/custody language supports available possession in context, but custody alone does not establish operating ability. The current entry does not authorize a universal 操劳→操控 replacement or approve this sentence. Conversely the character difference does not require inventing a new ship or a new term. The proposed note is deliberately no stronger than “follows the passage's account”; the generated wording and intention remain unresolved.

Fanshanlu is the complete personal form, not a guessed Fan surname. The actual local source 矾珊璐 differs from the current head 矾姗璐. The existing personal-name evidence explicitly retains the same-sound subsequent form without correcting the Chinese. I neither replace this source with 姗 nor merge the sisters or their disclosed host-body/illusion relationships. This same-owner inherited name use is not the source-word question being newly proposed here.
"""
t+="""
## Actual inherited nomenclature and necessary evidence

These are exact current and retained-original navigation, not a request to review an entire family. A Git pin identifies actual selected historical bytes where the current reading wrapper requires it. I used the existing reader and explicit current item bindings, not an old pending note as proof of present uncertainty. No existing English edition or platform catalog was consulted.

### Ship and sail: same artifacts, not an excuse to repair the verb

Current ARTIFACTS cultural-20261022 producer, item_records/102, NOM-001271, REND-005156, owner ENT-0593: Soul-Demon Ship. The complete item was actually read at 15:07:31Z. Current producer original:
data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.cultural-20261022.producer.json
3078355 B / 875C17D1076845D150B0592C7BE22B54C8026C4C7BE845A6BED6BF210CCC8FC2
(the reading wrapper selects Git340d9c4e502b9ae3a60f0f9593f50b4d82941674 where applicable).

Necessary original:
data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md
225104 B / E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7, L467, full row actually read at 15:07:47Z.
It distinguishes soul/demon imagery from an invented death-ferry rite, Ghost Ship's unmanned implication, and Boat's reduction in size. Ship, main sail, owner and illusion layers stay distinct. The source statement leaving the ship in Wang Lin's keeping is custody language; defensive claims remain their speaker's claims, and illusion altars are not automatically nine structural ship altars.

The complete retained artifact adjudication was actually reread at 15:08:04Z:
data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md
13681 B / B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B.
Section 7 governs this ship family. An inherited historical old-C path is retained by that A; I did not newly retrieve and claim a full rereading of that old C this turn. Its handoff record is not its full review.

Instead, at 15:22:28Z I actually read the exact current C scope and NOM1271 item, and the current A NOM1271 disposition:
data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.cultural-20261022-counter/counter-review.json
81112 B / 854A068E20EBBDF90020315F48D04011A1FF855FFDD3A5A082B3295761C3ACD1;
data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.cultural-20261022-adjudication/adjudication.json
222356 B / DF77DF2D6DE98AE67F7440DDEA9F836E45279417D9FCDE1B603A55C485F402BB.
Both bind item subject 09D016AC2EEC34D169EFF5C96EE0C6ECFE436D106932B581A682AE082E16644B. C explicitly inherits the unchanged effective chain; A accepts REND-005156 and preserves all original actual uses, voice, conditions, responsibility and uncertainty. This is a valid inherited name edge, not a new full old-chain reading claim or P50 verb acceptance.

The ghost-faced sail is existing ARTIFACTS item190/NOM2253. Its actual previously consumed complete producer/use evidence and current family A are inherited unchanged: this chapter explicitly repairs the sail and then acquires it through and through. That local event is now allowed; it was not imported prematurely into an earlier damaged-sail scene. It remains sail/sailcloth, not a banner renamed to avoid a gate.

### Persons and owner relations

Current PERSONS cultural producer:
data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json
3574418 B / 766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E.
Complete current Fanshanlu item86/NOM1268 was read at 15:07:56Z; the applicable full inherited P row L81 at 15:08:04Z. It explicitly preserves the same-sound self-naming/subsequent forms and Chinese character difference, and does not infer a confirmed Han surname or merge her with Fanshanmeng. The current selected inherited-decisions.md SHA256 is C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966.

Daoyi item88/NOM1274 and Xuanluo item87/NOM1273 retain their complete personal forms, not Dao Yi, a Dao surname or a translated Dark Net. Current-decisions.md 33733 B / 82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478, L52/L51 actually read at 15:08:04Z. Real body, divine-thought presence and avatars are not collapsed. Full effective personal-name A 5883 B / 3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1 is inherited from my actual earlier reading.

Seven-Colored Daoist is PERSONS item79/NOM1188, not a TITLES entry deduced from the Seven-Colored Immortal Venerable's head. I read the complete current item at approximately 15:16:50Z. Its identity/epithet route is inherited for P51, without claiming every short or long form in the family is interchangeable.

### Ordinary cultivation, cultural reasoning and organizational context

The whole effective emptiness-family P/C/A was actually consumed earlier in this producer line; its unchanged current use conditions are inherited, not reopened:
data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/P-self/emptiness-family/producer.md
10758 B / 75892C2C8484C72BACCFF8A6667F6E76123A963FFBF0F3DD9DD9CB1AB9D2B262;
C/emptiness-family/counter-review.md
12508 B / 62904EC5D7C7F87A97DB5224DEA4470CEC36FAB8DC196B433A4882E7DEA563B6;
A/emptiness-family/adjudication.md
14178 B / 3250DC641D1BB44F2FC35C41626E4CCEFB1291C9F980AED42A2869FBAF5559B1.
Current0079 item47/NOM1009 licenses Emptiness-Spirit with the stage modifiers actually present here; it does not forbid all ordinary “void.” Effective0079 A SHA256 485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203.

ABILITIES item33/NOM1150 gives restriction Origin, not a revival of obsolete Origin of Restrictions. Its actual current condition and complete A EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD were consumed in this batch at 14:29:08Z. CULTURE actual-use P-BZ-use-decisions.md L323, SHA256 9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D, was read at 14:34:40Z and 14:57:48Z: rules/threads here are Wang Lin's explanation, not a universal settled definition. The chapter's newly formed seventh Origin is explicitly not yet perfected at P46–47. I do not flatten that tension or confuse illusion with truth-and-falsehood.

Current Heavenly Dao follows the actual P-CU successor retracting Heaven's Dao, not an older head remembered in isolation. The P-CU index current SHA256 C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280 and full effective cultural A 0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3 preserve the applicable word-family and source-voice limits. No later identity of the Heavenly Dao is disclosed here. An incense-stick duration is ordinary time imagery, not the resource incense-offering power or the independent Bow of Incense Devotion.

The actual closing scene uses Great Soul Order, Daoyi School, the Immortals' Continent and the two persons in their separate capacities. Current ORG items113/NOM1270 and118/NOM1292 were fully read at 15:07:47Z; necessary P rows and complete C group judgments G01/G02/G05 were read at 15:08:04Z/15:08:17Z, and applicable A at 15:08:45Z. Exact retained original:
data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md
103143 B / 9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23, L26/L33;
use-review.md SHA256 29E34003094A4E31973C931D06D82177BEA401913D250ECAE98BE63E5DA8C104, L43 expressly includes S2719 大魂宗 as the same Great Soul Order illusion source;
item-opinions.tsv 68501 B / 91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6;
group-opinions.md 16675 B / 2B1C5C4849F92DB31E8D59F1A59740BA6A51CBA5F06946DC08740F53EA6E8FF6;
adjudication.md 8811 B / FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16.
The explicit warning against merging the later Xiangang collective with old NOM833 genealogy remains in force. Daoyi's school threats do not establish an actual massacre, and School is not an imported modern classroom.

PLACES item153/NOM1291, complete actual item read at 15:07:47Z, gives the Immortals' Continent within Xiangang, not an alias for the entire world or an Immortal Realm. Its embedded complete original P L368 (118937 B / 0B7B4B91B6DCFDEFA6101F369B640BC3F27FB629CCC9A7051EA9CE80C83BF78A) retains collective-owner and continent conditions, not a tectonic geography theory. Effective full PLACES A 4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93 is unchanged. The ordinary group expression “lands of us immortals” is Daoyi's speech, not a new proper name or universal identification of all cultivators.

## Whole-chapter production limits outside these three joints

My completed checks also preserve:
- The source narrator's explicit first-ever claim in P16; I do not quietly reduce it to Wang Lin's speculation. Conversely P7–13's account of rules, laws and restriction origins retains its inferential frame.
- P19 half an incense stick as a duration without fixed modern minutes.
- P27 a colorless gaze and a hypothetical observer's red illusion, distinct from actual pupil threads in P28.
- P34 three cun in front of his brow, not three inches; the forefinger gesture, the one thread from each eye in P35 and their distinct effect remain.
- P36 the source's horizontal-pupil comparison. I do not rewrite a fictional image into zoological normality.
- P33 actual 吸撤 as a sucking pull, without claiming Chinese 扯 has been restored; P42 earlier “opening” from actual 展开缺口, not an invented approved 斩开 patch.
- The seventh Origin's appearance and later acknowledged incompleteness; battle Origin's actual place in the seven rather than silently normalizing the prior battle-mark tension.
- P50 eight Daogu stars, not merely eight ancient-god stars; the stage change remains late Emptiness-Spirit.
- P51 only a dim possible route to the Third Soul, with no later identity or imported hun/po scheme.
- P52's simultaneous scene transition and several-month battle, with few perceivers rather than nobody; Xuanluo's threat remains threat and Daoyi's taunt remains taunt.

These are my production responsibilities, not new C/A judgments. No new source paragraphs, patches, global nomenclature substitutions, receipts or acceptance states have been created.

## Requested independent disposition

Please review each entire proposed English paragraph together with its entire note against the complete source and real alternatives. The three are independent local objects; a problem in one need not reopen the others or any unchanged valid root. In particular, do not assume that an explicit note automatically justifies P14's changed event or P50's changed labor/capability sense. If a proposed joint fails, preserve the original P and its actual competing reasoning and return only the affected whole joint for a new named successor.

Root must place this exact P in the declared existing M5 domain and I must compare its bytes before it is frozen for distinct C/A. I do not self-register approval or treat native QA as literary acceptance.
"""
(c/'1705-three-surfaces-P.md').write_text(t)
p=c/'1705-three-surfaces-P.md';print(datetime.datetime.now(datetime.timezone.utc).isoformat(),p,len(p.read_bytes()),H(p.read_bytes()))
for n in (14,28,50):
 q=w['segments'][n-1];print(n,[(k,len(q[k].encode()),H(q[k].encode())) for k in ('en','notes')])
