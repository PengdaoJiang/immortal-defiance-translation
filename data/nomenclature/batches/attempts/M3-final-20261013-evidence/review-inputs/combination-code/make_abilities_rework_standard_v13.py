"""New unsigned ABILITIES attempt; exactly one genuine current M2 guard."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from prepare_abilities_rework_v8 import ROOT,WORK,TASK,P,TARGET,BATCH,BASE,OLDP,PHASH,LOCK,IDS,files_lock
OUT=WORK/'standard-package-abilities-rework-v13';CAND=WORK/'all-scopes-v8'
CL='66C18B1D3A4735330E10E73438D5AAB6BF753321A7572A60278F891183ADAC74'
AR=WORK/'evidence-archive-v11';AL='C4C8868BBD7ED8159A605DCCE6CC5801668936F2CFFC2C21C8D8FCC4405679E3'

def main():
 assert not OUT.exists()
 candidate_lock=verify(CAND/'output-locks.json',CL);archive_lock=verify(AR/'output-locks.json',AL)
 plock=verify(P/'output-locks.json',LOCK);assert sha(OLDP)==PHASH
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 code=ROOT/'scripts/novel_pipeline.py';assert sha(code)=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 locks=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]
 locks+=[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json',OLDP,Path(__file__)]
 before_locks={rel(p):sha(p) for p in locks if p.is_file()}
 dest=CAND/'candidate-root';tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};owners={r['item_id']:r for r in tables['items']}
 tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 old=js(OLDP);doc=copy.deepcopy(old);ids=sorted(r['item_id'] for r in old['item_records']);assert len(ids)==171
 oldby={r['item_id']:r for r in old['item_records']};newby={r['item_id']:r for r in doc['item_records']}
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};formalowners={r['item_id']:r for r in formal['items']}
 m2={}
 for i in ids:
  m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
  assert m2[i]==oldby[i]['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=formalowners,tables=formal)
 print('Running genuine current public M2 guard for '+BATCH,flush=True)
 reads=M3M2GuardReadSet()
 with reads:actual_input=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze()
 assert all(sha(ROOT/p)==h for p,h in before_locks.items())
 snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
 manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]}
 assert np.canonical_payload_sha256(manifest)==actual_input==old['input_manifest_sha256']
 print('Real guard passed; exact canonical manifest equals old M2 input '+actual_input,flush=True)
 # Exact old assets remain available at their unchanged targets. This lets all
 # 168 inherited item records stay literally equal, not just naming-equal.
 old_assets=[]
 for r in old['attachments']:
  source=ROOT/r['candidate_local_path'];assert sha(source)==r['sha256']
  dst=OUT/'installation-root'/r['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dst)
  old_assets.append({**r,'candidate_local_path':rel(dst)})
 folder=OUT/'installation-root'/BASE;folder.mkdir(parents=True)
 old_asset_by_name={Path(r['formal_target_path']).name:ROOT/r['candidate_local_path'] for r in old_assets}
 oldcurrent=old_asset_by_name['actual-use-current.jsonl'];assert len(jl(oldcurrent))==18
 oldconditions=old_asset_by_name['conditional-forms-and-local-limits.jsonl'];assert len(jl(oldconditions))==5
 assert len(jl(old_asset_by_name['shared-package-bounded-records.jsonl']))==47
 for name in ('input-manifest.json','shared-package-bounded-records.jsonl'):shutil.copyfile(old_asset_by_name[name],folder/name)
 assert js(folder/'input-manifest.json')==manifest
 archive=AR/'installation-root'/TARGET/'archive-index-v10.json';index=js(archive);by_original={(r['original_path'],r['sha256']):r for r in index['files']}
 extras=jl(dest/'materialization/abilities-rework-current-source-index.jsonl');assert len(extras)==3
 wrappers=[]
 for e in extras:
  i=e['linked_item_ids'][0];src=e['original_source'];archived=by_original[(src['path'],src['sha256'])]
  association={'aggregate_line_1_based':None,'source_key_sha256':e['source_key_sha256'],'source_tuple':e['source_tuple'],'raw_record_sha256':e['raw_record_sha256'],'direct_item_ids':[i],'routing_item_ids':[],'linked_item_ids':[i],'packages':['abilities'],'original_routing':None,'association_rule':'Exact original-P item_id plus associated_item_ids and source tuple; no English-string association; new external source, not an old aggregate line'}
  wrappers.append({'association':association,'explicit_dependency_edges':[],'current_projection':copy.deepcopy(e['current_projection']),'raw_source':{'formal_target_path':archived['formal_target_path'],'original_path':src['path'],'file_sha256':src['sha256'],'source_line_1_based':src['line_1_based'],'raw_record_sha256':e['raw_record_sha256']},'current_scope_roles':['same-original-P-required-rework-current-direct-source']})
  assert not oldby[i]['actual_uses']['source_key_sha256s']
  newby[i]['actual_uses']['source_key_sha256s']=[e['source_key_sha256']]
  newby[i]['actual_uses']['current_use_asset']=BASE+'/actual-use-current.jsonl'
  newby[i]['actual_uses']['additional_source_key_sha256s']=[e['source_key_sha256']]
  newby[i]['actual_uses']['additional_current_source_asset']=BASE+'/additional-current-use-projections.jsonl'
 def append_exact(source,newrows,destpath):
  raw=source.read_bytes();assert raw.endswith(b'\n')
  destpath.write_bytes(raw+b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8') for r in newrows))
 append_exact(oldcurrent,wrappers,folder/'actual-use-current.jsonl')
 condition_additions=jl(P/'conditional-carrier-additions.jsonl');append_exact(oldconditions,condition_additions,folder/'conditional-forms-and-local-limits.jsonl')
 savejl(folder/'additional-current-use-projections.jsonl',extras)
 for name in ('owner-field-delta.jsonl','producer-binding-delta.jsonl','conditional-carrier-additions.jsonl','current-use-additions.jsonl','unchanged-168-inheritance.json','producer-rework.md','input-locks.json','output-locks.json'):
  shutil.copyfile(P/name,folder/('original-P-'+name))
 for d in jl(P/'owner-field-delta.jsonl'):
  obj,key=pointer(doc,d['producer_json_pointer']);assert obj[key]==d['before'];obj[key]=copy.deepcopy(d['after'])
 for d in jl(P/'producer-binding-delta.jsonl'):
  obj,key=pointer(doc,d['json_pointer']);assert obj[key]==d['before'];obj[key]=copy.deepcopy(d['after'])
 delta=[]
 for i in ids:
  record=newby[i];computed=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  assert record['exact_current_projection']['item']==owners[i]
  assert record['exact_current_projection']['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  if i in IDS:
   assert computed!=oldby[i]['item_subject_sha256'];record['item_subject_sha256']=computed
   record['effective_current_rework']={'producer_task_id':'/root/m3_p_species_artifacts','exact_P_rework_source':BASE+'/original-P-producer-rework.md','original_P_output_lock_sha256':LOCK,'actual_prior_A_path':js(P/'unchanged-168-inheritance.json')['effective_A_path'],'actual_prior_A_sha256':js(P/'unchanged-168-inheritance.json')['effective_A_sha256'],'boundary':'Current field/N3/use successor after actual required rework. Prior chain remains historical evidence; this is not final P confirmation or new C/A acceptance.'}
   delta.append({'item_id':i,'before':oldby[i]['item_subject_sha256'],'after':computed})
  else:assert computed==oldby[i]['item_subject_sha256'] and record==oldby[i]
 inheritance=js(P/'unchanged-168-inheritance.json')
 for r in inheritance['items']:
  assert newby[r['item_id']]==oldby[r['item_id']] and r['item_subject_sha256']==newby[r['item_id']]['item_subject_sha256']
 for r in condition_additions:assert newby[r['item_id']]['actual_uses']['conditional_carrier']==r
 for d in jl(P/'producer-binding-delta.jsonl'):
  obj,key=pointer(doc,d['json_pointer']);assert obj[key]==d['after']
 current=jl(folder/'actual-use-current.jsonl');assert len(current)==21 and current[:18]==jl(oldcurrent)
 for e in extras:
  rec=newby[e['linked_item_ids'][0]];matches=[r for r in current if r['association']['source_key_sha256']==e['source_key_sha256']]
  assert len(matches)==1 and matches[0]['current_projection']==e['current_projection']
  assert rec['n3_rendering_design']['current_use_scope']==matches[0]['current_projection']['payload']['after']['current_use_scope']
  assert rec['actual_uses']['conditional_carrier']==matches[0]['current_projection']['payload']['after']['conditional_carrier']
  for f in matches[0]['current_projection']['payload']['after']['current_owner_fields']:assert rec['exact_current_projection']['promotion']['owner_rows'][0][f['field']]==f['value']
 # Remove old final signatures from the current unsigned standard P. Their exact
 # old bytes and closed attempt remain in the archived predecessor, not erased.
 old_signature={k:doc.pop(k) for k in ('producer_task_id','producer_confirmation','same_P_standard_repair') if k in doc}
 doc['candidate_state']='unsigned exact same-original-P rework-01 confirmation candidate; not installed, signed, accepted or a continuation of old E397 acceptance'
 doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':'/root/m3_p_species_artifacts','final_producer_confirmed':False}
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 assert doc['subject_sha256']!=old['subject_sha256']
 doc['input_manifest']={**old['input_manifest'],'formal_target_path':BASE+'/input-manifest.json'}
 doc['reserved_receipts_only']=tsv(CAND/'receipt-id-reservations-abilities-rework-01.tsv')
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v10.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Bounded exact original-P named dependencies and full actual closed E397/C/A plus current P rework payload. Old author, hashes, conditions preserved. Candidate-local, not installed or new acceptance.'}
 doc['actual_prior_adjudication_inheritance']={'actual_A_path':inheritance['effective_A_path'],'actual_A_sha256':inheritance['effective_A_sha256'],'actual_predecessor_P_path':rel(OLDP),'actual_predecessor_P_sha256':PHASH,'old_attempt_state':'closed-with-required-rework','old_receipt_reservations':old['reserved_receipts_only'],'new_attempt':'rework-01-20261013','unchanged_168_inheritance_asset':BASE+'/original-P-unchanged-168-inheritance.json','inheritance_limit':inheritance['inheritance_limit'],'unchanged_168_item_records_exact':True,'reworked_three_items':delta,'signature_boundary':'No old P/C/A identity or acceptance signs this new candidate. The old actual confirmation remains in archived E397; this mechanical outlet has no literary authorship.'}
 doc['same_P_rework_materialization']={'actual_original_P_output_lock_sha256':LOCK,'owner_field_operations':4,'exact_N3_and_conditional_bindings':6,'old_current_records_preserved':18,'new_current_source_records':3,'current_records_total':21,'old_shared_records_unchanged':47,'old_conditions_preserved':5,'new_conditions':3,'old_raw_aggregate_preserved':43723,'source_key_rule':'uppercase SHA256 of UTF-8 compact JSON [route, original source path, full source SHA256, 1-based line]; each item directly binds actual emitted record','only_M3_subject_changes':delta,'new_manifest_real_guard_equal_old':True,'candidate_root_output_lock_sha256':CL,'mechanical_task_id':TASK}
 doc['attachments']=old_assets+[{'formal_target_path':p.relative_to(OUT/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
 assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=doc.keys()
 pnew=OUT/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed)
 assert all(sha(ROOT/p)==h for p,h in before_locks.items())
 verify(CAND/'output-locks.json',CL);verify(P/'output-locks.json',LOCK)
 save(OUT/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One genuine public m3_n2n4_batch_input_manifest_sha256 call during this synchronous preparation; same-call pure projection equality assertion, no minted reuse proof or cross-call cache','batch_id':BATCH,'actual_function_return':actual_input,'pure_projection_equal':True,'before_and_after_locks':before_locks,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all171_M2_fingerprints_equal_formal_and_old_P':True,'candidate_output_lock_sha256':CL,'script_sha256':sha(Path(__file__))})
 package_lock=OUT/(BATCH+'.rework-01.output-locks.json');save(package_lock,{'status':'unsigned exact original-P confirmation candidate only','candidate_output_lock_sha256':CL,'files':[{'path':r['candidate_local_path'],'formal_target_path':r['formal_target_path'],'sha256':r['sha256'],'bytes':r['bytes']} for r in doc['attachments']]+[{'path':rel(pnew),'formal_target_path':BASE+'.producer.json','sha256':sha(pnew),'bytes':pnew.stat().st_size}]})
 result={'batch_id':BATCH,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'formal_target_path':BASE+'.producer.json','package_lock_sha256':sha(package_lock),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual_input,'changed_items':delta,'unchanged168_item_records_exact':True,'archive_index_sha256':sha(archive),'candidate_output_lock_sha256':CL,'current_records':21,'shared_records':47,'conditions':8,'reserved_receipts_only':doc['reserved_receipts_only'],'producer_confirmed':False,'full_acceptance_QA_not_claimed':True}
 save(OUT/'qa.json',result);files_lock(OUT)
 print(json.dumps({**result,'output_lock_sha256':sha(OUT/'output-locks.json')},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
