"""Apply locked original-P PERSONS interfaces; original historical bytes survive."""
import argparse,copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
JOB=ROOT/'build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-01';JL='62BAF8EA54699A0F1176C81E3E51BDD7D5F4DE7A25AA9E6E73C9EC70BE391405'
P=ROOT/'build/native-construction/m3-p-names-titles-20261013/final-v8-local-successor-20261013';PL='341614584B78D17A0CB3699DB11899FD4D93E7F91FB26959B09254869B8DDDDB'
PRE=WORK/'all-scopes-v11';OUT=WORK/'all-scopes-v12';AR=WORK/'evidence-archive-v15';STD=WORK/'standard-package-persons-v16'
BATCH='M3-N2N4-20261011-PERSONS';BASE='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OLDROOT=WORK/'standard-packages-names-places-v8/installation-root'

def prepare():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','85D27EC06FFFD20FEF892163866AC7358EEA48ED4561CCE60ABD595C0844FE7F'),verify(JOB/'output-locks.json',JL),verify(JOB/'input-locks.json',sha(JOB/'input-locks.json')),verify(P/'output-locks.json',PL)]
 dest=OUT/'candidate-root';draft=OUT/'standard-draft-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.glob('*.tsv'):shutil.copyfile(p,OUT/p.name)
 shutil.copyfile(PRE/'successor-id-allocation.jsonl',OUT/'successor-id-allocation.jsonl')
 shutil.copytree(OLDROOT/BASE,draft/BASE);shutil.copyfile(OLDROOT/(BASE+'.producer.json'),draft/(BASE+'.producer.json'))
 loaded={};columns={};audit=[]
 def target(path):
  if '/all-scopes-v7/candidate-root/' in path:return dest/path.split('/all-scopes-v7/candidate-root/',1)[1]
  assert '/standard-packages-names-places-v8/installation-root/' in path,path
  return draft/path.split('/standard-packages-names-places-v8/installation-root/',1)[1]
 def get(path):
  p=target(path)
  if p not in loaded:
   if p.suffix=='.tsv':columns[p],loaded[p]=load_table(p)
   elif p.suffix=='.jsonl':loaded[p]=jl(p)
   else:loaded[p]=js(p)
  return p,loaded[p]
 def location(d,field=None):
  p,obj=get(d['path'])
  if p.suffix=='.tsv':
   match=[r for r in obj if all(r[k]==v for k,v in d['row_key'].items())];assert len(match)==1
   return match[0],d.get('field',field)
  if p.suffix=='.jsonl':obj=obj[d['line_1_based']-1]
  return pointer(obj,d['json_pointer'])
 for r in jl(JOB/'field-interfaces.jsonl'):
  op=r['full_original_P_operation']
  for d in r['exact_current_destinations']:
   obj,k=location(d,op['field']);assert obj[k]==d['before'],(d['path'],d.get('json_pointer'),k,obj[k],d['before']);obj[k]=copy.deepcopy(d['after']);audit.append({'source':d,'applied_after_equal':True})
 assert len(audit)==100
 for r in jl(JOB/'derived-current-interfaces.jsonl'):
  d=r['destination'];obj,k=location(d);assert obj[k]==d['before'];obj[k]=copy.deepcopy(d['after']);audit.append({'derived_source':d,'applied_after_equal':True})
 textops=0
 for r in jl(JOB/'textual-interfaces.jsonl'):
  for d in r['candidate_current_matches']:
   obj,k=location(d);assert obj[k]==d['before'];obj[k]=copy.deepcopy(d['after']);textops+=1
 assert textops==2
 # Preserve every specifically enumerated historical field before adding new
 # current-priority objects. No value-based global string search or mutation.
 preserved=jl(JOB/'preserved-carriers.jsonl')
 for r in preserved:
  obj,k=location(r)
  if 'before_preserved_exact' in r:assert obj[k]==r['before_preserved_exact']
  elif 'full_original_record' in r:
   _,arr=get(r['path']);assert arr[r['line_1_based']-1]==r['full_original_record']
 for r in jl(JOB/'current-chain-bindings.jsonl'):
  for s in r['current_binding_sites']:
   if s.get('json_pointer','').endswith('/conditional_carrier'):
    obj,k=location(s);assert obj[k]==s['before'];obj[k]=copy.deepcopy(s['after_exact_candidate_payload'])
   elif s['path'].endswith('handoffs.jsonl'):
    _,arr=get(s['path']);h=arr[s['line_1_based']-1];assert h['item_id']==r['item_id']
    h.setdefault('current_original_P_operations',[]).extend(copy.deepcopy(r['full_original_P_field_operations']))
    h['current_local_successor_priority']=copy.deepcopy(r)
 # Save all exact current fields, both all-scope and package duplicates.
 for path,obj in loaded.items():
  if path.suffix=='.tsv':write_tsv(path,columns[path],obj)
  elif path.suffix=='.jsonl':savejl(path,obj)
  else:save(path,obj)
 mat=dest/'materialization';folder=draft/BASE;doc=js(draft/(BASE+'.producer.json'));old=js(OLDROOT/(BASE+'.producer.json'));by={r['item_id']:r for r in doc['item_records']}
 conditions=jl(mat/'conditional-forms-and-local-limits.jsonl');localconditions=jl(folder/'conditional-forms-and-local-limits.jsonl')
 for r in jl(JOB/'conditional-carrier-wrappers.jsonl'):
  i=r['item_id'];assert all(x['item_id']!=i for x in conditions+localconditions)
  c=copy.deepcopy(r['complete_conditional_carrier_payload']);conditions.append(c);localconditions.append(c);assert by[i]['actual_uses']['conditional_carrier']==c
 savejl(mat/'conditional-forms-and-local-limits.jsonl',conditions);savejl(folder/'conditional-forms-and-local-limits.jsonl',localconditions)
 extras=[];wrappers=jl(JOB/'complete-current-use-wrappers.jsonl');assert len(wrappers)==25
 for w in wrappers:
  packet=w['original_P_packet'];p=ROOT/packet['path'];n=packet['line_1_based'];raw=p.read_bytes().splitlines()[n-1]
  assert json.loads(raw)==w['full_locked_original_P_handoff_record']
  origin=w['original_source'];assert sha(ROOT/origin['path'])==origin['sha256'];o,k=pointer(js(ROOT/origin['path']),origin['json_pointer']);assert o[k]==w['raw_original_record']
  route='same-original-P-PERSONS-local-use' if 'conditional-use' in w['wrapper_kind'] else 'same-original-P-PERSONS-textual-overlay'
  source_tuple=[route,packet['path'],sha(p),n];key=sha_bytes(json.dumps(source_tuple,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
  i=w['item_id'];selection=by[i]['exact_current_projection']['selection'];current={'route':route,'item_id':i,'standard_rendering_id':selection['rendering_id'],'selected_english_main':selection['english_main'],'associated_item_ids':[i],'associated_rendering_ids':[selection['rendering_id']],'associated_english_mains':[selection['english_main']],'payload':copy.deepcopy(w['current_projection'])}
  extras.append({'source_key_sha256':key,'source_tuple':source_tuple,'original_source':{'path':packet['path'],'sha256':sha(p),'line_1_based':n},'original_underlying_source':copy.deepcopy(origin),'raw_record_sha256':sha_bytes(raw),'linked_item_ids':[i],'packages':['persons'],'current_projection':current,'complete_original_P_successor_wrapper':copy.deepcopy(w),'record_number':n,'count_limit':w['count_limit']})
 assert len({e['source_key_sha256'] for e in extras})==25
 all_extra=jl(mat/'additional-current-use-projections.jsonl');assert len(all_extra)==335 and not ({x['source_key_sha256'] for x in all_extra}&{x['source_key_sha256'] for x in extras})
 savejl(mat/'additional-current-use-projections.jsonl',all_extra+extras);savejl(mat/'persons-local-new-source-index.jsonl',extras)
 local_extra=jl(folder/'additional-current-use-projections.jsonl');savejl(folder/'additional-current-use-projections.jsonl',local_extra+extras)
 # Archive before final actual-use wrappers so each source has its exact
 # future formal target, not just a temporary build pointer.
 previous=WORK/'evidence-archive-v14/installation-root'/TARGET/'archive-index-v13.json';assert sha(previous)=='B90CCE709E6E40ED0577FA6C75D2DD38A0CBFE0500DE2F538E27A88824E3D67C'
 idx=js(previous);known={(r['original_path'],r['sha256']):r for r in idx['files']};added=[]
 def add(original,p,h,role):
  assert sha(p)==h
  if (original,h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v14'/original;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':original,'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known[(original,h)]=r;added.append(r)
 required=js(JOB/'necessary-archive-manifest.json')['files'];assert len(required)==52
 for r in required:add(r['original_path'],ROOT/r['original_path'],r['sha256'],'Exact required BV/BW/BZ/CC and BQ/BR/A component or full original text target; original authorship preserved')
 for lock in locks[1:]:
  add(lock['path'],ROOT/lock['path'],lock['sha256'],'Exact frozen mechanical/P packet lock; no literary authorship transfer')
  for r in lock['files']:
   if r['path'].startswith(rel(JOB)+'/') and '/necessary-archive/' not in r['path'] and not r['path'].endswith(('stdout.jsonl','stderr.log')):add(r['path'],ROOT/r['path'],r['sha256'],'Exact bounded mechanical successor interfaces with full original literary payload')
   if r['path'].startswith(rel(P)+'/'):add(r['path'],ROOT/r['path'],r['sha256'],'Exact original-P full local successor packet')
 assert all((r['original_path'],r['sha256']) in known for r in required)
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['persons_local_successor']={'original_P_output_lock_sha256':PL,'helper_output_lock_sha256':JL,'all52_exact_required_paths_reachable':True,'new_files':len(added),'scope':'Only exact two-item effective chains and11 original text targets, not recursive historical completeness.'}
 archive=AR/'installation-root'/TARGET/'archive-index-v14.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'all52_required_reachable':True,'script_sha256':sha(Path(__file__))});files_lock(AR)
 usepath=folder/'actual-use-current.jsonl';oldraw=usepath.read_bytes();assert oldraw.endswith(b'\n');usewrappers=[]
 for e in extras:
  src=e['original_source'];a=known[(src['path'],src['sha256'])]
  usewrappers.append({'association':{'aggregate_line_1_based':None,'source_key_sha256':e['source_key_sha256'],'source_tuple':e['source_tuple'],'raw_record_sha256':e['raw_record_sha256'],'direct_item_ids':e['linked_item_ids'],'routing_item_ids':[],'linked_item_ids':e['linked_item_ids'],'packages':['persons'],'association_rule':'Exact original-P packet item_id and original source path/hash/JSON pointer; no English-string matching'},'explicit_dependency_edges':[],'current_projection':e['current_projection'],'raw_source':{'formal_target_path':a['formal_target_path'],'original_path':src['path'],'file_sha256':src['sha256'],'source_line_1_based':src['line_1_based'],'raw_record_sha256':e['raw_record_sha256']},'current_scope_roles':['exact-original-P-local-successor'],'count_limit':e['count_limit']})
 usepath.write_bytes(oldraw+b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8') for r in usewrappers))
 chains=jl(JOB/'current-chain-bindings.jsonl');hby={r['item_id']:r for r in jl(mat/'exact-scope-P-handoffs.jsonl')}
 for c in chains:
  i=c['item_id'];r=by[i];keys=[e['source_key_sha256'] for e in extras if i in e['linked_item_ids']];assert r['actual_uses']['source_key_sha256s']==r['actual_uses']['additional_source_key_sha256s']==[]
  r['actual_uses']['source_key_sha256s']=keys;r['actual_uses']['additional_source_key_sha256s']=keys
  r['actual_uses']['current_local_source_index_asset']=BASE+'/persons-local-new-source-index.jsonl'
  # Append, never rewrite, previously signed historical chain values.
  r['effective_current_local_successor']=copy.deepcopy(c)
  hby[i]['current_local_source_key_sha256s']=keys
 savejl(mat/'exact-scope-P-handoffs.jsonl',list(hby.values()))
 savejl(folder/'exact-P-scope-handoffs.jsonl',[r for r in hby.values() if r['package']=='persons'])
 ops=jl(folder/'current-original-P-operations.jsonl')
 for c in chains:ops.append({'item_id':c['item_id'],'operations':c['full_original_P_field_operations'],'original_P_exact_successor':c['original_P_exact_successor'],'priority_rule_original_P_verbatim':c['priority_rule_original_P_verbatim']})
 savejl(folder/'current-original-P-operations.jsonl',ops)
 for name in ('field-interfaces.jsonl','derived-current-interfaces.jsonl','conditional-carrier-wrappers.jsonl','complete-current-use-wrappers.jsonl','textual-interfaces.jsonl','current-chain-bindings.jsonl','preserved-carriers.jsonl','necessary-archive-manifest.json'):
  shutil.copyfile(JOB/name,mat/('persons-local-'+name));shutil.copyfile(JOB/name,folder/('persons-local-'+name))
 shutil.copyfile(mat/'persons-local-new-source-index.jsonl',folder/'persons-local-new-source-index.jsonl')
 np,tables,owners,tb,sources=model(dest);_,ptables,_,ptb,psources=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=ptables)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=ptables,research_source_metadata=psources,termbase_tables=ptb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changed.append({'item_id':i,'before':a,'after':b})
 assert {r['item_id'] for r in changed}=={'NOM-000463','NOM-003087'}
 for r in doc['item_records']:
  i=r['item_id'];r['item_subject_sha256']=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  assert r['exact_current_projection']['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  if i not in {'NOM-000463','NOM-003087'}:assert r==next(x for x in old['item_records'] if x['item_id']==i)
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(by),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 doc['candidate_state']='unsigned local draft; exact PERSONS current fields/uses prepared, new true M2 public guard not yet run for this version'
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v14.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Exact52 required direct paths reachable with original authors and raw before; not installed or accepted'}
 doc['attachments']=[{'formal_target_path':p.relative_to(draft).as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
 save(draft/(BASE+'.producer.json'),doc)
 for name in ('current-use-payloads.jsonl','source-association-index.jsonl'):
  assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 for p in (mat/'raw-use').rglob('*'):
  if p.is_file():assert sha(p)==sha(PRE/'candidate-root/materialization/raw-use'/p.relative_to(mat/'raw-use'))
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))})
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'original_P_fields':30,'exact_field_destinations':100,'derived_condition_destinations':4,'textual_current_duplicate_destinations':textops,'new_complete_source_wrappers':25,'all_additional_records':360,'original_aggregate_records_and_raw_unchanged':43723,'M2_all3355_unchanged':True,'changed_M3_items':changed,'unaffected_PERSONS_records_exact':len(by)-2,'all52_required_archive_paths_reachable':True,'subject_sha256':doc['subject_sha256'],'no_new_guard_or_acceptance_claimed':True});files_lock(OUT)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'index_sha256':sha(archive),'subject_sha256':doc['subject_sha256'],'changed_items':changed}),flush=True)

if __name__=='__main__':prepare()
