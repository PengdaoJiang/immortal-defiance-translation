"""Exact original-P five-item prose successor; one fresh real public M2 guard."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
from prepare_0080_five_rework_20261015 import ROOT,WORK,TASK,AUTHOR,OLDP,OH,P,PH,ITEMS,BASE,BATCH,TARGET
CAND=WORK/'all-scopes-v18';CL='6506644AFC0D8E256FCD8960FA7AF3B665FA8B0B138053DBD266E5E561E97710'
AR=WORK/'evidence-archive-v22';AL='8B07167C195A42832396E05E77A234E85DF1947F5FD39698D17ADF7E9E592AB2'
STD=WORK/'standard-package-0080-rework-v21'

def main():
 assert not STD.exists();verify(CAND/'output-locks.json',CL);verify(AR/'output-locks.json',AL);assert sha(OLDP)==OH and sha(P)==PH
 old=js(OLDP);doc=js(CAND/'prepared-standard-root'/(BASE+'.producer.json'));ids=sorted(r['item_id'] for r in doc['item_records']);oldby={r['item_id']:r for r in old['item_records']};by={r['item_id']:r for r in doc['item_records']}
 np,tables,owners,tb,sources=model(CAND/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};m2={}
 for i in ids:
  m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==oldby[i]['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal)
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json',OLDP,P,Path(__file__)]
 before={rel(p):sha(p) for p in paths if p.is_file()};reads=M3M2GuardReadSet();print('Running fresh genuine public M2 guard for 0080 rework-01',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH);manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]};assert actual==np.canonical_payload_sha256(manifest)==old['input_manifest_sha256']
 print('True current M2 guard passed; building exact unsigned successor',flush=True)
 oldassets=[]
 for r in old['attachments']:
  src=ROOT/r['candidate_local_path'];assert sha(src)==r['sha256'];dst=STD/'installation-root'/r['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);oldassets.append({**r,'candidate_local_path':rel(dst)})
 folder=STD/'installation-root'/BASE;shutil.copytree(CAND/'prepared-standard-root'/BASE,folder);assert js(folder/'input-manifest.json')==manifest
 oldasset={Path(r['formal_target_path']).name:ROOT/r['candidate_local_path'] for r in oldassets};oldcurrent=jl(oldasset['actual-use-current.jsonl']);extras=jl(folder/'additional-current-use-projections.jsonl');assert len(extras)==14
 archive=AR/'installation-root'/TARGET/'archive-index-v21.json';catalog={(r['original_path'],r['sha256']):r for r in js(archive)['files']};wrappers=[]
 for e in extras:
  src=e['original_source'];ar=catalog[(src['path'],src['sha256'])]
  wrappers.append({'association':{'aggregate_line_1_based':None,'source_key_sha256':e['source_key_sha256'],'source_tuple':e['source_tuple'],'raw_record_sha256':e['raw_record_sha256'],'direct_item_ids':e['linked_item_ids'],'routing_item_ids':[],'linked_item_ids':e['linked_item_ids'],'packages':['0080'],'association_role':e['association_role'],'association_rule':'Original-P exact source row and item key, not English-string matching; interpretation rows are not naming occurrences'},'explicit_dependency_edges':[],'current_projection':copy.deepcopy(e['current_projection']),'raw_source':{'formal_target_path':ar['formal_target_path'],'original_path':src['path'],'file_sha256':src['sha256'],'source_line_1_based':src['line_1_based'],'raw_record_sha256':e['raw_record_sha256']},'current_scope_roles':[e['association_role']],'count_limit':e['count_limit']})
 assert not ({r['association']['source_key_sha256'] for r in oldcurrent}&{r['association']['source_key_sha256'] for r in wrappers})
 raw=oldasset['actual-use-current.jsonl'].read_bytes();assert not raw or raw.endswith(b'\n');(folder/'actual-use-current.jsonl').write_bytes(raw+b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8') for r in wrappers))
 current=jl(folder/'actual-use-current.jsonl');assert current[:len(oldcurrent)]==oldcurrent and len(current)==len(oldcurrent)+14
 handoffs=jl(folder/'exact-P-scope-handoffs.jsonl');hby={r['item_id']:r for r in handoffs};savejl(folder/'current-original-P-operations.jsonl',[{'item_id':h['item_id'],'operations':h.get('current_original_P_operations',[]),'current_interpretation_precedence':h.get('current_interpretation_precedence')} for h in handoffs if h.get('current_original_P_operations')])
 delta=[]
 for i in ids:
  r=by[i];p=r['exact_current_projection'];assert p['item']==owners[i] and p['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:assert p[key]==[x for x in tables[table] if x['item_id']==i]
  assert all(sources[x['source_id']]==x for x in p['linked_sources']);computed=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert computed==r['item_subject_sha256']
  if i not in ITEMS:assert r==oldby[i]
  else:
   assert computed!=oldby[i]['item_subject_sha256'];delta.append({'item_id':i,'before':oldby[i]['item_subject_sha256'],'after':computed});keys=[e['source_key_sha256'] for e in extras if i in e['linked_item_ids']];assert r['actual_uses']['source_key_sha256s']==keys
   r['effective_inherited_literary_chain']['current_original_P_operations']=copy.deepcopy(hby[i]['current_original_P_operations']);r['effective_inherited_literary_chain']['current_original_P_interpretation']=copy.deepcopy(hby[i]['current_original_P_interpretation']);r['effective_inherited_literary_chain']['current_interpretation_precedence']=hby[i]['current_interpretation_precedence']
   for key in keys:assert len([u for u in current if u['association']['source_key_sha256']==key])==1
 assert len(delta)==5 and len(ids)==280
 guides=jl(folder/'0080-rework-nine-current-uses.jsonl');assert len(guides)==9
 for g in guides:
  matches=[u for u in wrappers if u['current_projection']['payload'].get('current_use_record',{}).get('candidate_id')==g['candidate_id']];assert len(matches)==1 and matches[0]['current_projection']['payload']['current_use_record']==g['after'] and matches[0]['current_projection']['payload']['exact_original_P_speaker_action_condition']==g['exact_original_P_speaker_action_condition']
 doc.pop('role',None);doc.pop('status',None);doc['input_manifest']={**old['input_manifest'],'formal_target_path':BASE+'/input-manifest.json'};doc['original_P_prose_materialization']['guard_not_yet_run']=False;doc['original_P_prose_materialization']['actual_guard_manifest_return']=actual
 doc['candidate_state']='unsigned exact original-P 0080 rework-01 confirmation candidate; prior 275 actual-A dispositions inherited, no signature or acceptance on these new bytes'
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v21.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Version-appended exact original-P five-item prose, complete named N/G originals and actual closed 0080 P/C/A components. Unchanged valid dependencies remain reachable by original-path/hash. Candidate-local, not installed or new acceptance.'}
 doc['current_use_successor']={'prior_current_record_count':len(oldcurrent),'new_current_records':14,'interpretation_records_not_occurrences':5,'direct_source_form_records':9,'total_current_records':len(current),'old_records_byte_prefix_preserved':True,'current_P_source_sha256':PH,'candidate_output_lock_sha256':CL,'275_unaffected_item_records_literal':True,'reworked_items':delta,'formal_M2_and_input_manifest_unchanged_after_fresh_guard':True}
 doc['attachments']=oldassets+[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=doc.keys();assert all('producer_confirmation' not in d for d in [doc]);assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(CAND/'output-locks.json',CL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One fresh genuine public guard with same-call canonical assertion; no cross-call cache or minted reuse proof','actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all280_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':CL,'script_sha256':sha(Path(__file__))})
 pkg=STD/(BATCH+'.rework-01.output-locks.json');save(pkg,{'status':'unsigned exact original-P confirmation candidate','files':[{'path':r['candidate_local_path'],'sha256':r['sha256'],'bytes':r['bytes'],'formal_target_path':r['formal_target_path']} for r in doc['attachments']]+[{'path':rel(pnew),'sha256':sha(pnew),'bytes':pnew.stat().st_size,'formal_target_path':BASE+'.producer.json'}]})
 report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'package_lock_sha256':sha(pkg),'candidate_output_lock_sha256':CL,'archive_index_sha256':sha(archive),'member_count':280,'changed_items':delta,'current_records':len(current),'new_current_records':14,'nine_direct_source_form_records':9,'275_unaffected_records_literal':True,'reserved_receipts_only':doc['reserved_receipts_only'],'producer_confirmed':False,'full_acceptance_QA_not_claimed':True};save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
