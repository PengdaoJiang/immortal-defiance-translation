from pathlib import Path
import json,hashlib,datetime
s=Path(__file__).resolve().parent;d=json.loads((s/'SU-001704.working.json').read_text());src=json.loads((s/'SU-001704.source.json').read_text());h=lambda b:hashlib.sha256(b).hexdigest().upper();f=chr(96)*3
base='data/editorial/m5/local-20261101/v11-1700-1707'
out=f"""# SU1704 — four complete source-word interfaces in the restriction-fusion sequence

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001704-P0012/P0032/P0039/P0050; four whole English paragraphs and four entire mandatory notes
formal_target: {base}/local-issues/producer/1704-four-surfaces-P.md
status: proposed for root placement and personal formal-domain comparison; not accepted

## One proposed combination and its limits

I propose the four complete joints below:
- P12 retains the actual 删除 action as “erased,” with a note that does not supply an erased record, memory, teaching, universal existence or target. The current cultural-use decision already forbids silently replacing the source with 擅长. I inherit that condition; this proposal asks review of the actual full English and explanatory note, not a reopening of the current root.
- P32 renders actual 本遵 as the emerging original body, explicitly exposing the character difference from the repeated 本尊 in P33. This is a local contextual identification, not a Chinese correction or a new person called Benzun.
- P39 gives 想着 an intentional shade through “seek to,” within the explicit wild-horse comparison. The direction-only reading associated with 向着 remains real and unresolved. The complete conditional action and note, not a single character swap, are submitted.
- P50 uses “medium” for actual 介子 in the blood-assisted ninth merging, with its full uncertainty note. The already retained lexical research from my SU1703 proposal is shared as evidence only; that earlier local chain does not automatically accept this new carrier.

These four segment notes are mandatory parts of the proposed joints. All other50 note keys in the full working unit are absent. Ordinary adjacent vocabulary is not turned into new nomenclature just because no per-use exact head is indexed. In particular the lower-case blood restrictions are the restrictions being fused with blood here, not an evasion of a naming gate or an invented separate global Blood Restriction Art.

This P does not ask C/A to accept all54 paragraphs. Their necessary context is provided and my completed whole-chapter production is recorded honestly. The actual reading and literary judgment remain distinct from mechanical QA. Root is the sole formal writer; I have changed no Chinese, formal translation, nomenclature table or frozen upstream artifact.

## Native source and actual complete production

Actual heading: **第1714章 禁制本源**, rendered **Restriction Origin**. SU-001704, V11,54 paragraphs/3026 Chinese characters, source lines104475–104529. Unit critical SHA256 **1E8A51B90B97BEF1BD9A723BD9DA6838DCD7E41652F4C809A366B1C784550647**; source anchor **8563D52C1558347DB9D795997AF8617B9F0C9EA3C6E304CC4E5A04953972A5AD**. Native extraction2026-11-01T13:25:55.714182Z. Unit.patch_ids and all54 separate paragraph patch lists are empty; that conclusion is from checking both levels, not inferring one from the other.

All54 source paragraphs were actually read at14:45:17.377097Z; the full source was displayed again at14:56:21Z during composition. All54 English paragraphs were written at14:59:38.972792Z. I performed the entire source/English paired self-check at14:59:45.910840Z. At15:00:22.932593Z I made three unfrozen refinements and then separately read all54 English paragraphs and the title continuously, followed by the four notes:
1. P39 uses “three forms of his original body,” avoiding an unnecessary “original self” philosophical shift.
2. P46 separates the statement that each contains the Four Great Restriction Arts from the statement that there are also some not belonging to the Abode World. It does not insist that every component contains foreign restrictions; the source's local referential breadth is left available.
3. P52 says the collapsing restriction splits into countless more, not physical debris called pieces. Earlier collapse in this sequence can multiply restrictions rather than eliminate them.

The initial native QA exposed my mechanical JSON-key error: segment_id instead of target_segment_id. I preserved that failed report as a scratch diagnostic, corrected only that schema key at15:00:47.015704Z, and reran the original native validator. No English or source change was hidden in the repair. Final native QA is valid54/54, errors[]/warnings[]; it is structural validation, not acceptance.

Current full working SU-001704.working.json: **{len((s/'SU-001704.working.json').read_bytes())} B / {h((s/'SU-001704.working.json').read_bytes())}**.
Current native QA qa-SU1704.json: **546 B / 5B669F09E833A408EE72B6F28109FE5F2F615DEFC08AC7DA4CDB64638A3A4A9D**.
The final whole-unit production note is not yet handed off: the affected joints await independent C/A. These scratch filenames are historical candidate identifiers, not formal permanent dependencies.

## Complete necessary Chinese context

The selected windows retain the source as generated, including 删除、本遵、想着、介子. No inferred replacement is substituted inside the quotations. P8–13 gives the interpretation and wary voice; P30–41 gives splitting, body emergence, horse comparison and eyes; P46–54 gives the count, blood operation and unstable result.
"""
for n in list(range(8,14))+list(range(30,42))+list(range(46,55)):
 p=src['paragraphs'][n-1];out+=f"\n**P{n}, {p['paragraph_id']}, line{p['source_line']}**\n\n> {p['zh_critical'].strip()}\n"
out+="\n## Four full proposed joint objects\n\nLocks below cover the entire UTF-8 field, excluding terminal newline. No favorable excerpt or shortened annotation is offered as the carrier.\n"
for n in [12,32,39,50]:
 p=src['paragraphs'][n-1];x=d['segments'][n-1]
 out+=f"\n### P{n} / {p['paragraph_id']} → SU-001704-T{n:04d}\n\nSource line{p['source_line']}; critical SHA256 **{p['critical_sha256']}**; paragraph patch list[]; source unchanged.\n\n{f}text\n{x['en']}\n{f}\n\nWhole EN: **{len(x['en'].encode())} B / {h(x['en'].encode())}**.\n\nEntire mandatory segment note:\n\n{f}text\n{x['notes']}\n{f}\n\nWhole note: **{len(x['notes'].encode())} B / {h(x['notes'].encode())}**.\n"
out+="""
## Independent producer judgment and genuine competitors

### P12 — keeping 删除 without inventing an erased object

The philosophical explanation is Wang Lin's spoken understanding. “A power of calculation” follows the current original use decision, not a newly named Calculator Power. It retains calculation encompassing heaven and earth, the possibility of deducing the future and changing the course of one's fate, and the demand for strong spiritual consciousness. It is neither a modern computer algorithm nor an omniscient guarantee that all futures can always be rewritten.

The actual source then says Tianyunzi 删除此术. I choose **erased this art** because it keeps the deletion action instead of replacing it with mastery. English “erased” can describe removal of knowledge or an art without forcing a screen, file or electronic command. It still leaves a difficult relation: erased from what, how, and when? The source does not supply those answers. I deliberately do not add “from his memory,” “from the records,” “from the world,” “concealed its traces,” or a past incident. The following clause says Wang Lin could not previously see clearly and now suspects concealed expertise; it does not establish the missing deletion target.

“Deleted this art” is a close competitor, but carries stronger contemporary editing/computing associations. “Removed this art” is broader and less marked, but can blur the actual erasure sense. “Concealed this art” would align more smoothly with the later hidden mastery but would add a different action. A skilled-at route, as though 擅长 were intended, is contextually tempting and not dismissed as narratively absurd; it requires a source-word reconstruction that the current effective use decision explicitly says not to perform silently. The English therefore keeps the awkward action, with the full note exposing its unresolved relation rather than diagnosing a typo.

The note's phrase “not ‘be skilled in’” contrasts the actual written expression with the tempting repair; it is not a claim that a later reader can prove authorial intent. The narrative's suspicion remains “it seems,” corresponding to 怕是, not omniscient proof of Tianyunzi's concealed accomplishment. The cold gleam follows his opening eyes. P13's unseen gaze is a simile for his apprehension, not an assertion that Tianyunzi is visibly standing behind him or literally watching through the void at this instant.

Cost: the short erasure statement is startling and weakly explained in otherwise fluent reasoning. The note then interrupts the voice with a lexical contrast. Retaining it may draw more attention to the anomalous word than a fluent skill-reading would. Conversely, smoothing it to expertise would replace the source action and remove the difficulty. Neither route becomes literal merely by being plausible. The proposed note states what this rendering does and does not supply; it does not declare the entire sentence solved.

### P32 — contextual identity, not a normalized Chinese 本尊

The source reads 本遵从身体内一步走出. P33 immediately twice names 本尊 and describes its Daogu aura, then its ancient yao and ancient devil forms; P34 gives the remaining ancient god form. P35 distinguishes the seated cultivator avatar from the three ancient-clan avatars formed from the original body. This continuous local action is positive evidence for what emerges in P32. I render “his original body” to preserve that distinction, rather than treating this as another independently introduced person or merging it with the seated avatar.

The written 遵 remains an unresolved difference. A literal adherence/obeying interpretation is lexically available in the character, but the present syntactic sequence and the following repeated body referent make it a poor fit for the chosen scene. This is a comparative reading, not proof that 遵 is meaningless, impossible in every construction, or authorially unintended. A segmentation using 遵从 would change the apparent relation to the following “within the body” and still require a subject/action analysis; I have no independent source witness establishing that parse.

“His own form” or simply “a body” would avoid the technical identification but obscure which body separates and why only the avatar remains seated. An unexplained Benzun would introduce a proper-name-like object absent from this local presentation. A wholly literal awkward rendering could expose the source more directly but fail to carry the immediate physical action. The selected full note makes the identity inference transparent without altering the Chinese or inventing a correction receipt.

The opening retains the urgent conditional: if the multiplication is not stopped now, this attempt will fail. The actual appearance occurs only after that thought. One body steps out; only the avatar is left cross-legged. It is not yet three independent additional people at P32, nor the three lives from the preceding chapter being consumed. The separate forms follow in P33–35. “Original body” does not become “true body of an Origin,” an original spirit, or a new cultivation rank.

Cost: the English is much clearer than the anomalous source expression and uses the established body distinction directly; the annotation adds a brief textual interruption. The note does not retroactively make the source spell 本尊. No claim of a newly verified pronunciation, surname structure or cultural etymology is made.

### P39 — intention and direction remain in tension

P37 first gives fewer than five million; P39 then calls them five million. I preserve that local rough recurrence rather than correcting either count, rounding the earlier statement to equality or claiming an arithmetic error. The restrictions are compared to wild horses unwilling to be controlled. Each gives off extraordinary light; consciousness and the three forms of the original body restrain them. The threatened breaking apart is conditional, not another completed proliferation before the fifth merging.

The actual sequence is 想着四周崩溃分裂而去. **Seek to burst apart and scatter in every direction** gives 想 an intentional shade, made locally intelligible by the unwilling-horse comparison, while carrying the spatial dispersal. It is not a word-for-word parsing of “think all around.” The English thus interprets how the intention and direction connect. It does not assert that the restrictions are conscious living horses, contain souls, make plans, or have an independent human will.

A direction-only “would burst apart outward” is a real competitor. If 向着 were intended, that would be fluent and natural, but it would silently remove the actual 想 distinction without a note. It might also be defended as a contextual functional translation without correcting Chinese; that remains a genuine alternative, not an automatic source violation. “Want to scatter” would expose intention more overtly and sound less forceful. “Think of the surroundings” keeps a dictionary thinking sense but produces a different mental object and impairs the exploding action. “Would try to” might overemphasize attempted failure where the source's counterfactual predicts release.

My choice keeps the control struggle and personification but may strengthen purposive action compared with a direction-only reading. The complete note makes that deliberate balance visible, labels the alternative as possible, and does not declare a mistaken character. Its explanatory pause costs momentum during the intensifying fusion; it does not erase the purposive coloring of the English. The whole paragraph and entire note must therefore be judged together.

### P50 — the same source word now has a different actual material and operation

The preceding two paragraphs count3172 restrictions and divide one mouthful of blood into3172 portions, sending each into a restriction. P50 then explicitly says using blood as介子, merging the three thousand-odd restrictions, and finally yielding nine. This gives a concrete functional reason for **medium**: blood is what mediates this local merging. It does not refer to a spiritualist human medium, an intermediary messenger, an industrial binder, a nuclear particle mechanism or an additional ritual tool.

My already retained SU1703 lexical research is reusable background, but it was prepared for sailcloth performing illusion, not blood fusing restrictions. I have now actually applied it to this distinct whole sentence. I am not treating a matching two-character string, or a favorable future A on the sail, as automatic approval here. The full blood carrier and its own note are independently proposed.

The attested neighboring 介質 offers a medium sense, and 介 itself has mediating senses, but neither proves 子 should be changed to 質. The actual same string 介子 also appears in technical vocabulary. That prevents declaring it nonexistent; it does not establish nuclear physics in the scene. The small-thing/芥 association is another real lexical possibility but does not by itself imply mustard seeds, shrinking universes or microscopic blood particles. An unexplained jiezi would preserve the sound more visibly but could create a new named substance rather than the stated role of ordinary blood. “Agent” could express a causal function but adds chemical or purposeful-agent expectations; “binder” could imply an adhesive physical mechanism not given. These are live tradeoffs rather than permanent bans.

“Blood restrictions” is the local cry naming the now blood-assisted restrictions. It is not capitalized as a new Blood Restriction Art, but the reason is positive context: blood has just been divided into each existing restriction and the commanded ninth merging immediately follows. No distinct school, inherited manual, separately defined technique or new owner is asserted. The lowercase is not used to sidestep a substantive new name. If the independent reader finds a genuine different root or referent in this complete cry, that issue is reviewable within this object.

The paragraph keeps the ninth merging, three thousand-odd input, overlapping restrictions, increasingly dense blood-red light and final nine. It does not claim those nine are stable or that the seventh Origin has already fully formed. The next paragraphs immediately bring collapse and the eye intervention. The full note states the actual source word and the functional reading; it does not turn that reading into a dictionary attestation of the complete novel phrase.

Cost: the English function is clearer than the source word, and “medium” may suggest a familiar technical category. The note both interrupts the climactic command and signals a difficulty that readers otherwise would not see. That is an accepted proposal cost to be reviewed, not a claim that annotation restores all ambiguity inline. No source edit or all-use terminology normalization is requested.

## Current effective roots and evidence actually used

### Restriction, Origin, calculation and voice

The current CULTURE.cultural-20261022 original is read through its reading wrapper and explicit Git340d9c4e502b9ae3a60f0f9593f50b4d82941674 original selection:2525413 B / F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851. Its complete necessary items0/NOM6,4/NOM15 and22/NOM210 were read at15:00:57Z. They point to the existing complete cultural P/C/A rather than making isolated head projections a blanket license.

I read P-CU-item-index.tsv L2/L6/L24 at15:01:08Z: Dao as principle/path and component retains speaker and construction limits; technical countable Origin is distinguished from ordinary source/underlying nature. Whole file SHA256 C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280. I inherit its unchanged effective C/A already actually read in this production history, with the original complete A SHA2560C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3 and applicable successors taking precedence over old working wording.

The exact current necessary use original is:
data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-use-decisions.md, SHA256 **9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D**, L323. I had actually read this row during1703 preparation and read it again at14:57:48Z for the now actual1704 dependency. It explicitly gives power of calculation, preserves the source 删除 rather than supplying 擅长, and distinguishes1703's expectation of complete fusion from1704–05's staged emergence. Its surrounding chapter-number shorthand does not override the native paragraph: the actual 删除 sentence here is SU1704P12, line104487. I do not move it to1705 because a retrospective note groups those chapters.

At15:01:08Z I also read the applicable cultural A opening and Dao/Origin/restriction sections, preserving the priority order and the rule that the family's fictional rules do not become a complete imported physics or philosophy. Unrelated old roots visible in that A, such as historical original-spirit wording, are not revived over current successors. No soul term in this chapter is converted merely because an older package contains one.

Current ABILITIES33/NOM1150 restriction Origin was actually consumed during1703, including its current full record, counter-item-review.md L40 SHA25673330B1089772B430F86BEB0947B820F7971C6B85E7BEE4F1DFB3D21855D850B and complete A SHA256EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD. I inherit that effective use, not the obsolete Origin of Restrictions wording. The heading uses the same actual technical category; its appearance in the title does not mean the chapter opens after completion.

### Four arts, body distinctions, consciousness and realm

Current TECHNIQUES.m5-eight-source-20261023 original4243690 B / E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB, item63/NOM726 and delegated-final dispositions L65 retain Four Great Restriction Arts. The local R5 full P/C/A was actually read at14:29:38Z during1703:
- data/nomenclature/batches/attempts/M3-techniques-20261011-local-final/P-producer.md,21230 B / 5B0E63325D7A0FD8A54D4FA5E6F201928A31D38966F39E779C9C96C37AECF42C;
- counter-review.md,14219 B / EB91A23F2339A19B55F536A8A4E35A0FAD0E773999F82D3A3EA3E75A889DF526;
- adjudication.md,9776 B / D92BD8FACA09E617CD233AF852B270F0441B3071633CDE70DAFEEFE14612B9C5.

The whole-system/member distinction remains. Thousands of restrictions each containing the four arts are not thousands of separately named traditions, nor proof that only four restrictions can ever exist. P46 preserves the further statement about some not belonging to the Abode World without allocating every foreign element to every individual. The root does not settle that local quantifier structure.

The full current emptiness-family P/C/A and current0079 item47/NOM1009 were previously actually read and remain valid: Emptiness-Spirit and its grammatical stage construction, not the older Void-Spirit. The P9 mid-stage is Wang Lin's current cultivation and capacity to attempt comprehension, not complete attainment of restriction Origin. Ordinary void in P13's gaze comparison is not a realm name and is not globally banned.

Spiritual consciousness stays distinct from mind/attention, original body and avatar. P28's divided attention does not add another literal avatar; P18's apparent divided consciousness is a simile. P32–35 distinguishes the seated cultivator avatar from the emerging original body and its three ancient-clan forms. The ordinary controlled original-body use belongs to Wang Lin here; FORM284's known same-owner condition is not broadened to everyone who calls himself 本尊. The present 本遵 difference is nevertheless submitted, not hidden by that established term.

### Abode World, ordinary internal parts and inherited artifact

Current PLACES.m5-three-existing-20261022 original5497456 B / D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948, item149/NOM1248, was fully read at14:57:23Z for actual1704 use. Its complete embedded original P line316 chooses Abode World, including the two sides of the Seal and the core, as the whole inhabited world rather than a cultivation realm or geological cave. The original P row is retained inside the current operation; I did not revive its missing historical build address or hunt its hash.

The applicable effective PLACES A remains data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md, SHA2564FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93, with current item A149 CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10. These unchanged complete conditions were actually consumed for the prior bounded Abode repair; this chapter does not reopen them.

P1's 内府/外府 are rendered as the world's inner/outer regions, preserving the local relative division and the enclosing abode-world identity without inventing two named homes or automatically substituting a different source label. The rift in the Cloud Sea is ordinary geographic reference to the established Cloud Sea and current rift scene, not a newly coined capitalized Cloud Sea Rift. P46's outside-world provenance is not silently narrowed to a named continent absent from that sentence.

The ghost-faced sailcloth uses the already actually read ART original W L332/L334/L348:
data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md, SHA256E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7. It remains sailcloth, not a battle banner, ordinary cotton or a permanently destroyed object. The current scene's cutting and released restrictions do not import later repairs or a separate later white sail.

Tianyunzi remains the existing whole person-name under current PERSONS9/NOM392 and current-decisions.md L19; Wang Lin's fear does not identify Tianyunzi with an actual visible watcher. The original PERSONS current file and effective A used in1703 remain unchanged and valid. No new character, clan or proper technique is proposed in these four joints.

## Reused bounded lexical attachment, not a new blanket decision

Necessary existing domain attachment:
**data/research/sources/reading-extracts/20261101-su1703-jiezi.md**,5844 B / **11938680C255D8AF08D554460C8D046ED93ECD46F74C710E9B824B90A4B9E2A9**; actual author this same producer. It was placed and personally frozen at14:45:04.183600Z. I reread its full short text at15:01:08Z for the actual blood-medium application. Its earlier scope statement remains true; this P adds my present use-specific interpretation instead of rewriting that frozen research.

The recorded primary pages are:
- https://dict.revised.moe.edu.tw/dictView.jsp?ID=90725&la=0&powerMode=0 — MOE 介質, complete entry read14:30:40Z; physical medium is a neighboring expression, not proof of source correction or a mandated physics mechanism.
- https://dict.concised.moe.edu.tw/dictView.jsp?ID=22221&q=1 — MOE 介, full eight-sense entry read in that same pass; mediation and the small-thing association are real but do not attest every complete 介子 formation.
- https://dict.revised.moe.edu.tw/dictView.jsp?ID=79838&la=1&powerMode=0 — MOE 核子作用, complete short entry read14:35:43Z; actual occurrence of written介子 in technical vocabulary, not an up-to-date physics claim or proof of the novel's referent.

No new web reading is claimed for1704. No complete direct介子 headword was obtained in that original bounded pass; that is not proof of absence everywhere and creates no all-history research obligation. No English novel, catalog, author biography or secondary mechanism was consulted. Common lexical contrasts for删除/本遵/想着 do not require importing an external fictional doctrine, and I make no phonetic or etymological claim to settle them.

## Whole-chapter self-check findings and provisional handoff

The real complete read preserves a rising pattern rather than reducing the sequence to a technical summary: outward flight and watchers; inward quiet calculation; seven days, ten more, ten more; fatigue and threatened proliferation; the original body's intervention; increasingly rapid fifth through eighth mergings; the exact3172 count; ninth fusion and immediate instability. These durations remain individually stated and are not collapsed into an invented total.

P25 says approximately ten million and then nearly ten million; P37 says fewer than five million and P39 repeats five million. No modern rounding rule is used to normalize them. Early fusions are pairs; P44 later permits three, four, five and more, so repeated halving is not imposed on the final count. P30 collapse multiplies rather than eliminates restrictions. P52 repeats an unstable split, not debris cleanup. The nine mountainlike restrictions do not establish nine new Origins.

P40–41 preserve blood-red threads in the pupils, the narrator's broad human comparison and Wang Lin's method without medically correcting the fictional anatomy or inserting a new universal biological theory. The gaze's strange rules are apparent, not independently proved. P42 puts two Origin-swords outside each of the three bodies and the avatar in the center; it does not put two swords inside each body or invent six extra Origins. The final giant pupil is an illusory image in blood mist, not an extracted eyeball.

I request independent review of these four complete proposed English-plus-note objects, their real alternatives and costs. The underlying full54 draft and existing whole-chapter checks remain available; no current unrelated chapter waits on this local chain. After root places this P I will personally compare and freeze it in the stated domain. Only after the actual independent chain will I offer the complete final unit and production evidence for standard installation. No chapter acceptance, new receipt, M6 or M7 is claimed.
"""
(s/'1704-four-surfaces-P.md').write_text(out)
b=(s/'1704-four-surfaces-P.md').read_bytes();print(len(b),h(b))
for n in [12,32,39,50]:
 x=d['segments'][n-1];print(n,[(k,len(x[k].encode()),h(x[k].encode()))for k in ['en','notes']])
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
