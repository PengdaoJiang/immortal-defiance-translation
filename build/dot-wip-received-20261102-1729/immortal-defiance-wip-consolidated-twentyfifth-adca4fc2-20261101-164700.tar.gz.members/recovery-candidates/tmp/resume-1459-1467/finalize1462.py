from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467';P=D/'local-issues/producer/1462-seven-local-objects-P.md';C=D/'local-issues/counter-review/1462-seven-local-objects-C.md';A=D/'local-issues/adjudication/1462-seven-local-objects-A.md'
for f,b,h in [(P,25368,'169E0A99BC67BED4C3AF78DB38980F1962325C04DEBBAE3A89EEFFF55604ACB7'),(C,13461,'7F361DE3EA6CDD3390385EE5CC695BEEF366E4D37D708328735E27F5CD79D0BE'),(A,17016,'E742518C3666EA49A77D5F5CBF47893DA809B2CE996CFC6E4FAB46EC7790EE6E')]:assert len(f.read_bytes())==b and hashlib.sha256(f.read_bytes()).hexdigest().upper()==h
p=P.read_text();j=json.loads((S/'SU1462-working.json').read_text());payload=''
for n in (2,41,43,47,53,63,65):
 section=p.split(f'## Object P{n} —',1)[1].split('\n## ',1)[0];en=section.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0];assert j['segments'][n-1]['en']==en
 if n!=65:nt=section.split('Entire mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0];assert j['segments'][n-1]['notes']==nt
 else:assert 'notes' not in j['segments'][n-1];nt='Absent: no segment note.'
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire note / exact absence:\n\n{nt}\n'
assert len(j['segments'])==65 and [i+1 for i,s in enumerate(j['segments']) if 'notes' in s]==[2,41,43,47,53,63]
(S/'SU1462.json').write_bytes((S/'SU1462-working.json').read_bytes())
prior=(S/'1462-selfcheck-stop.md').read_text();body='Tuosen has not wholly'+prior.split('Tuosen has not wholly',1)[1].split('\n\n2026-10-31 06:29',1)[0];body=body.replace('Root sole formal writer; continue1463–1467 only.','Root remains sole formal writer; the assigned batch ends at1467.').replace('the received出/location competition is held with its whole note','the received出/location competition was held and is now accepted with its whole note')
header='''# SU1462 — full M5 draft with seven exact accepted local combinations

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 06:57 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1462.md`. Root alone formally writes, allocates receipts, receives and commits. This complete65-paragraph draft is ready after this record's exact domain confirmation, independent of other pending units. Status remains draft; the local judgments do not accept an entire chapter, M5, M6 or M7.

## Exact final bytes and generated source

Final `SU1462.json`,22151 B / SHA `B2315555BBEBAA4B1302F102F7BCF36796F4FA4B2B3AC4F4CE2972B34530D0EE`, is byte-for-byte identical to the completed working JSON. All65 ordered one-to-one source anchors; six notes atP2/P41/P43/P47/P53/P63 and explicit absence atP65. No other segment has a note. Top-level notes points to this proposed production record. Formal target `translation/en/units/SU-001462.json` is root-only.

Stable SU-001462, actual declared1472 **第1472章 七星古神！！** / **Seven-Star Ancient God!!**,65 paragraphs; critical `A68C83D4B9DA71C474A5BEF4AC6F4695579666E9B593608791FF8C9DA6882762`. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. SU ordinal is not substituted for the chapter number.

**Accurate patch provenance:** P1's broad No patch statement was wrong; the metadata list is empty but paragraph records retain already accepted global patches. P47 has PATCH-GLOBAL-0003, 不在是→不再是, critical `F7553A9640B6C02C7589B5854997554FC3D95CE485D9633773BB95ECBA578AB3`. P60 has PATCH-GLOBAL-0112, 嘎然而止→戛然而止, critical `62153A1DA27F334322AB211B2DD0CB608196F9F2610CEB98E08A81C6478BD9B3`. I read those actual paragraph records06:54:03 and reported the qualification; A independently states the same boundary. Existing draft and locked carriers already consume the generated critical forms. No prose change or new patch is required, and neither old correction authorizes 下本身→下半身. Frozen P history remains unchanged.

## Completed real author work and local consumption

All65 generated Chinese paragraphs read05:48:00; full draft and complete paired bilingual pass05:50:34; independent continuous-English pass05:51:02. The seven entire carrier/note combinations and local P50 royal-blood restoration were read05:53:05. Formal P personally domain cmp-frozen06:29:00. Complete newly frozen A read06:56:34; complete C read06:56:47. I then compared all seven full en objects, all six complete notes and P65's absent-note state from the locked P to the working JSON: identical. The final whole JSON is copied unchanged. No redundant whole-unit pass or impersonation of independent reviewers' reading.

Exact local chain under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

- Actual P `/root/resume_1307_1314_drafts`: `producer/1462-seven-local-objects-P.md`,25368 B / `169E0A99BC67BED4C3AF78DB38980F1962325C04DEBBAE3A89EEFFF55604ACB7`.
- Actual C `/root/review_1334_source_control`: `counter-review/1462-seven-local-objects-C.md`,13461 B / `7F361DE3EA6CDD3390385EE5CC695BEEF366E4D37D708328735E27F5CD79D0BE`.
- Actual A `/root/adjudicate_v09_pending_chains`: `adjudication/1462-seven-local-objects-A.md`,17016 B / `E742518C3666EA49A77D5F5CBF47893DA809B2CE996CFC6E4FAB46EC7790EE6E`.

A accepts each exact whole combination, no mandatory literary revision. P2's corpse has positive local identification; how can be rhetorical/exclamative as well as interrogative, so so terrifying is a disclosed degree choice. P41's completed transformation follows blurred-to-solid development, while excess remains possible at written过度. P43's below-brow reconstruction has actual downward/body support, yet temporal一下 remains possible even if another temporal phrase follows. P47's lower-body reading follows the first-turn head and second-turn torso, not a general graph substitution.

P53's temporal link need not claim a new lesson or eliminate an actuality-emphasis alternative for实. Second Vermilion Bird is newly accepted here for this actual teacher, not biologic generation, an awakening count or automatic application of1419A/Sixth. Second-generation is still a genuine alternative. The Black Tortoise's strongest strike is a newly judged metonymic tradition description, not a registered full art, literal tortoise-person ownership, proven clan ancestry or change to the teaching planet. Adding Clan's would be viable; its absence is the exact accepted shorter form. P63's within the ninth map follows the immediate internal scene, while outward emergence or an exit construal is not logically impossible; no exit event is inserted. Wind remains a simile, and her perception does not certify the caster's identity.

P65's bare Immortal Venerable is newly accepted in this specific shocked question without a Seven-Colored modifier, personal name, unique office or a solution to the soul identities. The negated killing-by-that-agent proposition remains inside a question, not proof of survival or return. The full composite root was relevant component evidence, not prior permission for this bare use; no public note is the affirmative accepted state. The six other entire notes remain mandatory. These local acceptances do not automatically decide pending1463/1466 exact carriers.

## Exact accepted payloads
'''
end='''

## Reception and boundary

No local hold remains in this65-paragraph unit. Exact source/order/note and final byte checks are complete, and root retains standard pipeline/atomic reception and rollback. The author's fulfilled full checks and these local A decisions do not alter the draft status or create a whole-unit approval receipt. Original P/C/A, real competitors and provenance correction remain visible. Other local chains are not held or accepted by association. No English edition, Chinese edit, global name rule, V10, M6 or M7.
'''
(S/'production-SU1462.md').write_text(header+payload+'\n## Whole-unit literary checks and actual necessary roots\n\n'+body+end)
for f in (S/'SU1462.json',S/'production-SU1462.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
