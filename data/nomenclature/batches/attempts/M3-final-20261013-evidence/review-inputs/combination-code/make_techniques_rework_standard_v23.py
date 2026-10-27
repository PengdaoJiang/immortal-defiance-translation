"""Standardize the exact unsigned v23 preparation after one fresh public guard."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
from prepare_techniques_rework_v19 import ROOT,W,TASK,BASE,BATCH,OLDP,OH
PREP=W/'prepared-techniques-rework-v23';PL='147A0D0ED7FE84C0F290207FB2F58C1DFD84CF3ED24C9F181A4E2CCD85E178FC';CAND=W/'all-scopes-v19';CL='5C3F13ED576A778E4BC81C534C8E887D8676D02238FD2AC5661578B34E783289';OUT=W/'standard-package-techniques-rework-v23'

def main():
 assert not OUT.exists();verify(PREP/'output-locks.json',PL);verify(CAND/'output-locks.json',CL);assert sha(OLDP)==OH
 doc=js(PREP/'installation-root'/(BASE+'.producer.json'));old=js(OLDP);oldby={r['item_id']:r for r in old['item_records']};ids=sorted(oldby);assert len(ids)==445 and all(k not in doc for k in ('producer_task_id','producer_confirmation','actual_producer_confirmation'))
 np,tables,owners,tb,sources=model(CAND/'candidate-root');assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};m2={};changed=[]
 for r in doc['item_records']:
  i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal)
  assert r['exact_current_projection']['item']==owners[i] and r['exact_current_projection']['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:assert r['exact_current_projection'][key]==[x for x in tables[table] if x['item_id']==i]
  assert all(sources[x['source_id']]==x for x in r['exact_current_projection']['linked_sources']);h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert h==r['item_subject_sha256']
  if h!=oldby[i]['item_subject_sha256']:changed.append({'item_id':i,'before':oldby[i]['item_subject_sha256'],'after':h})
  if i not in ('NOM-001361','NOM-001557','NOM-001667'):assert r==oldby[i]
 assert len(changed)==1 and changed[0]['item_id']=='NOM-001361'
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',OLDP,Path(__file__)];before={rel(p):sha(p) for p in paths};reads=M3M2GuardReadSet();print('Running fresh genuine TECHNIQUES public M2 guard',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH);manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]};assert actual==np.canonical_payload_sha256(manifest)==doc['input_manifest_sha256'];assert js(PREP/'installation-root'/BASE/'input-manifest.json')==manifest
 shutil.copytree(PREP/'installation-root',OUT/'installation-root');folder=OUT/'installation-root'/BASE;doc['candidate_state']='unsigned exact same-original-P TECHNIQUES rework-01 standard; real new M2 guard passed, no final P/C/A or acceptance';doc['current_original_P_rework_materialization']['guard_not_yet_run']=False;doc['current_original_P_rework_materialization']['actual_guard_manifest_return']=actual;doc['current_original_P_rework_materialization']['candidate_output_lock_sha256']=CL;doc['current_original_P_rework_materialization']['prepared_output_lock_sha256']=PL
 for a in doc['attachments']:
  p=OUT/'installation-root'/a['formal_target_path'];assert sha(p)==a['sha256'];a['candidate_local_path']=rel(p)
 pnew=OUT/'installation-root'/(BASE+'.producer.json');save(pnew,doc);assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=doc.keys();assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(PREP/'output-locks.json',PL);verify(CAND/'output-locks.json',CL)
 save(OUT/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One fresh genuine public guard with same-call canonical equality; no cross-call cache or minted proof','actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all445_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':CL,'prepared_output_lock_sha256':PL,'script_sha256':sha(Path(__file__))})
 pkg=OUT/(BATCH+'.rework-01.output-locks.json');save(pkg,{'status':'unsigned exact same-original-P confirmation candidate','files':[{'path':a['candidate_local_path'],'sha256':a['sha256'],'bytes':a['bytes'],'formal_target_path':a['formal_target_path']} for a in doc['attachments']]+[{'path':rel(pnew),'sha256':sha(pnew),'bytes':pnew.stat().st_size,'formal_target_path':BASE+'.producer.json'}]});report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'package_lock_sha256':sha(pkg),'candidate_output_lock_sha256':CL,'member_count':445,'changed_items':changed,'current_records':len(jl(folder/'actual-use-current.jsonl')),'two_exact_current_condition_successors':True,'442_other_item_records_literal':True,'443_prior_A_adopted_dispositions_inherited':True,'reserved_receipts_only':doc['reserved_receipts_only'],'producer_confirmed':False,'full_acceptance_QA_not_claimed':True};save(OUT/'qa.json',report);files_lock(OUT);print(json.dumps({**report,'output_lock_sha256':sha(OUT/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
