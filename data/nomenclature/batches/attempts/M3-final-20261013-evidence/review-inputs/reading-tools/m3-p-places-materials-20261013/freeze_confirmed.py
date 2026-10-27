"""Serialize the human-readable decisions of the actual P; not a literary classifier."""
import json, hashlib, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
IDENTITY='/root/m3_p_places_materials'
BASE=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
OUT=(ROOT/sys.argv[1]).resolve()
assert OUT.is_relative_to(ROOT/'build/native-construction/m3-p-places-materials-20261013')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def ref(p): return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def jl(p,x):p.write_text(''.join(json.dumps(y,ensure_ascii=False,separators=(',',':'))+'\n' for y in x),'utf-8')
if (OUT/'output-locks.json').exists():
 for x in json.loads((OUT/'output-locks.json').read_text('utf-8'))['files']:
  assert ref(ROOT/x['path'])==x,x['path']
 print('Frozen output locks verified; refusing to write.');sys.exit()
plan=json.loads((OUT/'confirmation-plan.json').read_text('utf-8'));pkg=plan['package']
hp=BASE/'handoff-names-places-v8-20261013.json'
assert sha(hp)=='5D8A175EF531A2F0D5844ACC5613E85F8FBBE5BF3F225642A0754DF39DE67B5E'
h=json.loads(hp.read_text('utf-8'));b=next(x for x in h['stable_packages'] if x['batch_id'].endswith('-'+pkg))
pp=ROOT/b.get('latest_producer_path',b['producer_path']);o=json.loads(pp.read_text('utf-8'))
assert sha(pp)==plan['candidate_sha256']; assert o['subject_sha256']==plan['subject_sha256']
folder=pp.parent/pp.name.removesuffix('.producer.json');inputs={}
def add(p): inputs[p.relative_to(ROOT).as_posix()]=ref(p)
for p in [hp,pp,Path(__file__),OUT/'confirmation-plan.json',OUT/'confirmation.md']:add(p)
for a in o['attachments']:
 p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'];assert p.stat().st_size==a['bytes'];add(p)
archive=ROOT/o['complete_literary_evidence_archive']['candidate_local_path'];assert sha(archive)==o['complete_literary_evidence_archive']['sha256'];add(archive)
index=json.loads(archive.read_text('utf-8'))
bindings=[]
for a in index['files']:
 if not any(a['original_path'].startswith(prefix) for prefix in plan['archive_prefixes']):continue
 p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'];assert p.stat().st_size==a['bytes'];add(p);bindings.append(a)
for path in plan['exact_inputs']:
 p=ROOT/path;add(p)
 if path.startswith(('build/cli-construction/','data/nomenclature/batches/attempts/')):
  found=[a for a in index['files'] if a['sha256']==sha(p) and (a['original_path']==path or a['original_path'].endswith(path.replace('/','__')) or a['original_path'].endswith('/'+p.name))]
  assert found,('No exact archived chain file',path)
  for a in found:
   q=ROOT/a['candidate_local_path'];assert sha(q)==sha(p);add(q)
   if a not in bindings:bindings.append(a)
meta={'source_critical_sha256','source_map_path','source_map_line','representation_lineage','source_record','candidate_status','predecessor_english_surface','source_unit_id','source_use_id','paragraph_id','source_kind','selected_rendering_id','source_record_key','source_sha256','path','sha256','line','task_id','start','end'}
def semantic(x):
 if isinstance(x,dict):return {k:semantic(v) for k,v in x.items() if k not in meta}
 if isinstance(x,list):return [semantic(v) for v in x]
 return x
rows=[json.loads(x) for x in (folder/'actual-use-current.jsonl').read_text('utf-8').splitlines()];groups={}
for n,r in enumerate(rows,1):
 p=r['current_projection']['payload'];p=p.get('after',p);s=semantic(p);key=json.dumps(s,ensure_ascii=False,sort_keys=True)
 groups.setdefault(key,{'group':len(groups)+1,'aggregate_lines_1_based':[],'exact_current_semantic_fields':s})['aggregate_lines_1_based'].append(n)
assert len(rows)==plan['current_records'];assert len(groups)==plan['semantic_groups']
assert len(o['item_records'])==plan['items']
jl(OUT/'current-use-reading-groups.jsonl',groups.values());jl(OUT/'archive-bindings.jsonl',bindings)
write(OUT/'input-locks.json',{'producer_task_id':IDENTITY,'files':sorted(inputs.values(),key=lambda x:x['path']),'read_boundary':'Hash availability is not a claim of literary rereading; see confirmation.md.'})
write(OUT/'confirmation-checks.json',{'producer_task_id':IDENTITY,'package':pkg,'candidate':ref(pp),'items':len(o['item_records']),'current_aggregate_records':len(rows),'complete_semantic_groups':len(groups),'attachments':len(o['attachments']),'exact_archive_bindings':len(bindings),'input_files':len(inputs),'governed_fields_changed':[],'counter_review_or_acceptance':False})
o['candidate_state']='confirmed and frozen by the actual original literary producer for distinct independent C/A; not accepted or installed'
o['mechanical_preparation']['final_producer_confirmed']=True
o['producer_task_id']=IDENTITY
o['actual_producer_confirmation']={'task_id':IDENTITY,'date':'2026-10-13','role':'producer','scope_id':o['batch_id'],'exact_mechanical_input':ref(pp),'subject_sha256':o['subject_sha256'],'input_manifest_sha256':o['input_manifest_sha256'],'item_count':len(o['item_records']),'actual_use_aggregate_record_count':len(rows),'governed_item_records_unchanged':True,'confirmation_and_interpretation_artifacts':[ref(OUT/p) for p in ['confirmation.md','current-use-reading-groups.jsonl','archive-bindings.jsonl','input-locks.json','confirmation-checks.json']],'literary_priority':plan['literary_priority'],'new_P_judgments':plan['new_P_judgments'],'not_claimed':['independent counter-review','adjudication','formal receipt','installation','M3 acceptance','new complete M2 guard','other packages','M4 or translation']}
write(OUT/'producer.json',o)
for k in ['item_records','attachments','subject_sha256','input_manifest_sha256','input_manifest']:assert o[k]==json.loads(pp.read_text('utf-8'))[k]
write(OUT/'output-locks.json',{'producer_task_id':IDENTITY,'status':'actual final P frozen; distinct independent C/A required; not accepted','files':[ref(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='output-locks.json'],'self_hash_policy':'output-locks.json itself is hashed in the handoff message, not recursively in this file'})
print(json.dumps({'package':pkg,'producer':ref(OUT/'producer.json'),'input':ref(OUT/'input-locks.json'),'output':ref(OUT/'output-locks.json'),'subject_sha256':o['subject_sha256'],'checks':json.loads((OUT/'confirmation-checks.json').read_text('utf-8'))},ensure_ascii=False))
