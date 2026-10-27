"""Exact current TITLES/FORMATIONS with one real guard in this synchronous call."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
CAND=WORK/'all-scopes-v13';CL='C84EBC144C7A8A8B4755E02D4BD073EF0FA2B43C32C2913C43C02DEA057CB839'
AR=WORK/'evidence-archive-v17';AL='54D589AFB02BE070A904469D339DA6E1168CBFD97F71CC7983809D84AECA9D19'
STD=WORK/'standard-packages-titles-formations-v17';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OLDROOT=WORK/'standard-packages-names-places-v8/installation-root'

def main():
 assert not STD.exists();verify(CAND/'output-locks.json',CL);verify(AR/'output-locks.json',AL)
 np,tables,owners,tb,sources=model(CAND/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 packages=['TITLES','FORMATIONS'];docs={};idsby={};m2={};formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fowners={r['item_id']:r for r in formal['items']}
 for package in packages:
  b='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+b+'.final-20261013';docs[package]=js(OLDROOT/(base+'.producer.json'));assert 'producer_confirmation' not in docs[package]
  idsby[package]=sorted(r['item_id'] for r in docs[package]['item_records'])
  for r in docs[package]['item_records']:
   i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fowners,tables=formal)
 paths=[ROOT/'scripts'/n for n in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]
 paths += [np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json',Path(__file__)]
 before={rel(p):sha(p) for p in paths if p.is_file()};reads=M3M2GuardReadSet();first='M3-N2N4-20261011-TITLES'
 print('Running genuine public M2 guard for TITLES; FORMATIONS pure manifest only in this same synchronous call',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(first,idsby['TITLES'],item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
 def manifest(package):return {'schema_version':1,'stage':'M3','batch_id':'M3-N2N4-20261011-'+package,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in idsby[package]]}
 assert actual==np.canonical_payload_sha256(manifest('TITLES'))==docs['TITLES']['input_manifest_sha256'];assert all(sha(ROOT/p)==h for p,h in before.items())
 mat=CAND/'candidate-root/materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');bykey={r['source_key_sha256']:rows[n] for n,r in enumerate(index)}
 extras=jl(mat/'additional-current-use-projections.jsonl');newextras=jl(mat/'common-root-new-source-index.jsonl');newkeys={r['source_key_sha256'] for r in newextras}
 handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs};conds={r['item_id']:r for r in jl(mat/'conditional-forms-and-local-limits.jsonl')};selections={r['item_id']:r for r in tsv(CAND/'candidate-root/nomenclature/english-main-selections.tsv')}
 priorities=js(mat/'current-P-priority-requirements.json');carriers=jl(mat/'places-package-condition-carriers.jsonl');archive=AR/'installation-root'/TARGET/'archive-index-v16.json';catalog={(r['original_path'],r['sha256']):r for r in js(archive)['files']};reports=[]
 for package in packages:
  lower=package.lower();batch='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';folder=STD/'installation-root'/base
  shutil.copytree(OLDROOT/base,folder);doc=copy.deepcopy(docs[package]);oldby={r['item_id']:r for r in docs[package]['item_records']};ids=idsby[package];idset=set(ids)
  uses=jl(folder/'actual-use-current.jsonl');aggregate_changes=0
  for r in uses:
   key=r['association']['source_key_sha256']
   if key in bykey:
    if r['current_projection']!=bykey[key]:aggregate_changes+=1
    r['current_projection']=copy.deepcopy(bykey[key])
  localnew=[e for e in newextras if lower in e['packages']]
  for e in localnew:
   src=e['original_source'];ar=catalog[(src['path'],src['sha256'])]
   assert e['source_key_sha256'] not in {u['association']['source_key_sha256'] for u in uses}
   uses.append({'association':{'aggregate_line_1_based':None,'source_key_sha256':e['source_key_sha256'],'source_tuple':e['source_tuple'],'raw_record_sha256':e['raw_record_sha256'],'direct_item_ids':e['linked_item_ids'],'routing_item_ids':[],'linked_item_ids':e['linked_item_ids'],'packages':e['packages'],'association_rule':'Explicit exact original-P JSONL item and source tuple only; generic exclusion remains a bounded interface, not a new direct referent'},'explicit_dependency_edges':[],'current_projection':e['current_projection'],'raw_source':{'formal_target_path':ar['formal_target_path'],'original_path':src['path'],'file_sha256':src['sha256'],'source_line_1_based':src['line_1_based'],'raw_record_sha256':e['raw_record_sha256']},'current_scope_roles':['exact-original-P-current-construction-or-text-overlay'],'count_limit':e['count_limit']})
  savejl(folder/'actual-use-current.jsonl',uses)
  localextras=[e for e in extras if lower in e['packages']];savejl(folder/'additional-current-use-projections.jsonl',localextras)
  localhandoffs=[h for h in handoffs if h['package']==lower];assert len(localhandoffs)==len(ids);savejl(folder/'exact-P-scope-handoffs.jsonl',localhandoffs)
  savejl(folder/'conditional-forms-and-local-limits.jsonl',[conds[i] for i in ids if i in conds])
  savejl(folder/'complete-package-condition-carriers.jsonl',[r for r in carriers if r['package']==lower])
  savejl(folder/'current-original-P-operations.jsonl',[{'item_id':h['item_id'],'operations':h.get('current_original_P_operations',[]),'current_effective_priority':h.get('current_effective_priority'),'current_complete_P_textual_overlay':h.get('current_complete_P_textual_overlay')} for h in localhandoffs if h.get('current_original_P_operations') or h.get('current_effective_priority')])
  save(folder/'current-original-P-priority.json',{i:priorities[i] for i in ids if i in priorities})
  if package=='FORMATIONS':
   names=('formation-local-current-rules.jsonl','formations-five-element-priority.json','formations-current-priority-use-deltas.jsonl','formations-owner-field-deltas.jsonl','formations-retained-controls.json','bull-current-constructions.json','bull-exact-current-use-operations.jsonl')
  else:names=('titles-exact-current-field-deltas.jsonl','titles-bull-current-constructions.json','titles-bull-current-text-overlays.jsonl','titles-bull-exact-field-deltas.jsonl','titles-bull-exact-handoff-deltas.jsonl')
  for name in names:shutil.copyfile(mat/name,folder/name)
  changed=[]
  for r in doc['item_records']:
   i=r['item_id'];old=oldby[i];p=r['exact_current_projection'];p['selection']=copy.deepcopy(selections[i]);p['promotion']=np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
   for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:p[key]=[copy.deepcopy(x) for x in tables[table] if x['item_id']==i]
   p['item']=copy.deepcopy(owners[i]);r['n4_system_review']['canonical_rendering']=selections[i]['english_main'];h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
   if h!=r['item_subject_sha256']:changed.append({'item_id':i,'before':r['item_subject_sha256'],'after':h});r['item_subject_sha256']=h
   r['actual_uses']['conditional_carrier']=copy.deepcopy(conds.get(i));r['actual_uses']['additional_source_key_sha256s']=[e['source_key_sha256'] for e in localextras if i in e['linked_item_ids']]
   addedkeys=[e['source_key_sha256'] for e in localnew if i in e['linked_item_ids']];r['actual_uses']['source_key_sha256s']+=addedkeys
   r['actual_uses']['current_original_P_priority_asset']=base+'/current-original-P-priority.json'
   if package=='FORMATIONS':r['actual_uses']['complete_current_BC_local_rules_asset']=base+'/formation-local-current-rules.jsonl'
   if i in priorities:r['effective_current_original_P_priority']=copy.deepcopy(priorities[i])
   if hby[i].get('current_original_P_operations'):r['effective_current_original_P_operations']=copy.deepcopy(hby[i]['current_original_P_operations'])
   if hby[i].get('current_complete_P_textual_overlay'):r['effective_current_complete_P_textual_overlay']=copy.deepcopy(hby[i]['current_complete_P_textual_overlay'])
  expected={'NOM-001360','NOM-002765','NOM-003127'} if package=='TITLES' else {r['item_id'] for r in jl(mat/'formations-owner-field-deltas.jsonl')}
  assert {r['item_id'] for r in changed}==expected
  inputdoc=manifest(package);inputhash=np.canonical_payload_sha256(inputdoc);assert inputhash==doc['input_manifest_sha256'];assert js(folder/'input-manifest.json')==inputdoc
  doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  doc['candidate_state']='unsigned exact original-P current successor; not installed or accepted'
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v16.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Append-only exact original-P and explicitly dispatched C archive requirements, preserving all genuine historical bytes and authors; not retroactive signature.'}
  doc['exact_current_successor']={'mechanical_task_id':TASK,'predecessor_standard_path':rel(OLDROOT/(base+'.producer.json')),'predecessor_standard_sha256':sha(OLDROOT/(base+'.producer.json')),'candidate_output_lock_sha256':CL,'changed_items':changed,'aggregate_current_records_changed':aggregate_changes,'new_source_wrappers':len(localnew),'whole_current_conditions_and_handoffs_bound':True,'M2_fingerprints_and_manifest_equal_original_accepted_base':True,'guard_scope':'TITLES real public guard; FORMATIONS canonical projection only in this same synchronous invocation; no independent FORMATIONS guard claim, no cross-call cache','full_acceptance_QA_not_claimed':True}
  doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
  pnew=STD/'installation-root'/(base+'.producer.json');save(pnew,doc)
  assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items())
  pkg=STD/(batch+'.output-locks.json');save(pkg,{'status':'unsigned exact original-P confirmation candidate','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
  report={'batch_id':batch,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(pkg),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':inputhash,'member_count':len(ids),'changed_item_count':len(changed),'aggregate_current_records_changed':aggregate_changes,'new_source_wrappers':len(localnew)};reports.append(report);print(json.dumps(report),flush=True)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(CAND/'output-locks.json',CL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One genuine TITLES public guard; exact first canonical projection assertion, FORMATIONS pure projection in same synchronous preparation. No minted proof or cross-call cache; pure second manifest is not an independent M2 acceptance.','actual_first_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all_M2_subjects_equal_formal':len(m2),'candidate_output_lock_sha256':CL,'script_sha256':sha(Path(__file__))})
 save(STD/'qa.json',{'packages':reports,'archive_index_sha256':sha(archive),'producer_confirmed':False,'full_acceptance_QA_not_claimed':True});files_lock(STD);print(json.dumps({'output_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
