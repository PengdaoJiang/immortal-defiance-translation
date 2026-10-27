"""Two original-P historical pointers only; no public guard or table mutation."""
import copy,json
from pathlib import Path
from prepare_use_association import sha,js,jl,save,savejl,rel,pointer
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent
OLD=W/'standard-packages-final-m2-v32';OUT=W/'standard-package-0078-history-pointers-v33'
TASK='/root/m3_final_combination_astra'
PREPARED={'0078':W/'prepared-titles-0078-v30/0078','FORMATIONS':W/'prepared-formations-measures-v29/formations','MEASURES':W/'prepared-formations-measures-v29/measures','TITLES':W/'prepared-titles-0078-v30/titles','MATERIALS':W/'prepared-materials-558-v31'}

def string_differences(old,new,path=''):
 if isinstance(old,dict) and isinstance(new,dict):
  for k in old.keys()&new.keys():yield from string_differences(old[k],new[k],path+'/'+k.replace('~','~0').replace('/','~1'))
 elif isinstance(old,list) and isinstance(new,list):
  for n,(a,b) in enumerate(zip(old,new)):yield from string_differences(a,b,path+'/'+str(n))
 elif isinstance(old,str) and isinstance(new,str) and old!=new:yield path,old,new

def main():
 assert not OUT.exists();qa=js(OLD/'qa.json');assert sha(OLD/'output-locks.json')=='099282F60EDFC1CAE8D69C35E569320AB41BC4478070E3CC3237D9FC14958822'
 reports=[];bad=[];original_locks=[];selected={s['batch']:s for s in qa['packages'] if s['batch'] in PREPARED}
 for name,prep in PREPARED.items():
  s=selected[name];p=ROOT/s['producer_path'];assert sha(p)==s['producer_sha256'];d=js(p);original_locks.append({'path':rel(p),'sha256':sha(p)})
  oldby={r['item_id']:r for r in jl(prep/'prepared-item-records.jsonl')};newby={r['item_id']:r for r in d['item_records']};assets={a['formal_target_path']:ROOT/a['candidate_local_path'] for a in d['attachments']};assets.update({a['candidate_local_path']:ROOT/a['candidate_local_path'] for a in d['attachments']})
  def resolve(p):
   if p in assets:return assets[p]
   f=ROOT/p
   return f if f.is_file() else None
  all_changes=[];paired=[]
  for item_id,old in oldby.items():
   new=newby[item_id]
   for section in ('actual_uses','n2_correspondence','n3_rendering_design','n4_system_review'):
    for ptr,before,after in string_differences(old.get(section),new.get(section),'/'+section):
     # The bounded class is paths actually altered by the exact v32 relocation map,
     # not every historical link in the project.
     if before not in d['final_binding_and_inheritance']['current_asset_exact_path_resolution']:continue
     assert d['final_binding_and_inheritance']['current_asset_exact_path_resolution'][before]==after
     parent,key=pointer(old,ptr);row={'batch':name,'item_id':item_id,'item_pointer':ptr,'before_path':before,'v32_path':after,'neighbor_sha256_fields':{k:v for k,v in parent.items() if isinstance(v,str) and k.endswith('sha256')}}
     all_changes.append(row);oldfile=resolve(before);newfile=resolve(after)
     if oldfile and newfile:
      matching={k:v for k,v in row['neighbor_sha256_fields'].items() if v.upper()==sha(oldfile)}
      if matching:
       row={**row,'original_exact_file':rel(oldfile),'original_file_sha256':sha(oldfile),'relocated_file':rel(newfile),'relocated_file_sha256':sha(newfile),'matching_original_hash_fields':matching,'hash_bound_reference_changed_bytes':sha(oldfile)!=sha(newfile)};paired.append(row)
       if row['hash_bound_reference_changed_bytes']:bad.append(row)
  reports.append({'batch':name,'prepared_records_path':rel(prep/'prepared-item-records.jsonl'),'prepared_records_sha256':sha(prep/'prepared-item-records.jsonl'),'exact_v32_producer_path':rel(p),'exact_v32_producer_sha256':sha(p),'item_records_checked':len(oldby),'only_actual_relocation_string_paths_compared':len(all_changes),'hash_bound_relocated_paths':paired,'unhashed_current_route_changes_count':len(all_changes)-len(paired)})
 assert len(bad)==2 and {r['batch'] for r in bad}=={'0078'} and {r['item_id'] for r in bad}=={'NOM-000356'},bad
 s=selected['0078'];old=js(ROOT/s['producer_path']);d=copy.deepcopy(old);index=next(n for n,r in enumerate(d['item_records']) if r['item_id']=='NOM-000356');r=d['item_records'][index];edits=[]
 expected={'/actual_uses/current_original_P_interface_successor/baseline/path','/actual_uses/current_original_P_interface_successor/condition_precedence/carrier_path'};assert {r['item_pointer'] for r in bad}==expected
 for row in bad:
  obj,key=pointer(r,row['item_pointer']);assert obj[key]==row['v32_path'];obj[key]=row['before_path'];edits.append({'item_id':'NOM-000356','json_pointer':'/item_records/'+str(index)+row['item_pointer'],'before':row['v32_path'],'after':row['before_path'],'preserved_original_hash_fields':row['matching_original_hash_fields'],'actual_old_byte_sha256':row['original_file_sha256'],'original_P_source':'current-use-successor.jsonl','original_P_source_sha256':'94CFD5B891BE0D63CEBC499D46ADA4C6B6CDD4B160A302C702C7362C0E835B39'})
 successor=next(a for a in old['attachments'] if a['formal_target_path'].endswith('/current-use-successor.jsonl'));source=ROOT/successor['candidate_local_path'];assert sha(source)=='94CFD5B891BE0D63CEBC499D46ADA4C6B6CDD4B160A302C702C7362C0E835B39'
 exact=jl(source)[0];assert r['actual_uses']['current_original_P_interface_successor']==exact
 diff=list(string_differences(old,d));assert len(diff)==2 and {p for p,_,_ in diff}=={e['json_pointer'] for e in edits}
 assert d['subject_sha256']==old['subject_sha256'] and d['input_manifest_sha256']==old['input_manifest_sha256'] and d['input_manifest']==old['input_manifest']
 assert d['attachments']==old['attachments'];assert all(r['item_subject_sha256']==v['item_subject_sha256'] and r['m2_item_subject_sha256']==v['m2_item_subject_sha256'] for r,v in zip(d['item_records'],old['item_records']))
 # Inherit immutable asset paths/hashes; only the unsigned producer itself has new bytes.
 p=OUT/'installation-root'/(s['base']+'.producer.json');save(p,d)
 savejl(OUT/'exact-two-historical-pointer-delta.jsonl',edits);save(OUT/'bounded-five-carrier-relocation-check.json',{'mechanical_task_id':TASK,'scope':'Only the five prepared use-return packages and exact string paths relocated by the frozen v32 map in current actual_uses/N2/N3/N4; no global historical sweep','packages':reports,'actual_hash_bound_misroutes':bad,'other_four_packages_hash_bound_misroutes':0,'other17_standard_packages_modified':False})
 package=OUT/'M3-N2N4-20261011-0078.final-m2.output-locks.json';save(package,{'scope':'Unsigned exact0078 same-subject same-canonical-input successor; two original historical path restorations only','files':[{'path':a['candidate_local_path'],'sha256':a['sha256'],'bytes':a['bytes'],'formal_target_path':a['formal_target_path']} for a in d['attachments']]+[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size,'formal_target_path':s['base']+'.producer.json'}]})
 for entry in original_locks:assert sha(ROOT/entry['path'])==entry['sha256']
 save(OUT/'handoff.json',{'mechanical_task_id':TASK,'state':'Unsigned narrow0078 successor for the same actualP confirmation; no literary change, signature, public guard or formal write','producer_path':rel(p),'producer_sha256':sha(p),'predecessor_producer_path':s['producer_path'],'predecessor_producer_sha256':s['producer_sha256'],'package_lock_path':rel(package),'package_lock_sha256':sha(package),'subject_sha256':d['subject_sha256'],'canonical_input_manifest_sha256':d['input_manifest_sha256'],'same_subject_and_canonical_input':True,'changes':2,'all_other_producer_values_and_attachments_unchanged':True,'current_use_asset_route_and_current_after_unchanged':True,'exact_full_original_P_successor_restored':True,'other_four_prepared_packages_same_relocation_class_checked_no_other_hash_misroute':True,'guard_rerun':False,'code_or_formal_input_write':False,'existing_actual_v32_guard_record_not_reissued_or_changed':True,'receipt_reservations_unchanged':['RCP-20261015-7101','RCP-20261015-7102','RCP-20261015-7103'],'script_sha256':sha(Path(__file__))});files_lock(OUT)
 print(json.dumps({'producer_path':rel(p),'producer_sha256':sha(p),'package_lock_sha256':sha(package),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'bounded_five_check_sha256':sha(OUT/'bounded-five-carrier-relocation-check.json'),'two_field_delta_sha256':sha(OUT/'exact-two-historical-pointer-delta.jsonl')}),flush=True)

if __name__=='__main__':main()
