from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');H=lambda b:hashlib.sha256(b).hexdigest().upper();proofs=[]
for u,pars,oldword,newword in [(1216,[38,40,46],'origin power','primal power'),(1217,[14],'Nirvana Cleansing','Nirvana Clarity')]:
 p=R/f'translation/en/units/SU-{u:06}.json';old=p.read_bytes();j=json.loads(old);changes=[];new=old;expected=json.loads(old)
 for n in pars:
  be=j['segments'][n-1]['en'];assert be.count(oldword)==1;af=be.replace(oldword,newword);assert new.count(be.encode())==1;new=new.replace(be.encode(),af.encode(),1);expected['segments'][n-1]['en']=af;changes.append({'json_pointer':f'/segments/{n-1}/en','source_paragraph_id':f'SU-{u:06}-P{n:04}','before':be,'after':af})
 np=f'data/editorial/m5/local-20261030/v09-1459-1467/production-SU{u}-R2.md';on=j['notes'];assert on=='data/editorial/m5/local-20261030/v09-1211-1218/production-notes.md';new=new.replace(on.encode(),np.encode(),1);expected['notes']=np;assert json.loads(new)==expected
 if u==1216:
  for n in [27,49]:assert json.loads(new)['segments'][n-1]==j['segments'][n-1]
 (S/f'SU{u}-R2.json').write_bytes(new)
 proof={'task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/draft_su228_230_scenes','source_unit_id':f'SU-{u:06}','old':{'path':str(p.relative_to(R)),'bytes':len(old),'sha256':H(old)},'new':{'candidate':f'[historical staging path omitted]{u}-R2.json','bytes':len(new),'sha256':H(new)},'raw_exact_substitutions':changes+[{'json_pointer':'/notes','before':on,'after':np}]};proofs.append(proof)
 carriers='\n\n'.join(f"### P{int(c['source_paragraph_id'].split('-P')[1])}\n\n> {c['after']}"for c in changes)
 body=f'''# SU{u} — exact current-root restoration

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-{u:06}
formal_target: {np}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/draft_su228_230_scenes
state: complete candidate pending root placement and actual domain confirmation

The original author retains all chapter production and its completed full bilingual and continuous-English self-checks. I am responsible only for the newly discovered exact root spans below and this current combination. Original frozen evidence is not rewritten or signed by me. The full original production notes `{on}` (28382 B / 9C23971EA68A4C059CE4194E48EC7857E79C933176D70ECFFA3F9A36D679D1C9) were actually read, including their appended local-A closures. This is not a new whole-chapter approval or M6 review.

## Actual discovery and reading

Reading the actual1216P40 body with its required quantity-discrepancy note revealed origin power for天地元力; reading the1217 production note's stated root led to the actualP14 Nirvana Cleansing. A bounded check of only those two units found exactly1216P38/P40/P46 and1217P14. I read generated1216P37–41/P45–47 and1217P13–15 with their full installed English. No whole-volume search or arbitrary global replace was used. Here the first three occurrences are the power gathered by the Spirit-Subjugating Seal; the fourth is an approximate estimate of three young disciples' cultivation. Neither is a new literal Origin entity, a purifying ability, or an unusual Chinese form requiring a new meaning judgment.

I now restore **{oldword} → {newword}** only at SU{u} P{','.join(map(str,pars))}. Current full literary selections and conditions, not merely display heads, determine that correction. Existing uncertainty, power source descriptions, observation, actions, quantitative tensions and voice remain in their old clauses. No reader note is added or removed by the root correction.

## Exact roots consumed and their limits

- CULTURE current item_records/76, NOM-000614 元力: **primal power**, distinct from original qi, immortal power and technical Origin. The full current literary record was read; its reference-backed item and two old competing renderings were read through `scripts.editorial_delta.read_evidence_selection` from `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json`, SHA123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C. Its old shortlisted Origin Force is not a current license for origin power. The current producer reading original is F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851; current A `/item_adjudications/76`, EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C, inherits the applicable complete cultural judgment. I actually read the complete old `M3-cultural-20261011-complete/adjudication.md`, SHA0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3, and P-BL-producer.md L17/359's explicit three-way distinction. This does not rename every ordinary force or source as primal power.
- 0079 current item_records/35, NOM-000504 净涅: **Nirvana Clarity**. The complete necessary literary fields, current successor operations, item meaning, proposed alternatives, rendering/derivative conditions and current A35 were actually read; a small display truncation in the repeated precedent/item boundary was filled separately, not counted unseen. No claim to read the large structural use-hash inventory or all historical family packages. Reading view `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022.producer.reading.json`, SHAB59816EC81BBB5354E60A10D539052B3E2A0F6831F914A37E275CDEAEB5CB745, declares producer2480558 B/A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B. Current A35 at `M3-N2N4-20261011-0079.cultural-20261022-adjudication/adjudication.json`, SHA485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203, accepts this exact successor and its no-purification/no-moral-purity and aura-versus-real-attainment limits. Old Pure Nie, Nirvana Purification and an unlicensed Cleansing wording do not supersede it. I do not claim any new external source visit or doctrinal equation.

All naming paths above share `data/nomenclature/batches/attempts/`. Current CULTURE reading view SHA BE1F82187D184280A685CB1043C979A839CD8EE9A74D4774943546A29EEF4511. Source remains `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD. These are exact inherited choices, not new literary candidates requiring a fresh naming chain.

## Entire affected final carrier(s)

{carriers}

All existing segment.notes remain byte-identical, including1216P40's several-hundred/hundred-zhang discrepancy. SU1216's separately acceptedP27/P49 full English and their whole mandatory notes are explicitly byte-identical; this correction does not re-open their realm/tier reading. SU1217's rough estimate remains rough, its elder's Nirvana Shattering remains distinct, and its woman/man gaze descriptions are not newly moralized. All other source metadata, paragraphs, title and draft status are untouched.

## Exact deliverable

Old complete unit `{p.relative_to(R)}`: {len(old)} B / `{H(old)}`.
Final complete candidate `[historical staging path omitted]{u}-R2.json`: {len(new)} B / `{H(new)}`.
Only the stated root spans and one top-level notes pointer change; a raw-byte reconstruction and complete JSON comparison assert no other change. Mechanical before/after record is `[historical staging path omitted]`. This note supplies the actual literary judgment and responsibility, not a technical claim of review. Root alone places notes, preserves old bytes, installs and issues the updated volume manifest. Original chapter selfchecks are inherited, not repeated or misattributed. No additional drafted-unit count, no source edit, no M6/M7.
'''
 q=S/f'production-SU{u}-R2.md';q.write_text(body);print(u,'UNIT',len(new),H(new),'NOTES',len(q.read_bytes()),H(q.read_bytes()))
(S/'1216-1217-root-restoration-proof.json').write_text(json.dumps(proofs,ensure_ascii=False,indent=2)+'\n')
