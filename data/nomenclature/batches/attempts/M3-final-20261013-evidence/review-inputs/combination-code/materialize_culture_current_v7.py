"""Exact same-P current-use projection only; naming subjects and old source bytes remain unchanged."""
import copy,json,shutil
from collections import Counter
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,save,savejl,rel,verify,pointer
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
CP=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v7-20261013'
PRE=WORK/'all-scopes-v6';OUT=WORK/'all-scopes-v7';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
def main():
 assert not OUT.exists()
 priorlock=verify(PRE/'output-locks.json','E24A0364EAD57B7ACD79EC0E48C325AAA46A77F9A4C63AC38079CF8CCE3787DC')
 plock=verify(CP/'current-use-repair-output-locks.json','5FD689310CCFCE02909917B059697C8939AFD2FB4F6C311122F3C33B713346A3')
 ilock=verify(CP/'current-use-repair-input-locks.json','7B22D4B73450890A65CE364E4AD937676BB9D0CB640F6C3EBA4F19AAB5C4C5D9')
 edits=jl(CP/'current-use-exact-repairs.jsonl');noops=jl(CP/'current-use-explicit-noops.jsonl');assert len(edits)==84 and len(noops)==3
 assert sum(d['json_pointer']=='/current_P_naming_composition' for d in edits)==39
 m=PRE/'candidate-root/materialization';rows=jl(m/'current-use-payloads.jsonl');index=jl(m/'source-association-index.jsonl');oldrows=copy.deepcopy(rows)
 raw=(m/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines();assert len(raw)==len(rows)==len(index)==43723
 bykey={r['source_key_sha256']:n for n,r in enumerate(index)};applied=[]
 for d in edits:
  n=bykey[d['source_key_sha256']];assert n+1==d['aggregate_line_1_based'];assert index[n]['raw_record_sha256']==d['raw_record_sha256']==sha_bytes(raw[n]);assert d['package'] in index[n]['packages']
  obj,key=pointer(rows[n],d['json_pointer']);before=obj.get(key) if isinstance(obj,dict) else obj[key]
  assert before==d['before'],(n+1,d['json_pointer'],before,d['before'])
  if d['json_pointer']=='/current_P_naming_composition':assert key not in obj
  obj[key]=copy.deepcopy(d['after']);applied.append(copy.deepcopy(d))
 for d in noops:
  n=d['aggregate_line_1_based']-1;obj,key=pointer(rows[n],d['field_kept']);assert obj[key]==d['value_kept'];oldobj,oldkey=pointer(oldrows[n],d['field_kept']);assert oldobj[oldkey]==obj[key]
 changed=[n for n,(a,b) in enumerate(zip(oldrows,rows)) if a!=b];assert len(changed)==39
 allowed={d['source_key_sha256'] for d in edits};assert {index[n]['source_key_sha256'] for n in changed}==allowed
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for f in ('receipt-id-reservations.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/f,OUT/f)
 savejl(dest/'materialization/current-use-payloads.jsonl',rows)
 projections=jl(m/'current-use-projection-deltas.jsonl');savejl(dest/'materialization/current-use-projection-deltas.jsonl',projections+applied)
 shutil.copyfile(CP/'current-use-exact-repairs.jsonl',dest/'materialization/culture-current-use-exact-repairs.jsonl');shutil.copyfile(CP/'current-use-explicit-noops.jsonl',dest/'materialization/culture-current-use-explicit-noops.jsonl')
 unchanged=[]
 for prefix in ('nomenclature','termbase','research','materialization/raw-use'):
  for p in sorted((dest/prefix).rglob('*')):
   if p.is_file():q=PRE/'candidate-root'/p.relative_to(dest);assert sha(p)==sha(q);unchanged.append({'path':p.relative_to(dest).as_posix(),'sha256':sha(p)})
 for f in ('additional-current-use-projections.jsonl','source-association-index.jsonl','exact-scope-P-handoffs.jsonl','places-package-condition-carriers.jsonl'):
  assert sha(dest/'materialization'/f)==sha(m/f)
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'field_value_operations':45,'actual_P_composition_additions':39,'changed_aggregate_records':39,'records_not_changed':len(rows)-39,'total_aggregate_records_not_unique_occurrences':len(rows),'packages':dict(Counter(d['package'] for d in edits if d['json_pointer']=='/current_P_naming_composition')),'three_typed_history_objects_preserved':True,'all_naming_Chinese_source_and_raw_files_byte_equal_to_predecessor':unchanged,'all_M2_M3_subject_inputs_unchanged':True,'no_new_guard_claimed':True,'no_current_English_choice_made_by_mechanical_outlet':True,'status':'same-P exact current-use confirmation candidate, no signature or acceptance'})
 save(OUT/'input-locks.json',{'locks':[priorlock,plock,ilock],'script_sha256':sha(Path(__file__))});savejl(OUT/'applied-current-use-deltas.jsonl',applied)
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]});print({'candidate_lock':sha(OUT/'output-locks.json')},flush=True)
 # Reissue only the four exact unsigned culture drafts. Old item records and manifest remain exact.
 src=WORK/'standard-packages-representations-v7';verify(src/'output-locks.json','A31B1D26924A3E7AECE916EB62CE904B9C000545D7E1021B41CD4403638100B0')
 archive=WORK/'evidence-archive-v9/installation-root'/TARGET/'archive-index-v8.json';assert sha(archive)=='3F55C063E5B91FCED21ED6D9D59F524B8C0D4C5264BC9564304E1DD4F596194D'
 std=WORK/'standard-packages-culture-current-v11';assert not std.exists();reports=[]
 for package in ('allusions','culture','other','techniques'):
  batch='M3-N2N4-20261011-'+package.upper();base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';folder=std/'installation-root'/base
  shutil.copytree(src/'installation-root'/base,folder);oldp=src/'installation-root'/(base+'.producer.json');doc=js(oldp);old=copy.deepcopy(doc)
  uses=jl(folder/'actual-use-current.jsonl');count=0;seen=set()
  for r in uses:
   key=r['association']['source_key_sha256']
   if key in allowed:
    n=bykey[key];assert r['current_projection']==oldrows[n];assert r['raw_source']['raw_record_sha256']==sha_bytes(raw[n]);r['current_projection']=copy.deepcopy(rows[n]);count+=1;seen.add(key)
  local=[d for d in edits if d['package']==package];assert seen=={d['source_key_sha256'] for d in local}
  savejl(folder/'actual-use-current.jsonl',uses);savejl(folder/'current-P-use-carrier-operations.jsonl',local)
  localids={d['item_id'] for d in local};savejl(folder/'current-P-explicit-historical-noops.jsonl',[d for d in noops if any(x['item_id']==d['item_id'] for x in doc['item_records'])])
  # Other current-use wrappers in this exact package must not hide a second changed occurrence.
  for p in folder.glob('*.jsonl'):
   if p.name in ('actual-use-current.jsonl','current-P-use-carrier-operations.jsonl','current-P-explicit-historical-noops.jsonl'):continue
   for r in jl(p):
    if isinstance(r,dict) and 'current_projection' in r:
     key=r.get('association',{}).get('source_key_sha256',r.get('source_key_sha256'))
     assert key not in allowed,('unexpected second current copy requires explicit same projection',rel(p),key)
  doc['attachments']=[{'formal_target_path':p.relative_to(std/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v8.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Includes exact original-P current-use disposition and repair payload, with old P/C/A preserved; not final P or installed acceptance.'}
  doc['current_use_only_successor']={'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'exact_original_P_output_lock':rel(CP/'current-use-repair-output-locks.json'),'exact_original_P_output_lock_sha256':sha(CP/'current-use-repair-output-locks.json'),'current_field_operations':sum(d['json_pointer']!='/current_P_naming_composition' for d in local),'actual_P_composition_additions':count,'item_records_subject_and_manifest_unchanged':True,'no_new_M2_guard_or_cross_call_reuse_claimed':True,'mechanical_task_id':TASK,'original_raw_and_historical_A_fields_unchanged':True}
  assert doc['item_records']==old['item_records'] and doc['subject_sha256']==old['subject_sha256'] and doc['input_manifest']==old['input_manifest']
  pnew=std/'installation-root'/(base+'.producer.json');save(pnew,doc);pkglock=std/(batch+'.output-locks.json');save(pkglock,{'status':'unsigned same-P exact current-use confirmation candidate','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
  r={'batch_id':batch,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(pkglock),'input_manifest_sha256':doc['input_manifest_sha256'],'subject_sha256':doc['subject_sha256'],'changed_current_records':count,'field_value_operations':sum(d['json_pointer']!='/current_P_naming_composition' for d in local),'unchanged_item_records':len(doc['item_records'])};reports.append(r);print(r,flush=True)
 save(std/'qa.json',{'packages':reports,'all_four_item_records_and_subjects_unchanged':True,'candidate_output_lock_sha256':sha(OUT/'output-locks.json'),'current_operations_source_sha256':sha(CP/'current-use-exact-repairs.jsonl'),'no_guard_or_acceptance_claimed':True,'script_sha256':sha(Path(__file__))})
 save(std/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(std.rglob('*')) if p.is_file()]});print({'standard_lock':sha(std/'output-locks.json')},flush=True)
if __name__=='__main__':main()
