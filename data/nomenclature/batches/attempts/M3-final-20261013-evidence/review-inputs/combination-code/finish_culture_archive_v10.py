"""Add the exact 13 culture literary attachments and retarget only four unsigned current-use successors."""
import copy,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v10'
CP=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v7-20261013'
def main():
 assert not OUT.exists()
 lock=verify(CP/'archive-requirement-output-locks.json','C16D1814254BA1A6C63B87A1531A37BDEB8EA00FA79B8F09D2958D693FD3AC27');verify(CP/'archive-requirement-input-locks.json','E911C536C30079DAC0BDA1F91BAE678E798DEE30A1F793FEA257D3A3AAFE86CB')
 old=WORK/'evidence-archive-v9/installation-root'/TARGET/'archive-index-v8.json';assert sha(old)=='3F55C063E5B91FCED21ED6D9D59F524B8C0D4C5264BC9564304E1DD4F596194D';index=js(old);known={(r['original_path'],r['sha256']) for r in index['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h,(rel(p),h,sha(p))
  if (rel(p),h) in known:return
  dst=OUT/'installation-root'/TARGET/'original-files-v9'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':role,'installed':False};index['files'].append(r);known.add((rel(p),h));added.append(r)
 missing=js(CP/'missing-effective-literary-attachments.json');assert len(missing['files'])==13
 for r in missing['files']:
  p=ROOT/r['required_original_path'];assert p.stat().st_size==r['bytes'];add(p,r['sha256'],{'packages':r['packages'],'actual_dependency':r['actual_dependency'],'role':'exact full literary attachment named by original P bounded effective-chain check'})
 direct_added=len(added);assert direct_added==13
 add(ROOT/lock['path'],lock['sha256'],'same-P bounded archive requirement lock')
 for r in lock['files']:add(ROOT/r['path'],r['sha256'],'same-P bounded archive requirement packet, original authors and scope preserved')
 byhash={r['sha256']:r for r in index['files']};checks=jl(CP/'required-literary-archive-check.jsonl');assert len(checks)==160
 for r in checks:
  assert sha(ROOT/r['required_original_path'])==r['sha256'];assert r['sha256'] in byhash;assert sha(ROOT/byhash[r['sha256']]['candidate_local_path'])==r['sha256']
 for r in missing['files']:assert (r['required_original_path'],r['sha256']) in known
 index['predecessor_index']={'path':rel(old),'sha256':sha(old)};index['latest_culture_bounded_literary_check']={'source_path':rel(CP/'missing-effective-literary-attachments.json'),'source_sha256':sha(CP/'missing-effective-literary-attachments.json'),'scope':missing['scope'],'checked_components':160,'all_exact_content_reachable':True,'added_13_exact_original_paths':True}
 idx=OUT/'installation-root'/TARGET/'archive-index-v9.json';save(idx,index)
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'added_original_P_named_literary_paths':direct_added,'added_files_including_P_packet':len(added),'all_160_named_component_hashes_verified_and_archived':True,'no_new_literary_reading_claim':True,'input_lock':lock,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]});print({'archive_lock':sha(OUT/'output-locks.json'),'index_sha256':sha(idx)},flush=True)
 src=WORK/'standard-packages-culture-current-v11';verify(src/'output-locks.json','F4A4E34FC3D77BBD2EDFA5AF7D80A65B31C4633C074D752AACB733EFDFB028FB');out=WORK/'standard-packages-culture-current-v12';assert not out.exists();reports=[]
 for package in ('ALLUSIONS','CULTURE','OTHER','TECHNIQUES'):
  batch='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';folder=out/'installation-root'/base;shutil.copytree(src/'installation-root'/base,folder)
  oldp=src/'installation-root'/(base+'.producer.json');doc=js(oldp);prior=copy.deepcopy(doc)
  for x in doc['attachments']:x['candidate_local_path']=rel(out/'installation-root'/x['formal_target_path']);assert sha(ROOT/x['candidate_local_path'])==x['sha256']
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v9.json','candidate_local_path':rel(idx),'sha256':sha(idx),'outcome':'Exact original-P current-use repair and all13 named missing direct literary attachments preserved. Prior P/C/A versions remain original; no new final signature, install or acceptance.'}
  doc['bounded_literary_archive_successor']={'original_P_archive_lock':rel(CP/'archive-requirement-output-locks.json'),'original_P_archive_lock_sha256':sha(CP/'archive-requirement-output-locks.json'),'all_160_bounded_components_hash_reachable':True,'new_original_paths':13,'current_use_only_predecessor_sha256':sha(oldp),'new_M2_guard_claimed':False,'mechanical_task_id':TASK}
  assert doc['item_records']==prior['item_records'] and doc['subject_sha256']==prior['subject_sha256'] and doc['input_manifest']==prior['input_manifest']
  pnew=out/'installation-root'/(base+'.producer.json');save(pnew,doc);plock=out/(batch+'.output-locks.json');save(plock,{'status':'unsigned same-P exact current-use and complete bounded archive confirmation candidate','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
  r={'batch_id':batch,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(plock),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'changed_current_records':doc['current_use_only_successor']['actual_P_composition_additions'],'field_value_operations':doc['current_use_only_successor']['current_field_operations'],'unchanged_item_records':len(doc['item_records'])};reports.append(r);print(r,flush=True)
 save(out/'qa.json',{'packages':reports,'archive_index_sha256':sha(idx),'predecessor_current_use_output_lock_sha256':sha(src/'output-locks.json'),'no_new_guard_or_acceptance_claimed':True,'script_sha256':sha(Path(__file__))})
 save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]});print({'standard_lock':sha(out/'output-locks.json')},flush=True)
if __name__=='__main__':main()
