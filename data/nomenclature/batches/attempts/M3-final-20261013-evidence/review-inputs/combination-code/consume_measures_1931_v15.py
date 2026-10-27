"""Exact original-P current measures corrections and inherited rule bindings."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
P=ROOT/'build/native-construction/m3-p-places-materials-20261013/measures-1931-current-return-20261013'
PL='0B5223A8F3317A271B45972D7CFD4229FE022367C5CE893E57D622A26A403F41'
PRE=WORK/'all-scopes-v14';OUT=WORK/'all-scopes-v15';AR=WORK/'evidence-archive-v18';STD=WORK/'standard-package-measures-v18'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
BATCH='M3-N2N4-20261011-MEASURES';BASE='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013'
OLDROOT=WORK/'standard-packages-places-local-v14/installation-root'

def main():
 assert not any(p.exists() for p in (OUT,AR,STD))
 locks=[verify(PRE/'output-locks.json','3A16B94C9D641B91034C50C395B503DA8C3A86E31F182C4DC023F727F08FFDB0'),verify(P/'output-locks.json',PL),verify(P/'input-locks.json',sha(P/'input-locks.json'))]
 oldp=OLDROOT/(BASE+'.producer.json');assert sha(oldp)=='693E0DA2E72A9BF31FBAC92F29E45D6AEEC1ABD32A939E68DAF82AB878D1A422'
 old=js(oldp);doc=copy.deepcopy(old);assert 'producer_confirmation' not in doc
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 mat=dest/'materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');byn={r['source_key_sha256']:n for n,r in enumerate(index)}
 uses=jl(OLDROOT/BASE/'actual-use-current.jsonl');carriers=jl(OLDROOT/BASE/'complete-package-condition-carriers.jsonl');beforeuses=copy.deepcopy(uses);beforecarriers=copy.deepcopy(carriers)
 edits=jl(P/'exact-current-delta.jsonl');assert len(edits)==4
 for d in edits:
  assert sha(ROOT/d['carrier']['path'])==d['carrier']['sha256']
  if 'source_key_sha256' in d:
   r=uses[d['record_1_based']-1];assert r['association']['source_key_sha256']==d['source_key_sha256'];obj,k=pointer(r,d['pointer']);assert obj[k]==d['before'];obj[k]=d['after']
  else:
   r=carriers[d['record_1_based']-1];lines=r['current_content_utf8'].splitlines();n=d['embedded_jsonl_line_1_based']-1;v=json.loads(lines[n]);obj,k=pointer(v,'/'+d['embedded_json_pointer'].split('/')[-1]);assert obj[k]==d['before'];obj[k]=d['after'];lines[n]=json.dumps(v,ensure_ascii=False,separators=(',',':'));r['current_content_utf8']='\n'.join(lines)+'\n'
 bindings=jl(P/'inherited-explicit-current-bindings.jsonl');assert len(bindings)==26
 for b in bindings:
  r=uses[b['current_line_1_based']-1];assert r['association']['source_key_sha256']==b['current_source_key_sha256'];obj,k=pointer(r,b['current_payload_pointer']);assert obj[k]==b['current_lower_priority_payload']
  payload=obj[k];payload['current_inherited_AA_override']=copy.deepcopy(b)
  payload['current_consumption_priority']='Apply current_inherited_AA_override.full_effective_override for its exact governed span and target before the preserved lower-priority projection. AQ/BB and exact later source bindings remain higher priority; this is not a global word replacement.'
 changed=[]
 for before,after in zip(beforeuses,uses):
  if before!=after:
   key=after['association']['source_key_sha256'];n=byn[key];assert rows[n]==before['current_projection'];rows[n]=copy.deepcopy(after['current_projection']);changed.append(key)
 assert len(uses)==len(beforeuses)==1094 and len(changed)==28
 savejl(mat/'current-use-payloads.jsonl',rows)
 allcarriers=jl(mat/'places-package-condition-carriers.jsonl');cby={(r['package'],r['source']['path'],r['source']['sha256']):n for n,r in enumerate(allcarriers)}
 for before,after in zip(beforecarriers,carriers):
  if before!=after:
   n=cby[(before['package'],before['source']['path'],before['source']['sha256'])];assert allcarriers[n]==before;assert before['content_utf8_exact']==after['content_utf8_exact'];allcarriers[n]=after
 savejl(mat/'places-package-condition-carriers.jsonl',allcarriers)
 for name in ('exact-current-delta.jsonl','inherited-explicit-current-bindings.jsonl','read-current-source-paragraphs.jsonl','producer.md'):shutil.copyfile(P/name,mat/('measures-1931-'+name))
 for prefix in ('nomenclature','termbase','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 assert sha(mat/'source-association-index.jsonl')==sha(PRE/'candidate-root/materialization/source-association-index.jsonl')
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});save(OUT/'qa.json',{'mechanical_task_id':TASK,'original_P_lock_sha256':PL,'exact_field_operations':4,'inherited_complete_AA_bindings':26,'changed_existing_current_record_keys':changed,'new_current_records':0,'all_naming_M2_M3_inputs_byte_unchanged':True,'raw_and_source_index_byte_unchanged':True,'old_1969_partial_and_unclean_limit_retained':True});files_lock(OUT)
 previous=WORK/'evidence-archive-v17/installation-root'/TARGET/'archive-index-v16.json';assert sha(previous)=='02AAB3165C70B8CD1616661ED78765F625710DE3C97DADE6C23DCB65E83C427E'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[];sourceonly=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v17'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original measures P current return and expressly locked effective source/chain; old responsibility preserved','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   if r['path']=='build/manifests/paragraphs.jsonl':sourceonly.append(r);continue
   add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['measures_1931_return']={'original_P_output_lock_sha256':PL,'exact_fields':4,'complete_AA_bindings':26,'source_version_only':sourceonly,'current_five_paragraph_source_asset':rel(P/'read-current-source-paragraphs.jsonl'),'no_new_external_read_or_literary_acceptance':True}
 ap=AR/'installation-root'/TARGET/'archive-index-v17.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'source_version_only':sourceonly,'script_sha256':sha(Path(__file__))});files_lock(AR)
 folder=STD/'installation-root'/BASE;shutil.copytree(OLDROOT/BASE,folder);savejl(folder/'actual-use-current.jsonl',uses);savejl(folder/'complete-package-condition-carriers.jsonl',carriers)
 for name in ('exact-current-delta.jsonl','inherited-explicit-current-bindings.jsonl','read-current-source-paragraphs.jsonl','producer.md','input-locks.json','output-locks.json'):shutil.copyfile(P/name,folder/('1931-current-return-'+name))
 np,tables,owners,tb,sources=model(dest);ids=[]
 for r in doc['item_records']:
  i=r['item_id'];ids.append(i);assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert r['item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  local=[b for b in bindings if b['full_effective_override']['item_id']==i]
  if local:r['actual_uses']['current_inherited_AA_exact_bindings']={'asset':BASE+'/1931-current-return-inherited-explicit-current-bindings.jsonl','source_key_sha256s':[b['current_source_key_sha256'] for b in local],'count':len(local)}
  if i=='NOM-000026':r['actual_uses']['current_1931_numeral_return']={'original_producer_task_id':'/root/m3_p_places_materials','delta_asset':BASE+'/1931-current-return-exact-current-delta.jsonl','source_asset':BASE+'/1931-current-return-read-current-source-paragraphs.jsonl','source_key_sha256s':[d['source_key_sha256'] for d in edits if 'source_key_sha256' in d],'new_P_not_old_A':True}
 assert np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)==doc['subject_sha256'];assert np.canonical_payload_sha256(js(folder/'input-manifest.json'))==doc['input_manifest_sha256'];assert sha(folder/'input-manifest.json')==old['input_manifest']['file_sha256']
 doc['candidate_state']='unsigned original-P exact current-use-only successor; no new guard or final acceptance claimed'
 doc['measures_1931_exact_successor']={'mechanical_task_id':TASK,'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'original_P_output_lock_sha256':PL,'current_records_changed':28,'exact_field_operations':4,'inherited_AA_bindings':26,'raw_and_old_P_A_and_before_preserved':True,'all_subjects_and_M2_manifest_unchanged':True,'no_new_guard_or_cross_call_reuse_claimed':True,'candidate_output_lock_sha256':sha(OUT/'output-locks.json')}
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v17.json','candidate_local_path':rel(ap),'sha256':sha(ap),'outcome':'Append-only exact original-P packet/necessary direct dependencies, including five actual paragraphs; candidate-local not installed.'}
 doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
 pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc);pkg=STD/(BATCH+'.output-locks.json');save(pkg,{'status':'unsigned same-subject exact P successor','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
 report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'package_lock_sha256':sha(pkg),'candidate_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'current_records':1094,'new_records':0,'changed_records':28,'no_new_guard_claimed':True};save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'standard_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
