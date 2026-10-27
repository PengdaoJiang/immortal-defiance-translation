"""Restore only the exact original-P named bundles; create two unsigned archive successors."""
import copy,shutil
from pathlib import Path
from prepare_use_association import sha,js,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v9'
SP=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013'
CP=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v7-20261013'
def main():
 assert not OUT.exists()
 locks=[verify(SP/'output-locks.json','5102042D228F51868DBF55E01146A9C8A10BC03CA4D904398E32BC1B074F6AF6'),verify(CP/'current-use-repair-output-locks.json','5FD689310CCFCE02909917B059697C8939AFD2FB4F6C311122F3C33B713346A3')]
 old=WORK/'evidence-archive-v8/installation-root'/TARGET/'archive-index-v7.json';assert sha(old)=='5A0AB6FB97DAC01D56B07D3A6736991B130A6F76B26EBC74E726E8676A72EEB3';index=js(old);known={(r['original_path'],r['sha256']) for r in index['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h,(rel(p),h,sha(p))
  if (rel(p),h) in known:return
  dst=OUT/'installation-root'/TARGET/'original-files-v8'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  row={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':role,'installed':False};index['files'].append(row);known.add((rel(p),h));added.append(row)
 check=js(SP/'direct-effective-local-chain-archive-check.json');rows=check['rows'];assert len(rows)==39 and sum(r['archive_hash_matches']==0 for r in rows)==35
 for r in rows:
  p=ROOT/r['path'];assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256']
  if r['archive_hash_matches']==0:add(p,r['sha256'],{'direct_effective_bundle':r['applicable_scope'],'required_role':r['required_role'],'original_P_exact_check':rel(SP/'direct-effective-local-chain-archive-check.json'),'scope_boundary':check['bounded_scope']})
  else:assert (r['path'],r['sha256']) in known,('original path of already-existing P-named file missing',r)
 bundle_added=len(added)
 for report in locks:
  add(ROOT/report['path'],report['sha256'],'original-P bounded successor output lock')
  for r in report['files']:add(ROOT/r['path'],r['sha256'],'original-P exact bounded successor packet; no new signature or acceptance')
 assert all((r['path'],r['sha256']) in known for r in rows)
 assert all(sha(ROOT/r['candidate_local_path'])==r['sha256'] for r in index['files'])
 index['predecessor_index']={'path':rel(old),'sha256':sha(old)};index['latest_bounded_direct_bundle_check']={'path':rel(SP/'direct-effective-local-chain-archive-check.json'),'sha256':sha(SP/'direct-effective-local-chain-archive-check.json'),'all_39_exact_original_paths_reachable':True,'new_direct_bundle_files':bundle_added,'boundary':check['bounded_scope']}
 idx=OUT/'installation-root'/TARGET/'archive-index-v8.json';save(idx,index)
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'all_39_exact_named_files_present':True,'new_direct_bundle_files':bundle_added,'added_total_including_two_P_packets':len(added),'all_catalogue_hashes_checked':len(index['files']),'no_recursive_history_expansion':True,'input_locks':locks,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print({'archive_lock':sha(OUT/'output-locks.json'),'index_sha256':sha(idx),'direct_bundle_added':bundle_added},flush=True)
 src=WORK/'standard-packages-representations-v7';verify(src/'output-locks.json','A31B1D26924A3E7AECE916EB62CE904B9C000545D7E1021B41CD4403638100B0')
 out=WORK/'standard-packages-species-archive-v10';assert not out.exists();reports=[]
 for package in ('ARTIFACTS','SPECIES'):
  batch='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';folder=out/'installation-root'/base
  shutil.copytree(src/'installation-root'/base,folder);oldp=src/'installation-root'/(base+'.producer.json');doc=js(oldp);prior=copy.deepcopy(doc)
  for x in doc['attachments']:x['candidate_local_path']=rel(out/'installation-root'/x['formal_target_path']);assert sha(ROOT/x['candidate_local_path'])==x['sha256']
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v8.json','candidate_local_path':rel(idx),'sha256':sha(idx),'outcome':'Exact 35 direct effective bundle files restored, with original author/scope/conditions and prior history. Candidate-local, not installed or final P.'}
  doc['unchanged_subject_archive_successor']={'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'subject_manifest_and_item_records_unchanged':True,'new_M2_guard_claimed':False,'mechanical_task_id':TASK,'original_P_bounded_archive_check':rel(SP/'direct-effective-local-chain-archive-check.json'),'original_P_bounded_archive_check_sha256':sha(SP/'direct-effective-local-chain-archive-check.json')}
  assert doc['item_records']==prior['item_records'] and doc['subject_sha256']==prior['subject_sha256'] and doc['input_manifest']==prior['input_manifest']
  pnew=out/'installation-root'/(base+'.producer.json');save(pnew,doc);plock=out/(batch+'.output-locks.json');save(plock,{'status':'unsigned same-P archive confirmation candidate only','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
  r={'batch_id':batch,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(plock),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'unchanged_item_records':len(doc['item_records']),'all_attachment_bytes_unchanged':True};reports.append(r);print(r,flush=True)
 save(out/'qa.json',{'packages':reports,'archive_index_sha256':sha(idx),'no_new_guard_or_cross_call_reuse_claimed':True,'no_naming_table_or_use_change':True,'script_sha256':sha(Path(__file__))})
 save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]});print({'standard_lock':sha(out/'output-locks.json')})
if __name__=='__main__':main()
