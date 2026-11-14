from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parents[1]; domain='data/editorial/m5/local-20261031/v10-1556-1563/'
changes=[]; locks=[]
for u,ps in [(1556,[45,50,53,55,56]),(1557,[6,43,47])]:
 f=r/'candidates'/f'SU-{u:06}.json'; old=f.read_bytes(); snap=r/'working'/f'SU-{u:06}-before-current-forms-01.json'; assert not snap.exists();snap.write_bytes(old); d=json.loads(old)
 for p in d['segments']:
  n=int(p['source_paragraph_ids'][0].rsplit('P',1)[1]); before=p['en']
  if n in ps:
   assert before.count('transfer formation')==1
   p['en']=before.replace('transfer formation','teleportation formation')
   kind='restore_existing_controlled_root'
  elif u==1556 and n==54:
   assert before.count('light of transfer')==1
   p['en']=before.replace('light of transfer','light of teleportation')
   kind='author_ordinary_process_wording'
  else:continue
  changes.append({'source_unit_id':d['source_unit_id'],'source_paragraph_id':p['source_paragraph_ids'][0],'kind':kind,'old_en':before,'new_en':p['en'],'old_en_sha256':hashlib.sha256(before.encode()).hexdigest().upper(),'new_en_sha256':hashlib.sha256(p['en'].encode()).hexdigest().upper(),'notes_unchanged':True})
 d['notes']=domain+f'production-SU-{u:06}.md; '+domain+'production-current-forms-01.md'
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 now=f.read_bytes(); locks.append({'unit':d['source_unit_id'],'old_bytes':len(old),'old_sha256':hashlib.sha256(old).hexdigest().upper(),'new_bytes':len(now),'new_sha256':hashlib.sha256(now).hexdigest().upper(),'segment_changes':sum(x['source_unit_id']==d['source_unit_id'] for x in changes)})
 # all fields and notes outside exact en changes + chapter notes unchanged
 o=json.loads(old);assert all(d[k]==o[k] for k in d if k not in ('segments','notes'))
 for a,z in zip(o['segments'],d['segments']): assert {k:v for k,v in a.items() if k!='en'}=={k:v for k,v in z.items() if k!='en'}
 for p in ([12,33] if u==1556 else [12,40,42,49,52]):assert o['segments'][p-1]==d['segments'][p-1]
(r/'current-forms-01').mkdir(exist_ok=True)
f=r/'current-forms-01/corrections.jsonl';assert not f.exists();f.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in changes))
(r/'working/current-forms-01-locks.json').write_text(json.dumps(locks,indent=2)+'\n')
print(json.dumps(locks,indent=2));print('CORRECTIONS',len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
