from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');H=lambda b:hashlib.sha256(b).hexdigest().upper();rows=[]
for u,rep in [(1284,{3:[('Seven-Colored Realm','Seven-Hued Realm'),('Nirvana Cleansing','Nirvana Clarity')],13:[('Nirvana Cleansing','Nirvana Clarity')],22:[('Nirvana Cleansing','Nirvana Clarity')]}),(1287,{45:[("Heaven's Dao",'the Heavenly Dao')]})]:
 p=R/f'translation/en/units/SU-{u:06}.json';old=p.read_bytes();j=json.loads(old);new=old;exp=json.loads(old);changes=[]
 for n,rs in rep.items():
  be=j['segments'][n-1]['en'];af=be
  for a,b in rs:assert af.count(a)==1;af=af.replace(a,b)
  assert new.count(be.encode())==1;new=new.replace(be.encode(),af.encode(),1);exp['segments'][n-1]['en']=af;changes.append({'json_pointer':f'/segments/{n-1}/en','before':be,'after':af})
 np=f'data/editorial/m5/local-20261030/v09-1459-1467/production-SU{u}-R3.md';on=j['notes'];nn=on+'\n\nNarrow current-root restoration by /root/resume_1307_1314_drafts: '+np;ob=json.dumps(on,ensure_ascii=False).encode();nb=json.dumps(nn,ensure_ascii=False).encode();assert new.count(ob)==1;new=new.replace(ob,nb,1);exp['notes']=nn;assert json.loads(new)==exp;out=S/f'SU{u}-R3.json';out.write_bytes(new)
 root='''- 0079 current item_records/35 NOM-000504 净涅 selects **Nirvana Clarity**, not Cleansing. The complete necessary literary fields, successor conditions, alternatives and current A35 were actually read in the preceding narrow1217 correction; I reuse that valid reading here. Reading view `M3-N2N4-20261011-0079.cultural-20261022.producer.reading.json`, SHA B59816EC81BBB5354E60A10D539052B3E2A0F6831F914A37E275CDEAEB5CB745, binds original P A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B. Current `M3-N2N4-20261011-0079.cultural-20261022-adjudication/adjudication.json` A35, SHA485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203, accepts the same root and no-purification/no-moral-purity and aura-versus-attainment limits. These three actual occurrences explicitly describe a transition out of 净涅大圆满, not a cleansing action.
- PLACES current item_records/128 NOM-000990 / ENT-0458 selects **the Seven-Hued Realm**. I actually read the complete expanded record through `read_evidence_selection`, original P D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948 and reading view `M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json` C8F7D232A69BEBBAAEEB4FDFC2072E744BAB5ABA860C585DC509BA3A45A696D4, current matching A128 in `M3-N2N4-20261011-PLACES.m5-three-existing-20261022-adjudication/adjudication.json` CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10, original `M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` L124 (0B7B4B91B6DCFDEFA6101F369B640BC3F27FB629CCC9A7051EA9CE80C83BF78A), and the complete effective `M3-places-20261011-delegated-final/adjudication.md` (4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93); its initially truncated middle was filled separately. The original explicitly compares but does not select Seven-Colored Realm. This is Cangsongzi's provisional place name, not an ancient true name; no merger with other seven-colored spaces or Zhaohe's separate realm. The actual P3 recalls the Dao Fruit episode in that same earlier Seven-Hued Realm, not mere colorful light. A failed guessed reading-A filename was not counted as reading; the actual A above was then read.'''
 if u==1287:root='''Current CULTURE item_records/18 NOM-000197 selects **the Heavenly Dao**. I actually read the full current record and current A18, original `M3-cultural-20261011-complete/P-CU-producer.md` L28–44 and the complete effective old cultural A for the1170 seam question. P-CU L38 explicitly withdraws the former BZ Heaven's Dao and allows the Dao of Heaven conditionally in ordinary exposition. Exact paths/locks: `M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json` BE1F82187D184280A685CB1043C979A839CD8EE9A74D4774943546A29EEF4511, declaring P F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851; `M3-N2N4-20261011-CULTURE.cultural-20261022-adjudication/adjudication.json` EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C; P-CU C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623; old `M3-cultural-20261011-complete/adjudication.md` 0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3.

This actual P45 says 天道 in ordinary comparative reported speech. It is not1170/1174's compressed 天之道 verse and does not possess that separate exact poetic A's Heaven's Way condition. Restoring the current root here does not authorize changing either poem mechanically. The neighboring P46 reported maxim and the named Boundless Ordeal retain their different generic/named levels. “It is rumored” still governs the parity, and the lethal-ordeal assertion remains the Supreme Elder's speech, not my or the narrator's universal guarantee.'''
 local=('I read generated1284P1–4/P11–14/P20–23 and their entire installed English. The previously sealed Dao Fruit power, suppressed cultivation, deliberate release for Li Qianmei, breakthrough into early and then middle Nirvana Shattering, and ten-year insight state retain their sequence. Only P3 place/realm and P13/P22 realm heads change. No Dao Realm owner is transferred to the ordinary state of insight.'if u==1284 else'I read generated1287P43–46 with their complete installed English. The aged voice, respectful identification, middle-aged visible man, slow speech, rumor and escalating concern remain distinct. Only P45 Heaven\'s Dao changes to the Heavenly Dao; the new article belongs to the licensed head. No sentence polarity, strength, attribution or note changes.')
 carriers='\n\n'.join(f"### P{n} — unchanged no-note state\n\n{exp['segments'][n-1]['en']}"for n in rep)
 body=f'''# SU{u} — exact current-root restoration

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-{u:06}
formal_target: {np}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/complete_su219_221_drafts
state: final candidate pending root placement and actual author domain confirmation

## Actual responsibility, discovery and reading

I read the complete current original production notes `{on}`, 20164 B / AFCF7DA48D1D39ECD4C4626AC090D84791BF39EC72A8375446EDCDB48FB08BD4. Its original full translation and both self-check passes remain the original author's actual work, not mine. The note's explicit old-form inheritance assertion prompted only this exact actual-unit check; the installed full carriers and Chinese confirmed the old roots. No whole-volume search was done. The original author is unavailable; root assigned my actual new volume-producer responsibility rather than pretending to obtain its consent.

{local}

## Exact effective naming judgments actually consumed

All naming paths below are relative to `data/nomenclature/batches/attempts/`.

{root}

The already accepted literary choices are inherited, not reopened or promoted into new names. No external edition or external research was consulted. The generated paragraph original remains `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD. None of these source paragraphs has an active patch; no Chinese is changed.

## Entire affected final carriers

{carriers}

## Exact combination

Original formal unit `{p.relative_to(R)}`: {len(old)} B / `{H(old)}`.
Complete candidate `{out}`: {len(new)} B / `{H(new)}`.

Only the specified root spans and an append-only unit.notes suffix change. Original unit.notes is preserved as an exact full prefix, including its original first production edge; the appended link assigns only this narrow successor to my actual identity. All other raw bytes, fields, title, paragraph order, source hashes and draft status remain unchanged. All segment notes/no-note states are unchanged. Raw reconstruction and complete JSON equality prove the stated mechanical difference, not literary quality; proof `[historical staging path omitted]` records the exact fields. Root alone places, installs and supplies a new final volume manifest. No new draft-count addition, whole-chapter approval, M6 or M7.
'''
 q=S/f'production-SU{u}-R3.md';q.write_text(body);changes.append({'json_pointer':'/notes','before':on,'after':nn});row={'source_unit_id':f'SU-{u:06}','task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/complete_su219_221_drafts','old':{'path':str(p.relative_to(R)),'bytes':len(old),'sha256':H(old)},'new':{'candidate':str(out),'bytes':len(new),'sha256':H(new)},'notes_candidate':{'path':str(q),'bytes':len(q.read_bytes()),'sha256':H(q.read_bytes())},'exact_changes':changes};rows.append(row);print(json.dumps({k:v for k,v in row.items()if k!='exact_changes'},ensure_ascii=False))
(S/'1284-1287-root-restoration-R3-proof.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
