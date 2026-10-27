"""Finalize only the exact PERSONS local successor with a fresh public guard."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
from persons_local_successor_v12 import ROOT,WORK,TASK,OUT,AR,STD,BASE,BATCH,TARGET,P,PL,JOB,JL

def main():
 assert not STD.exists()
 cl='2FE39E1D69DD4E2681544F7728FFCA02CBF76BFCFED29C8C9E23482D5358BCED';al='C8E6761E1D255413BB8C3717A00D566B07A99DB1E885DECCE73BE02393BA52BD'
 verify(OUT/'output-locks.json',cl);verify(AR/'output-locks.json',al);verify(JOB/'output-locks.json',JL);verify(P/'output-locks.json',PL)
 np,tables,owners,tb,sources=model(OUT/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 src=OUT/'standard-draft-root';draft=js(src/(BASE+'.producer.json'));ids=sorted(r['item_id'] for r in draft['item_records'])
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fowners={r['item_id']:r for r in formal['items']};m2={}
 selections={r['item_id']:r for r in tsv(OUT/'candidate-root/nomenclature/english-main-selections.tsv')}
 for r in draft['item_records']:
  i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
  assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fowners,tables=formal)
  assert np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)==r['item_subject_sha256']
  pr=r['exact_current_projection'];assert pr['item']==owners[i] and pr['selection']==selections[i]
  assert pr['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:assert pr[key]==[x for x in tables[table] if x['item_id']==i]
 paths=[ROOT/'scripts'/n for n in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]
 paths += [np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json',Path(__file__)]
 before={rel(p):sha(p) for p in paths if p.is_file()}
 print('Running fresh genuine public M2 guard for PERSONS; no cross-call reuse',flush=True)
 reads=M3M2GuardReadSet()
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
 manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]}
 assert actual==np.canonical_payload_sha256(manifest)==draft['input_manifest_sha256']
 assert all(sha(ROOT/p)==h for p,h in before.items())
 root=STD/'installation-root';shutil.copytree(src,root);doc=js(root/(BASE+'.producer.json'));folder=root/BASE
 assert js(folder/'input-manifest.json')==manifest and sha(folder/'input-manifest.json')==doc['input_manifest']['file_sha256']
 extras=jl(folder/'persons-local-new-source-index.jsonl');uses=jl(folder/'actual-use-current.jsonl');assert len(extras)==25
 for e in extras:
  r=next(x for x in doc['item_records'] if x['item_id']==e['linked_item_ids'][0]);key=e['source_key_sha256'];matches=[x for x in uses if x['association']['source_key_sha256']==key]
  assert len(matches)==1 and matches[0]['current_projection']==e['current_projection']
  assert key in r['actual_uses']['source_key_sha256s'] and key in r['actual_uses']['additional_source_key_sha256s']
 doc['candidate_state']='unsigned exact original-P PERSONS confirmation candidate; complete30 fields/14 uses/11 textual overlays and2 conditions materialized; not installed or accepted'
 doc['exact_original_P_local_successor']={'mechanical_task_id':TASK,'actual_original_P_output_lock_sha256':PL,'mechanical_helper_output_lock_sha256':JL,'candidate_output_lock_sha256':cl,'actual_M2_guard_result':actual,'same_call_canonical_projection_equal':True,'changed_items':js(OUT/'qa.json')['changed_M3_items'],'unaffected197_item_records_exact':True,'source_record_count_not_unique_occurrences':25,'direct_source_keys_bound_in_actual_uses':True,'old_raw_before_source_and_superseded_NAME_preserved':True,'full_acceptance_QA_not_claimed':True}
 doc['attachments']=[{'formal_target_path':p.relative_to(root).as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
 pnew=root/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items())
 verify(OUT/'output-locks.json',cl);verify(JOB/'output-locks.json',JL);verify(P/'output-locks.json',PL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One genuine current public manifest guard in this synchronous preparation; independent canonical projection equality; no minted proof or cross-call cache','actual_function_return':actual,'pure_projection_equal':True,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all199_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':cl,'script_sha256':sha(Path(__file__))})
 pkg=STD/(BATCH+'.output-locks.json');save(pkg,{'status':'unsigned exact original-P confirmation candidate','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
 report={'batch_id':BATCH,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(pkg),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'member_count':len(ids),'candidate_output_lock_sha256':cl,'archive_index_sha256':doc['complete_literary_evidence_archive']['sha256'],'changed_items':js(OUT/'qa.json')['changed_M3_items'],'unaffected197_item_records_exact':True,'producer_confirmed':False,'full_acceptance_QA_not_claimed':True}
 save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
