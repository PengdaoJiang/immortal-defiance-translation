from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');H=lambda b:hashlib.sha256(b).hexdigest().upper()
p=R/'translation/en/units/SU-001235.json';old=p.read_bytes();j=json.loads(old);new=old;expected=json.loads(old);changes=[]
for n in [52,53]:
 before=j['segments'][n-1]['en'];assert before.count('Nirvana Cleansing')==1;after=before.replace('Nirvana Cleansing','Nirvana Clarity');assert new.count(before.encode())==1;new=new.replace(before.encode(),after.encode(),1);expected['segments'][n-1]['en']=after;changes.append({'json_pointer':f'/segments/{n-1}/en','before':before,'after':after})
np='data/editorial/m5/local-20261030/v09-1459-1467/production-SU1235-R3.md';on=j['notes'];nn=on+'\n\nNarrow current-root restoration by /root/resume_1307_1314_drafts: '+np
ob=json.dumps(on,ensure_ascii=False).encode();nb=json.dumps(nn,ensure_ascii=False).encode();assert new.count(ob)==1;new=new.replace(ob,nb,1);expected['notes']=nn;assert json.loads(new)==expected;assert expected['segments'][52]['notes']==j['segments'][52]['notes'];(S/'SU1235-R3.json').write_bytes(new)
base=(S/'production-SU1217-R3.md').read_text();root=base.split('- 0079 current item_records/35')[1].split('\n\nAll naming paths')[0]
body=f'''# SU1235 — exact current realm-root restoration

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-001235
formal_target: {np}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/complete_su219_221_drafts
state: final candidate pending root placement and actual domain confirmation

## Actual new reading and bounded responsibility

I actually read the complete current original production note `{on}` (14785 B / {H((R/on).read_bytes())}), including its original full-production, self-check and local-A closures. The original author's whole-chapter translation and completed bilingual and continuous-English checks are inherited, not newly performed or signed by me. I discovered **early Nirvana Cleansing** while reading the actual P53 English and mandatory 阴阳虚实 note as part of the volume producer's combination check. I then read the generated P50–53 with the full English P51–53; this revealed the same older rendering in the directly connected P52 speech. This is a two-speaker cultivation comparison, not a broad term search.

P52 explicitly says 千年净涅 of Lu Yuncong, and P53 says 净涅初期 of the man Mu Bingmei recalls. Both use the exact current realm head 净涅; neither indicates a cleansing action or variant proper name. I restore **Nirvana Clarity** only in P52/P53. The consecutive thousand-year periods, use of pills, speaker change, her pauses and memory, the less-than-two-thousand estimate, her comparison between cultivation and insight, and her confidence about a duel all remain the original author's wording. They remain the respective speakers' claims, not narrator-certified rankings. P53's compressed 阴阳虚实 remains deliberately unresolved with its entire accepted reader note. This inherited root correction does not adjudicate or rewrite that different local object.

## Exact current root and limits actually consumed

- 0079 current item_records/35{root}

All nomenclature paths above share `data/nomenclature/batches/attempts/`. This reading was already completed for the specifically discovered SU1217 P14 occurrence; its valid full root judgment is reused here rather than pretending to have reread it a second time. The current exact choice applies to these two explicit 净涅 occurrences. No new realm name, culture claim, external research or naming adjudication is proposed. Source remains `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD. P52 critical SHA93A7652FC108DEBB3A5FF391221D1A4B914105A14D4060B6C6DEEBD75051FA00; P53 C6D72F6ADA0777BDDC1C7A26AB7F5B042DBF22FD5351FF73F6E2D7596A5C36BC. Neither has a Chinese patch.

## Complete affected final carriers and note state

### P52 — no segment note before or after

{expected['segments'][51]['en']}

### P53 — existing whole note unchanged

{expected['segments'][52]['en']}

**Complete note:** {expected['segments'][52]['notes']}

## Exact combination and provenance

Original formal unit `{p.relative_to(R)}`: {len(old)} B / `{H(old)}`.
Complete candidate `[historical staging path omitted]`: {len(new)} B / `{H(new)}`.

A raw-byte reconstruction and complete JSON equality check permit only these two name spans and an append-only unit.notes suffix. The entire original unit.notes text, including its first production-note edge, is preserved exactly. The added link identifies only my narrow current-root repair; it does not move base authorship or scope into the tail batch. All original source metadata, title, other paragraphs, segment notes, status and formatting remain byte-identical. Proof candidate: `[historical staging path omitted]`.

Root alone places the note, retains the original, installs the exact candidate and updates the actual volume manifest. This is not a new draft-count addition, independent chapter approval, Chinese edit, M6 or M7. The volume producer dossier must bind the eventual final manifest, not freeze the still-current r2 before these actual dependencies change.
'''
q=S/'production-SU1235-R3.md';q.write_text(body);changes.append({'json_pointer':'/notes','before':on,'after':nn});proof={'task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/complete_su219_221_drafts','old':{'path':str(p.relative_to(R)),'bytes':len(old),'sha256':H(old)},'new':{'candidate':str(S/'SU1235-R3.json'),'bytes':len(new),'sha256':H(new)},'notes_candidate':{'path':str(q),'bytes':len(q.read_bytes()),'sha256':H(q.read_bytes())},'exact_changes':changes};(S/'1235-root-restoration-R3-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items()if k!='exact_changes'},ensure_ascii=False))
