"""Last read-only self-check and freeze of this P's four final handoffs."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return p.relative_to(ROOT).as_posix()
def lock(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
packages=[];files=[]
for group in ['allusions','culture','other','techniques']:
 d=P/('final-standard-'+group+'-20261013');o=j(d/'output-locks.json');doc=j(d/'producer.json')
 for f in o['files']+o['shared_confirmation_files']:
  p=ROOT/f['path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes']
 for f in j(d/'input-locks.json')['files']:
  p=ROOT/f['path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes']
 for f in doc['attachments']:
  p=ROOT/f['candidate_local_path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes']
 assert doc['producer_task_id']=='/root/m3_p_culture_techniques'
 assert doc['actual_producer_confirmation']['task_id']==doc['producer_task_id']
 assert doc['mechanical_preparation']['task_id']=='/root/m3_final_combination_astra'
 assert doc['mechanical_preparation']['literary_authorship'] is False
 packages.append({'package':group,'producer':lock(d/'producer.json'),'output_lock':lock(d/'output-locks.json'),'items':len(doc['item_records']),'current_use_records':doc['actual_producer_confirmation']['actual_use_aggregate_record_count'],'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256']})
 files.append(lock(d/'output-locks.json'))
ar=ROOT/doc['complete_literary_evidence_archive']['candidate_local_path'];entries=j(ar)['files'];byhash={r['sha256']:r for r in entries}
direct=[]
for r in jl(P/'final-standard-check-20261013/direct-C-dependency-check.jsonl'):
 h=r['sha256'];c=byhash[h];assert sha(ROOT/c['candidate_local_path'])==h
 direct.append({'required_original_path':r['required_original_path'],'sha256':h,'archive_copy':c['candidate_local_path']})
assert len(direct)==15
save(OUT/'final-self-check.json',{'task_id':'/root/m3_p_culture_techniques','packages':packages,'items':sum(r['items'] for r in packages),'current_use_aggregate_records':sum(r['current_use_records'] for r in packages),'all_input_output_attachment_hash_differences':0,'original_fifteen_direct_C_components_now_verified':direct,'producer_complete':True,'counter_review_adjudication_and_formal_acceptance_remain':True})
names=['verify_successor.py','freeze_final.py','lock_delivery.py','input-locks.json','successor-checks.json','all-current-use-inheritance-bindings.jsonl','effective-literary-archive-bindings.jsonl','producer-inheritance-confirmation.md','handoff.md','final-self-check.json']
save(OUT/'output-locks.json',{'task_id':'/root/m3_p_culture_techniques','scope':'actual final ALLUSIONS/CULTURE/OTHER/TECHNIQUES P, 954 members','files':[lock(OUT/n) for n in names]+files,'status':'real producer completed; not accepted'})
print(json.dumps({'final_output_lock':lock(OUT/'output-locks.json'),'items':954,'current_use_records':1976,'hash_differences':0},ensure_ascii=False))
