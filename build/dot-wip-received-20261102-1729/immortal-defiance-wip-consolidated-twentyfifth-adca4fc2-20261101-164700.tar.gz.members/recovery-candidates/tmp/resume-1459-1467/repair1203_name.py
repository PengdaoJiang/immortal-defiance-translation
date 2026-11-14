from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');p=R/'translation/en/units/SU-001203.json';old=p.read_bytes();j=json.loads(old);before=j['segments'][24]['en'];after=before.replace('Qing Lin','Qinglin');assert before.count('Qing Lin')==1 and before!=after
npath='data/editorial/m5/local-20261030/v09-1459-1467/production-SU1203-R2.md';oldnp=j['notes'];assert oldnp=='data/editorial/m5/local-20261030/v09-1203-1210/production-notes.md'
new=old.replace(before.encode(),after.encode(),1);assert new.count(oldnp.encode())==1;new=new.replace(oldnp.encode(),npath.encode(),1)
k=json.loads(new);assert k['segments'][24]['en']==after
expected=json.loads(old);expected['segments'][24]['en']=after;expected['notes']=npath;assert k==expected
out=S/'SU1203-R2.json';out.write_bytes(new);H=lambda b:hashlib.sha256(b).hexdigest().upper();proof={'task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/complete_su219_221_drafts','scope':'SU-001203-P0025.en plus top-level notes pointer','old':{'path':'translation/en/units/SU-001203.json','bytes':len(old),'sha256':H(old)},'new':{'candidate':str(out),'bytes':len(new),'sha256':H(new)},'changes':[{'json_pointer':'/segments/24/en','before':before,'after':after},{'json_pointer':'/notes','before':oldnp,'after':npath}],'raw_byte_reconstruction':'exactly one Qing Lin→Qinglin within P25 and one old→new production pointer; all other original bytes unchanged'};(S/'1203-name-restoration-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
text=f'''# SU1203 — current Qinglin root restoration

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-001203-P0025
formal_target: {npath}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/complete_su219_221_drafts
state: complete candidate; pending root domain placement and my exact confirmation

## Actual finding and responsibility

The original eight-unit producer's complete64-paragraph bilingual self-check and continuous English reading remain its actual work, as recorded in `{oldnp}` (18460 B / E470A734C0AC20E3B9AB920EE791A22F1773784EA30E437B17AD954F0CA721AC). I do not impersonate that author, rewrite its frozen notes, or claim to have newly read the whole chapter. Its notes' claim that Qing Lin is the unchanged root is inaccurate for this exact name; that historical statement is retained, not authorization for the spelling.

I have now actually read the full current PERSONS item_records/21 (NOM-000571, 青霖), including the complete structure, selected form, owner and conditions, its current item A21, current-decisions.md L26 and the complete inherited PERSONS A. I read generated1203P23–27 and the corresponding installed English. Qing霖 appears in the Rain Immortal Realm confrontation with Tuosen; there is no new surname declaration, Chinese name variant or second person at P25. The exact current original row expressly rejects **Qing Lin** and selects **Qinglin**, preserving the whole name and uncertain surname structure. This is therefore a narrow consumption of an already accepted root, not a new name proposal or a merger of bodies, occupants or identities.

The root matches the actual Qinglin of1183P26–27 whose installed passages were also read; that neighboring spelling alone was not my authority. I introduce no Azure/Blue Rain etymology or new ancestry. The actual1203 confrontation remains narratorial occurrence, while the content of their conversation and Tuosen's destination remain unknown. Tuosen's long silence, nod, turn, companions and departure retain their clauses untouched.

## Complete affected carrier

Source P25:
> 就在其将要出手的刹那，在雨之仙界外，青霖出现，二人之间不知有何交谈，但事后，拓森沉默很久，点了点头，转身离去，消失在了联盟星域，带着他众多被操控的上古炼气士，不知去了何处。

Final entire P25.en:
> {after}

P25.notes remains absent. No new ambiguity or reader-note obligation is introduced by restoring the settled spelling. All other63paragraphs, all old segment notes and source metadata, title, status and source anchors remain byte-for-byte inherited. The complete old chapter checks are reused, and this carrier was reread with its local sequence; no new whole-chapter A or M6 claim.

## Exact inherited roots actually consumed

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`, SHA57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683; declared original3574418 B /766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E, item_records/21. It binds the current whole-name choice and structure, not only a display head.
- Matching current `M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json`, SHA6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9, item_adjudications/21: accepted unchanged valid A.
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md` L26, SHA82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478: explicitly Qinglin, not Qing Lin; body/possessor distinctions remain.
- Same directory `adjudication.md`, SHA3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1, complete actual read: adopts the applicable199-item combination with exact exceptions; none changes this1203spelling. The old build addresses remain historical provenance, not newly resurrected dependencies.
- Generated `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD; only actual1203P23–27 newly read here.

## Exact delivery and scope

Old complete unit: {len(old)} B / `{H(old)}`.
Final complete candidate `[historical staging path omitted]`: {len(new)} B / `{H(new)}`.
Formal prose target: `translation/en/units/SU-001203.json`.

A raw reconstruction independently asserted only P25's one name token and the top-level production pointer change; JSON structural comparison agrees. The scratch `1203-name-restoration-proof.json` supplies exact before/after fields; it is mechanical evidence, not a second literary author. This note contains the substantive inherited conditions and actual new judgment. Root alone preserves the old formal bytes, installs the new combination, updates the volume manifest and records formal receipt. The volume must bind that new manifest rather than silently reuse r2. No added chapter count and no new whole-name adjudication or full-volume term sweep.
'''
q=S/'production-SU1203-R2.md';q.write_text(text);print('CANDIDATE',out,len(new),H(new));print('NOTES',q,len(q.read_bytes()),H(q.read_bytes()));print('PROOF',H((S/'1203-name-restoration-proof.json').read_bytes()))
