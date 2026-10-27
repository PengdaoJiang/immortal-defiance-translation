"""PLACES exact final unsigned current successor, with a fresh public guard."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
CAND=WORK/'all-scopes-v17';CL='65D9BA38D7D0F39433D83ED55D2E800436BB6F1F9312672D47C0AB7541C5E597'
AR=WORK/'evidence-archive-v21';AL='94B84462116637DC773C4B7967F2EC8047D7237F567B6341D66147F6752B4F62'
STD=WORK/'standard-package-places-v20';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';BATCH='M3-N2N4-20261011-PLACES';BASE='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013'
OLDROOT=WORK/'standard-packages-names-places-v8/installation-root'

def main():
 assert not STD.exists();verify(CAND/'output-locks.json',CL);verify(AR/'output-locks.json',AL)
 oldp=OLDROOT/(BASE+'.producer.json');assert sha(oldp)=='3867451685A1104CBCA193A766DE54362C9F82EC002F067E96FB6A1D9B54401E';old=js(oldp);doc=copy.deepcopy(old);assert 'producer_confirmation' not in doc
 np,tables,owners,tb,sources=model(CAND/'candidate-root');assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 ids=sorted(r['item_id'] for r in doc['item_records']);assert len(ids)==369;formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};m2={}
 for r in doc['item_records']:
  i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal)
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',oldp,Path(__file__)]
 before={rel(p):sha(p) for p in paths};reads=M3M2GuardReadSet();print('Running genuine fresh PLACES public M2 guard',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH);manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]};assert actual==np.canonical_payload_sha256(manifest)==old['input_manifest_sha256']
 folder=STD/'installation-root'/BASE;shutil.copytree(OLDROOT/BASE,folder);assert js(folder/'input-manifest.json')==manifest
 mat=CAND/'candidate-root/materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');bykey={r['source_key_sha256']:rows[n] for n,r in enumerate(index)};uses=jl(folder/'actual-use-current.jsonl');olduses=copy.deepcopy(uses);currentchanges=[]
 for r in uses:
  key=r['association']['source_key_sha256']
  if key in bykey:
   if r['current_projection']!=bykey[key]:currentchanges.append(key)
   r['current_projection']=copy.deepcopy(bykey[key])
 archive=AR/'installation-root'/TARGET/'archive-index-v20.json';catalog={(r['original_path'],r['sha256']):r for r in js(archive)['files']};extras=[r for r in jl(mat/'additional-current-use-projections.jsonl') if 'places' in r['packages']];new=[r for r in jl(mat/'common-root-new-source-index.jsonl') if 'places' in r['packages']];assert len(new)==1
 for e in new:
  src=e['original_source'];ar=catalog[(src['path'],src['sha256'])];assert e['source_key_sha256'] not in {r['association']['source_key_sha256'] for r in uses}
  uses.append({'association':{'aggregate_line_1_based':None,'source_key_sha256':e['source_key_sha256'],'source_tuple':e['source_tuple'],'raw_record_sha256':e['raw_record_sha256'],'direct_item_ids':e['linked_item_ids'],'routing_item_ids':[],'linked_item_ids':e['linked_item_ids'],'packages':e['packages'],'association_rule':'Exact current original-P source record; package-level1518 camp construction has no invented direct owner'},'explicit_dependency_edges':[],'current_projection':copy.deepcopy(e['current_projection']),'raw_source':{'formal_target_path':ar['formal_target_path'],'original_path':src['path'],'file_sha256':src['sha256'],'source_line_1_based':src['line_1_based'],'raw_record_sha256':e['raw_record_sha256']},'current_scope_roles':['current-original-P1518-patch-and-source-binding'],'count_limit':e['count_limit']})
 savejl(folder/'actual-use-current.jsonl',uses);savejl(folder/'additional-current-use-projections.jsonl',extras)
 handoffs=[r for r in jl(mat/'exact-scope-P-handoffs.jsonl') if r['package']=='places'];assert len(handoffs)==369;hby={r['item_id']:r for r in handoffs};savejl(folder/'exact-P-scope-handoffs.jsonl',handoffs)
 conds={r['item_id']:r for r in jl(mat/'conditional-forms-and-local-limits.jsonl')};savejl(folder/'conditional-forms-and-local-limits.jsonl',[conds[i] for i in ids if i in conds]);carriers=[r for r in jl(mat/'places-package-condition-carriers.jsonl') if r['package']=='places'];savejl(folder/'complete-package-condition-carriers.jsonl',carriers)
 names=('places-final-exact-owner-delta.jsonl','places-final-exact-current-interface-delta.jsonl','places-final-owner-decisions.json','places-final-retained-controls.jsonl','places-final-scope-dispositions.jsonl','places-final-producer.md','places-final-owner-locator-resolutions.jsonl','places-nie-current-bindings.jsonl','bull-current-constructions.json','bull-source-rebinding.jsonl')
 for name in names:shutil.copyfile(mat/name,folder/name)
 savejl(folder/'current-original-P-operations.jsonl',[{'item_id':h['item_id'],'operations':h.get('current_original_P_operations',[]),'current_effective_priority':h.get('current_effective_priority')} for h in handoffs if h.get('current_original_P_operations') or h.get('current_effective_priority')])
 priorities=js(mat/'current-P-priority-requirements.json');save(folder/'current-original-P-priority.json',{i:priorities[i] for i in ids if i in priorities});selections={r['item_id']:r for r in tsv(CAND/'candidate-root/nomenclature/english-main-selections.tsv')};changed=[]
 for r in doc['item_records']:
  i=r['item_id'];p=r['exact_current_projection'];p['item']=copy.deepcopy(owners[i]);p['selection']=copy.deepcopy(selections[i]);p['promotion']=np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  for name,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:p[key]=[copy.deepcopy(x) for x in tables[name] if x['item_id']==i]
  assert all(sources[x['source_id']]==x for x in p['linked_sources'])
  h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if h!=r['item_subject_sha256']:changed.append({'item_id':i,'before':r['item_subject_sha256'],'after':h});r['item_subject_sha256']=h
  r['n4_system_review']['canonical_rendering']=selections[i]['english_main'];r['actual_uses']['conditional_carrier']=copy.deepcopy(conds.get(i));r['actual_uses']['additional_source_key_sha256s']=[e['source_key_sha256'] for e in extras if i in e['linked_item_ids']]
  r['actual_uses']['explicit_current_Nie_consumption_asset']=BASE+'/places-nie-current-bindings.jsonl';r['actual_uses']['current_package_1518_source_binding_asset']=BASE+'/bull-source-rebinding.jsonl';r['actual_uses']['current_original_P_priority_asset']=BASE+'/current-original-P-priority.json'
  if i in priorities:r['effective_current_original_P_priority']=copy.deepcopy(priorities[i])
  if hby[i].get('current_original_P_operations'):r['effective_current_original_P_operations']=copy.deepcopy(hby[i]['current_original_P_operations'])
 expected={d['item_id'] for d in jl(mat/'places-final-exact-owner-delta.jsonl')}|{'NOM-001313','NOM-001514'};assert {r['item_id'] for r in changed}==expected
 assert len(currentchanges)==175 and len(uses)==len(olduses)+1
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['candidate_state']='unsigned same-original-P exact PLACES successor; no final P/C/A or installation'
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v20.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Version-appended exact original-P bounded owner/interface/construction/source packets and their named direct literary dependencies; original authors and historical bytes remain.'}
 doc['exact_current_PLACES_successor']={'mechanical_task_id':TASK,'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'candidate_output_lock_sha256':CL,'owner_return_fields':77,'legal_index_differences_retained':40,'later_Bull_new_P_items':2,'conditional_fields':6,'full_current_tree_interface_lines':2,'changed_items':changed,'Nie_current_bindings':175,'new1518source_records':1,'no_extra_direct1518owner_inferred':True,'raw_old_spans_and_historical_false1518_witness_preserved':True,'same_M2_manifest_after_genuine_fresh_guard':True,'full_acceptance_QA_not_claimed':True}
 doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(CAND/'output-locks.json',CL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One fresh genuine public guard with same-call canonical assertion; no cross-call cache or minted reuse proof','actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all369_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':CL,'script_sha256':sha(Path(__file__))})
 pkg=STD/(BATCH+'.output-locks.json');save(pkg,{'status':'unsigned exact same-original-P confirmation candidate','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
 report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'package_lock_sha256':sha(pkg),'candidate_output_lock_sha256':CL,'archive_index_sha256':sha(archive),'member_count':len(ids),'changed_item_count':len(changed),'current_records':len(uses),'changed_old_current_records':len(currentchanges),'new_package_source_records':len(new),'producer_confirmed':False,'full_acceptance_QA_not_claimed':True};save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
