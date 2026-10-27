"""Exact already-frozen Wang Lin P returns, preparation then fresh guard."""
import argparse,copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
CAND=W/'all-scopes-v18';CL='6506644AFC0D8E256FCD8960FA7AF3B665FA8B0B138053DBD266E5E561E97710';AR=W/'evidence-archive-v22';AL='8B07167C195A42832396E05E77A234E85DF1947F5FD39698D17ADF7E9E592AB2';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
BATCH='M3-N2N4-20261011-WANGLIN';BASE='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013';OLDROOT=W/'standard-packages-names-places-v8/installation-root';OLDP=OLDROOT/(BASE+'.producer.json');OH='B667B396BD7EF5BBA5EFA5325EDBF2BCFCA0851B2DBF03260CBAC7AB4C7D4F0E'
PREP=W/'prepared-wanglin-v22';STD=W/'standard-package-wanglin-v22';P=ROOT/'build/native-construction/m3-p-places-materials-20261013';JOB=ROOT/'build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-02'

def prepare():
 assert not PREP.exists();verify(CAND/'output-locks.json',CL);verify(AR/'output-locks.json',AL);assert sha(OLDP)==OH
 locks=[verify(P/'wanglin-five-alias-return-20261013/output-locks.json','A8E17B25B0E2E5A8BDFFA414E0AC15B6680EA010F0BB08B2EB49BD95E3068899'),verify(JOB/'output-locks.json','4FD246B57B7269E78A2832146C5919A28D3F4B1D34CD3A2C08814AD4DE00D1EA')]
 np,tables,owners,tb,sources=model(CAND/'candidate-root');doc=js(OLDP);old=copy.deepcopy(doc);assert 'producer_confirmation' not in doc;ids=sorted(r['item_id'] for r in doc['item_records']);assert len(ids)==15
 folder=PREP/'installation-root'/BASE;shutil.copytree(OLDROOT/BASE,folder);mat=CAND/'candidate-root/materialization'
 rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');bykey={r['source_key_sha256']:rows[n] for n,r in enumerate(index)};uses=jl(folder/'actual-use-current.jsonl');olduses=copy.deepcopy(uses);changedkeys=[]
 for r in uses:
  k=r['association']['source_key_sha256']
  if k in bykey and r['current_projection']!=bykey[k]:changedkeys.append(k);r['current_projection']=copy.deepcopy(bykey[k])
 assert changedkeys==['20CD5574DF59F598C10A78064A9934D0426AC8041F29AFD310682F6C3EA653E6'] and len(uses)==51
 savejl(folder/'actual-use-current.jsonl',uses);extras=[r for r in jl(mat/'additional-current-use-projections.jsonl') if 'wanglin' in r['packages']];assert len(extras)==58 and extras==jl(folder/'additional-current-use-projections.jsonl')
 handoffs=[r for r in jl(mat/'exact-scope-P-handoffs.jsonl') if r['package']=='wanglin'];assert len(handoffs)==15;hby={r['item_id']:r for r in handoffs};savejl(folder/'exact-P-scope-handoffs.jsonl',handoffs)
 carriers=[r for r in jl(mat/'places-package-condition-carriers.jsonl') if r['package']=='wanglin'];assert len(carriers)==5;savejl(folder/'complete-package-condition-carriers.jsonl',carriers)
 rep=[r for r in jl(mat/'places-local-representation-packets.jsonl') if r['package']=='WANGLIN'];assert len(rep)==1;savejl(folder/'current-effective-representations.jsonl',rep)
 ops=[r for r in jl(mat/'places-local-exact-operation-and-copy-map.jsonl') if r['locked_P_operation']['package']=='WANGLIN'];assert len(ops)==7;savejl(folder/'exact-current-operation-copy-map.jsonl',ops)
 legacy=[r for r in jl(mat/'places-local-legacy-successor-and-prose-selectors.jsonl') if r['package']=='WANGLIN'];savejl(folder/'current-legacy-prose-priority.jsonl',legacy)
 shutil.copyfile(mat/'places-local-current-source-bindings-and-limits.json',folder/'current-source-bindings-and-limits.json')
 for name in ('wanglin-five-alias-return.jsonl','wanglin-exact-alias-handoff-copy-operations.jsonl'):shutil.copyfile(mat/name,folder/name)
 for sub in ('wanglin-five-alias-return-20261013','local-effective-successor-repairs-20261013'):
  shutil.copyfile(P/sub/'producer.md',folder/(sub+'-producer.md'))
 savejl(folder/'current-original-P-operations.jsonl',[{'item_id':r['item_id'],'operations':r.get('current_original_P_operations',[]),'current_alias_copy_consumer_rule':r.get('current_alias_copy_consumer_rule')} for r in handoffs if r.get('current_original_P_operations') or r.get('current_alias_copy_consumer_rule')])
 edits=jl(mat/'wanglin-five-alias-return.jsonl');assert len(edits)==5
 for d in edits:
  obj,key=pointer(doc,d['pointer']);assert obj[key]==d['before'];obj[key]=d['after']
 changed=[]
 for r in doc['item_records']:
  i=r['item_id'];p=r['exact_current_projection'];assert p['item']==owners[i] and p['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:assert p[key]==[x for x in tables[table] if x['item_id']==i]
  assert all(sources[x['source_id']]==x for x in p['linked_sources']);h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if h!=r['item_subject_sha256']:changed.append({'item_id':i,'before':r['item_subject_sha256'],'after':h});r['item_subject_sha256']=h
  assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
  r['actual_uses']['current_effective_representation_asset']=BASE+'/current-effective-representations.jsonl';r['actual_uses']['current_source_rebinding_asset']=BASE+'/current-source-bindings-and-limits.json';r['actual_uses']['current_legacy_prose_priority_asset']=BASE+'/current-legacy-prose-priority.jsonl';r['actual_uses']['current_alias_copy_operation_asset']=BASE+'/wanglin-exact-alias-handoff-copy-operations.jsonl'
  assert r['actual_uses']['additional_source_key_sha256s']==[e['source_key_sha256'] for e in extras if i in e['linked_item_ids']]
  r['effective_current_original_P_operations']=copy.deepcopy(hby[i].get('current_original_P_operations',[]));r['effective_current_alias_copy_rule']=hby[i].get('current_alias_copy_consumer_rule')
 assert {r['item_id'] for r in changed}=={d['item_id'] for d in edits};assert len(jl(folder/'wanglin-exact-alias-handoff-copy-operations.jsonl'))==70
 archive=AR/'installation-root'/TARGET/'archive-index-v21.json';catalog={(r['original_path'],r['sha256']):r for r in js(archive)['files']};needed=[]
 for e in extras:
  s=e['original_source'];assert (s['path'],s['sha256']) in catalog
 for p in (P/'wanglin-five-alias-return-20261013/producer.md',P/'local-effective-successor-repairs-20261013/producer.md',JOB/'representation-packets.jsonl'):
  entry=catalog[(rel(p),sha(p))];assert sha(ROOT/entry['candidate_local_path'])==entry['sha256'];needed.append(entry)
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['candidate_state']='unsigned original-P WANGLIN current successor; exact prior choices restored, no new literary selection or final signature'
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v21.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Existing exact original-P Wang Lin return, current representation and inherited named P/C/A paths retained. No unrelated archive recopy and no automatic completeness claim from a file count.'}
 doc['current_WANGLIN_materialization']={'mechanical_task_id':TASK,'predecessor_producer_path':rel(OLDP),'predecessor_producer_sha256':OH,'candidate_output_lock_sha256':CL,'five_alias_fields':edits,'seventy_shared_alias_copies_not_direct_uses':70,'changed_item_subjects':changed,'current_aggregate_records':51,'changed_current_record_keys':changedkeys,'current_additional_title_bindings':58,'current_additional_role':'These58 exact existing source keys are consumed from additional-current-use-projections.jsonl through per-item additional_source_key_sha256s, once per key, not additional occurrences emitted by duplicated explanatory copies.','complete_current_condition_carriers':5,'complete_representation_records':1,'precise_operation_locations':7,'old_raw_and_before_arrays_preserved':True,'ENT0001_Wang_Lin_and_Lumo_owner_unchanged':True,'new_guard_not_yet_run':True}
 doc['attachments']=[{'formal_target_path':p.relative_to(PREP/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=PREP/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 save(PREP/'qa.json',{'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'old_input_manifest_sha256':doc['input_manifest_sha256'],'changed_items':changed,'current_records':51,'changed_current_records':1,'current_additional_title_bindings':58,'seventy_alias_copies':70,'current_conditions':5,'original_P_sources_verified':needed,'no_new_guard_or_signature_claimed':True});save(PREP/'input-locks.json',{'locks':locks,'candidate_output_lock_sha256':CL,'archive_output_lock_sha256':AL,'old_P_sha256':OH,'script_sha256':sha(Path(__file__))});files_lock(PREP);print(json.dumps({'prepared_lock':sha(PREP/'output-locks.json'),'subject':doc['subject_sha256']}),flush=True)

def standard():
 assert not STD.exists();prep_hash=sha(PREP/'output-locks.json');verify(PREP/'output-locks.json',prep_hash);verify(CAND/'output-locks.json',CL);assert sha(OLDP)==OH
 np,tables,owners,tb,sources=model(CAND/'candidate-root');doc=js(PREP/'installation-root'/(BASE+'.producer.json'));ids=sorted(r['item_id'] for r in doc['item_records'])
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};m2={}
 for r in doc['item_records']:
  i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal)
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',OLDP,Path(__file__)];before={rel(p):sha(p) for p in paths};reads=M3M2GuardReadSet();print('Running fresh genuine WANGLIN public M2 guard',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH);manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]};assert actual==np.canonical_payload_sha256(manifest)==doc['input_manifest_sha256'];assert js(PREP/'installation-root'/BASE/'input-manifest.json')==manifest
 folder=STD/'installation-root'/BASE;shutil.copytree(PREP/'installation-root'/BASE,folder);doc['current_WANGLIN_materialization']['new_guard_not_yet_run']=False;doc['current_WANGLIN_materialization']['actual_guard_manifest_return']=actual;doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(PREP/'output-locks.json',prep_hash);verify(CAND/'output-locks.json',CL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One fresh genuine public guard, same-call exact canonical assertion; no cross-call cache or minted proof','actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all15_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':CL,'prepared_output_lock_sha256':prep_hash,'script_sha256':sha(Path(__file__))})
 pkg=STD/(BATCH+'.output-locks.json');save(pkg,{'status':'unsigned exact same-original-P confirmation candidate','files':[{'path':r['candidate_local_path'],'sha256':r['sha256'],'bytes':r['bytes'],'formal_target_path':r['formal_target_path']} for r in doc['attachments']]+[{'path':rel(pnew),'sha256':sha(pnew),'bytes':pnew.stat().st_size}]});report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'package_lock_sha256':sha(pkg),'candidate_output_lock_sha256':CL,'member_count':15,'changed_item_count':5,'current_records':51,'additional_current_source_records':58,'changed_old_current_records':1,'current_condition_carriers':5,'producer_confirmed':False,'full_acceptance_QA_not_claimed':True};save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','standard']);a=p.parse_args();prepare() if a.mode=='prepare' else standard()
