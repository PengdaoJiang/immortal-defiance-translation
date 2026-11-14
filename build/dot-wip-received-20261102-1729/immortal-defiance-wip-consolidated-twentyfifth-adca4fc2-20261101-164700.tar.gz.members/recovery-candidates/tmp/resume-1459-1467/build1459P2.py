from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');old=S/'SU1459-working.json';d=json.loads(old.read_text());before=d['segments'][32]['en'];assert before.count('Celestials')==1;d['segments'][32]['en']=before.replace('Celestials','immortals');new=S/'SU1459-immortal-restored-working.json';new.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');z={}
for l in (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 x=json.loads(l)
 if x['source_unit_id']=='SU-001459' and 32<=x['ordinal']<=36:z[x['ordinal']]=x
olddata=json.loads(old.read_text());assert {k:v for k,v in d.items() if k!='segments'}=={k:v for k,v in olddata.items() if k!='segments'}
for i,(a,b) in enumerate(zip(olddata['segments'],d['segments'])):
 if i!=32:assert a==b
 else:assert a['notes']==b['notes'] and {k:v for k,v in a.items() if k!='en'}=={k:v for k,v in b.items() if k!='en'}
out='''# SU1459 P33 — original producer P2, one-word substantive root restoration

Actual original producer `/root/resume_1307_1314_drafts`,2026-10-31 06:32 UTC. Proposed formal path `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1459-six-local-objects-P2.md`. Root alone places exact bytes, then this producer personally confirms/freezes. This is the unique successor to P1's complete P33 en/whole note only. Original frozen P1 remains unchanged; its other five objects remain exact P1 objects, supported by C but not yet accepted by A. This P2 does not claim C's identity or confer acceptance.

## Real C consumed and actual response

I read the complete domain C at06:30:31, not merely its summary: `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/counter-review/1459-six-local-objects-C.md`,25115 B / SHA `883E71FA2BBB530CCD45D9F935C8562011A7FACC9CEDAB5456D0DFEDE54B60F1`, actual C `/root/review_1416_1420_surfaces`, personally domain frozen before root supplied it. P1 is `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1459-six-local-objects-P.md`,24514 B / `C3B300B5995A772BAF35EE2F8FFBCB2BC1A8B3E3E406F51EBD4195F148DD4D29`.

C supports complete P21/P24/P27/P31/P53 including their full notes or explicit no-note states. It also finds P33's number sequence, eye-star total, pointing-hand action and voice distinction defensible. Its actual objection is not a formatting omission: Celestials introduces an unsupported plural category in a sentence whose source has not established a new class distinct from the existing immortals. C correctly distinguishes generic class use from a component of some full honorific. My frozen P1's opening statement that Celestial components inherited valid roots was overbroad and unsupported at this actual 仙. I withdraw that inheritance claim for P33. I cannot supply an actually read accepted original that licenses it here; this is an acknowledged earlier error, not a newly discovered old approval.

After considering that argument against the source, I adopt **immortals**, lower case, as the actual generic plural class within Wang's utterance. God/Yao/Demon are forceful clipped three-clan terms in the speech, but their initial capitals do not demand a capitalized independent fourth English species name. The opposing 仙 is the familiar supernatural category being excluded by the declaration, not a new category defined through this wording. Current immortal explicitly does not guarantee literal eternal life or objective attainment. Therefore concern that a speaker's claim might certify immortality is not a sufficient reason to replace this valid root. The existing whole note already confines the declaration to its speaker, and does not need a second note explaining a translator's root correction.

Celestials remains a real English alternative with a more heavenly-class coloration. I do not declare it lexically impossible or permanently forbidden for an appropriately supported future cultural/semantic successor. Here, however, P1 supplied no reason why this concrete 仙 should change the current word family, and no evidence of a separately disclosed referent. Transcendents is another plausible cultural rendering retained by the original as a professional comparison, but is not the selected recurring English here. The current root and its voice limits meet the actual need with less unsupported classification. This is a responsible decision about this carrier, not blind compliance with C or a global replacement order.

## Exact complete P33 successor

Source SU-001459-P0033; critical SHA `C62BD935B19B2838F1B656B5AA85B132973BE2487830074D39BEAAAD081BF5E6`. Generated source and unit metadata identities are exactly those locked in P1/C; unit critical `E1C6EB87FE352F6AB81DB3DE423DA9615AC8D15C9A00943EE55A55E0ACC5F5A8`, declared chapter1469,57 paragraphs. No source graph or patch changed.

Complete Chinese:

'''+z[33]['zh_critical'].strip()+ '\n\nComplete replacement en:\n\n'+d['segments'][32]['en']+'\n\nEntire mandatory segment.notes, byte-for-byte unchanged from P1:\n\n'+d['segments'][32]['notes']+'''

The number/adverb sequence and the full note are not rewritten to conceal the original Celestials disagreement. Six is still presented before nine without asserting a duration, 成 is not changed to 从, the eye total is still12→18 rather than18 per eye, and the declaration remains a character's utterance. A plain replacing of the sentence by an isolated immortals token would be an inadequate carrier; the complete paragraph and entire note above are the actual submitted object.

## Exact effective root consumed

The current SPECIES/1 NOM-000025 meaning, exact selection, selected design and complete current item A were reread06:30:50 through `data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022.producer.reading.json` and its locked original, plus `data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022-adjudication/adjudication.json`. P2448636 B / `ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA`; A78387 B / `3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3`. Selected REND-004366 is immortal; the early father's speech does not certify that every cultivator has ascended, and later tighter meanings require their own context. This is not a mechanical assertion that the early village referent is identical to every later individual immortal.

More directly applicable is the complete actual P line L12, reread06:30:40 from pinned Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`: `data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md`,42619 B / `51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984`. It provides **immortal / an immortal / immortals**, lower-case ordinary class references, capitalized direct respectful address, and the distinction between ordinary reverential language and Immortal Realm beings without promising eternal life. Here no one is being respectfully addressed as Immortal; the plural class is the object of no. Its existing register and scope therefore apply naturally, while source-specific speaker attribution remains intact. The current item A inherits the exact effective species A `data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md`,SHA `0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163`; I do not claim a new full reread of the whole species A.

## Necessary complete local Chinese, not another whole-chain mirror
'''
for n in (32,34,35,36):out+=f'\nSU-001459-P{n:04d}: {z[n]["zh_critical"].strip()}\n'
out+='''
## Exact working combination and stop boundary

The old working JSON is preserved under its original name and identity. A separate proposed working successor changes only one occurrence **Celestials → immortals** in P33.en. Top-level fields, all other56 paragraphs, every segment note, the source anchor array and the five unaffected P objects are mechanically identical. Whole-unit author checks are inherited; the new complete P33 en with the unchanged full note receives a bounded bilingual and English read now. It does not require a repeat whole57-paragraph pass. The other pending units' corresponding surfaces remain under their own actual scopes; this does not pre-approve any independent C/A there or revise the frozen1460P.

Root placement then original-producer domain cmp is still required; different real C must examine this necessary response, then A the full effective combination. No new name ID, global Celestial substitution, source correction, English edition, formal unit write, M6/M7 orV10.
'''
out+=f'\nOld working:20217 B / `72B25FBAE2AFDD967958A2535E9424B8C3ABE2D26EC9D1D8474AB47DB7D46B3D`. New proposed working:{len(new.read_bytes())} B / `{hashlib.sha256(new.read_bytes()).hexdigest().upper()}`. The scratch is not the permanent domain dependency; the final production record will lock the actual accepted combination after A.\n'
q=S/'1459-six-local-objects-P2.md';q.write_text(out)
print(z[33]['zh_critical']);print(d['segments'][32]['en']);print(d['segments'][32]['notes'])
for q in (q,new):print(q.name,len(q.read_bytes()),hashlib.sha256(q.read_bytes()).hexdigest().upper())
