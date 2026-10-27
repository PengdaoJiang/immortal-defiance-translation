"""Consume exact locked Sol path maps for original-P current-use repairs only."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
JOB=ROOT/'build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-02'
JLOCK='4FD246B57B7269E78A2832146C5919A28D3F4B1D34CD3A2C08814AD4DE00D1EA'
PRE=WORK/'all-scopes-v9';OUT=WORK/'all-scopes-v10';AR=WORK/'evidence-archive-v13';STD=WORK/'standard-packages-places-local-v14'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'

def carrier_key(r):return (r['package'],r['source']['path'],r['source']['sha256'])

def main():
 assert not OUT.exists() and not AR.exists() and not STD.exists()
 prev=verify(PRE/'output-locks.json','BB5AFF26F42AF57D7C11610E7B3C4240B81B91537CB50198E00612E893625B43')
 joblock=verify(JOB/'output-locks.json',JLOCK);jobinput=verify(JOB/'input-locks.json','520D3617B5FFA98C76C082A5F04D23AB8D4AB80092F741CBFBDE7DEFC8134060')
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for name in ('receipt-id-reservations.tsv','receipt-id-reservations-abilities-rework-01.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/name,OUT/name)
 mat=dest/'materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');raw=(mat/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines()
 sourcepackets=jl(JOB/'full-table-selected-records.jsonl');assert len(sourcepackets)==7
 for p in sourcepackets:
  n=p['aggregate_line_1_based']-1;assert rows[n]==p['full_current_record'] and index[n]==p['full_association_record']
  assert index[n]['source_key_sha256']==p['source_key_sha256'] and sha_bytes(raw[n])==index[n]['raw_record_sha256']
  assert json.loads(raw[n])==p['full_raw_record'];rows[n]=copy.deepcopy(p['proposed_current_record'])
 savejl(mat/'current-use-payloads.jsonl',rows)
 carriers=jl(mat/'places-package-condition-carriers.jsonl');bycarrier={carrier_key(r):n for n,r in enumerate(carriers)};packetlist=jl(JOB/'current-record-packets.jsonl')
 for p in packetlist:
  if not p['carrier']['path'].endswith('/complete-package-condition-carriers.jsonl'):continue
  old=p['full_locked_record'];n=bycarrier[carrier_key(old)];assert carriers[n]==old
  carriers[n]=copy.deepcopy(p['proposed_current_record'])
 for p in jl(JOB/'materials-usage-prose-current-packets.jsonl'):
  n=bycarrier[carrier_key(p['full_locked_record'])];assert carriers[n]==p['full_locked_record'];carriers[n]=copy.deepcopy(p['proposed_current_record'])
 # Explicitly bind the exact source-specific P prose to old mixed explanation
 # lines, rather than deleting their unrelated conditions or inventing rewrites.
 legacy=jl(JOB/'legacy-successor-and-prose-selectors.jsonl')
 for p in legacy:
  if p['kind']!='legacy current prose exact locator':continue
  locked=jl(ROOT/p['carrier']['path'])[p['record_1_based']-1];n=bycarrier[carrier_key(locked)];r=carriers[n]
  historical=r.get('content_utf8_exact',r.get('historical_content_utf8_exact'));assert historical.splitlines()[p['line_1_based']-1]==p['full_original_line']
  r.setdefault('current_original_P_source_component_priorities',[]).append(copy.deepcopy(p))
  r['current_source_component_consumer_rule']='Only the explicitly governed source component in the preserved mixed line is superseded by the attached exact original-P paragraph/source binding. Unrelated conditions and all historical text remain.1969 is still unresolved.'
 representations=jl(JOB/'representation-packets.jsonl');assert len(representations)==3
 for r in representations:
  carrier={'package':r['package'].lower(),'record_type':'complete-effective-literary-representation','source':{'path':rel(JOB/'representation-packets.jsonl'),'sha256':sha(JOB/'representation-packets.jsonl'),'record_1_based':representations.index(r)+1},'current_effective_representation':copy.deepcopy(r),'disposition':'Current package-bounded full representation with exact original-P and effective successor priority; historical parts remain explicitly labelled within the record, not active competing assertions. No inferred direct-use owner or acceptance.','no_record_association_inferred':True}
  carriers.append(carrier)
 savejl(mat/'places-package-condition-carriers.jsonl',carriers)
 for name in ('exact-operation-and-copy-map.jsonl','current-record-packets.jsonl','full-table-selected-records.jsonl','representation-packets.jsonl','legacy-successor-and-prose-selectors.jsonl','materials-usage-prose-current-packets.jsonl','current-source-bindings-and-limits.json','0078-owner-chain-interface.json','necessary-payload-path-map.jsonl','direct-payload-and-lock-verification.json','direct-historical-input-lock-verification.json'):
  shutil.copyfile(JOB/name,mat/('places-local-'+name))
 bindings=js(JOB/'current-source-bindings-and-limits.json');assert len(bindings['full_P_binding_records'])==5
 fifth=next(r for r in bindings['full_P_binding_records'] if r['decision']['anchor']=='SU-001969-P0003')
 slot=fifth['current_slot_after'];assert slot['full_phrase_english'] is None and slot['clean_sentence_use'] is False and fifth['current_source']['patch_ids']==[]
 for prefix in ('nomenclature','termbase','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 for name in ('additional-current-use-projections.jsonl','source-association-index.jsonl','conditional-forms-and-local-limits.jsonl'):
  assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 save(OUT/'input-locks.json',{'locks':[prev,joblock,jobinput],'script_sha256':sha(Path(__file__))})
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'exact_P_operations':30,'full_aggregate_current_records_changed':7,'embedded_and_direct_packets':12,'materials_full_prose_records_updated':2,'materials_exact_prose_overlays':6,'full_current_representations':3,'four_new_P_source_proposals':bindings['new_English_proposals_not_old_A_approval'],'fifth_slot_unresolved':True,'all_naming_and_M2_M3_subject_inputs_byte_unchanged':True,'all_old_raw_aggregate_bytes_unchanged':True,'no_guard_claimed_or_cross_call_reuse':True});files_lock(OUT)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json')}),flush=True)
 # Installable exact-byte archive extension, deduplicated by original path+hash.
 previous=WORK/'evidence-archive-v12/installation-root'/TARGET/'archive-index-v11.json';assert sha(previous)=='1B8516E6BAE9253C464C1387796B836EF6A550CDEE82D44EDF123A6CDB42AF5E'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(original,p,h,role):
  assert sha(p)==h
  if (original,h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v12'/original;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':original,'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((original,h));added.append(r)
 missing=jl(JOB/'necessary-payload-path-map.jsonl');assert len(missing)==46
 for r in missing:
  assert sha(ROOT/r['original_path'])==r['sha256'];add(r['original_path'],ROOT/r['payload_path'],r['sha256'],'Exact original-P named missing literary/owner-chain component; original bytes and author preserved')
 direct_added=len(added)
 add(rel(JOB/'output-locks.json'),JOB/'output-locks.json',JLOCK,'Frozen mechanical path-map handoff, not literary author')
 for r in joblock['files']:
  if '/payloads/' not in r['path']:add(r['path'],ROOT/r['path'],r['sha256'],'Exact mechanical path-map packet with full original literary payloads and explicit limits; no literary signature')
 for r in jobinput['files']:
  if r['path'].startswith('build/native-construction/m3-p-places-materials-20261013/'):
   add(r['path'],ROOT/r['path'],r['sha256'],'Original places P exact bounded repair/owner archive requirement input')
 assert all((r['original_path'],r['sha256']) in known for r in missing)
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['places_local_bounded_restoration']={'all46_exact_required_original_paths_reachable':True,'newly_added_required_files':direct_added,'helper_lock_sha256':JLOCK,'scope':'Only original-P named46 required payloads and exact frozen preparation/P packets.3 unavailable historical code/table versions remain explicitly unavailable in the direct-historical verification; current files are not substituted and no new literary research gate is invented.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v12.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'all46_required_paths_reachable':True,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'archive_lock':sha(AR/'output-locks.json'),'index_sha256':sha(ap),'new_required_files':direct_added}),flush=True)
 # These three packages have no table/subject/manifest change. Preserve the old
 # manifest bytes and assert subjects using the real standard pure algorithms.
 # No new M2 guard or cross-call reuse claim is made.
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 codehash=sha(ROOT/'scripts/novel_pipeline.py')
 tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};owners={r['item_id']:r for r in tables['items']};tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 rowby={x['source_key_sha256']:rows[n] for n,x in enumerate(index)};reports=[]
 # WANGLIN's separately arriving five-alias original-P return changes its
 # subject, so do not issue an obsolete same-subject standard successor here.
 for package in ('0078','MATERIALS','MEASURES'):
  batch='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+batch+'.final-20261013'
  src=WORK/('standard-package-materials-archive-v9' if package=='MATERIALS' else 'standard-packages-names-places-v8')/'installation-root'
  oldp=src/(base+'.producer.json');doc=js(oldp);old=copy.deepcopy(doc);assert 'producer_confirmation' not in doc
  folder=STD/'installation-root'/base;shutil.copytree(src/base,folder)
  uses=jl(folder/'actual-use-current.jsonl');changed=0
  for r in uses:
   key=r['association']['source_key_sha256']
   if key in {p['source_key_sha256'] for p in sourcepackets}:
    original=next(p for p in sourcepackets if p['source_key_sha256']==key);assert r['current_projection']==original['full_current_record']
    r['current_projection']=copy.deepcopy(rowby[key]);changed+=1
  savejl(folder/'actual-use-current.jsonl',uses)
  localcarriers=[r for r in carriers if r['package']==package.lower()];savejl(folder/'complete-package-condition-carriers.jsonl',localcarriers)
  localrep=[r for r in representations if r['package']==package];savejl(folder/'current-effective-representations.jsonl',localrep)
  localops=[r for r in jl(JOB/'exact-operation-and-copy-map.jsonl') if r['locked_P_operation']['package']==package];savejl(folder/'exact-current-operation-copy-map.jsonl',localops)
  savejl(folder/'current-legacy-prose-priority.jsonl',[r for r in legacy if r['package']==package])
  if package in ('MEASURES','WANGLIN'):shutil.copyfile(JOB/'current-source-bindings-and-limits.json',folder/'current-source-bindings-and-limits.json')
  if package=='0078':shutil.copyfile(JOB/'0078-owner-chain-interface.json',folder/'complete-owner-chain-interface.json')
  ids=[]
  for r in doc['item_records']:
   i=r['item_id'];ids.append(i)
   assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
   assert r['item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
   if localrep:r['actual_uses']['current_effective_representation_asset']=base+'/current-effective-representations.jsonl'
   if package in ('MEASURES','WANGLIN'):
    r['actual_uses']['current_source_rebinding_asset']=base+'/current-source-bindings-and-limits.json'
    if package=='MEASURES':r['actual_uses']['current_source_bindings']=[x for x in bindings['full_P_binding_records'] if x['decision']['item']==i]
   if package=='0078':r['actual_uses']['complete_owner_chain_interface_asset']=base+'/complete-owner-chain-interface.json'
   # All substantive old naming/current fields untouched; additions only bind
   # actual complete current-use assets, not just an archive-only sidecar.
   probe=copy.deepcopy(r)
   for key in ('current_effective_representation_asset','current_source_rebinding_asset','current_source_bindings','complete_owner_chain_interface_asset'):probe['actual_uses'].pop(key,None)
   assert probe==next(x for x in old['item_records'] if x['item_id']==i)
  assert np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)==doc['subject_sha256']
  assert sha(folder/'input-manifest.json')==old['input_manifest']['file_sha256'] and np.canonical_payload_sha256(js(folder/'input-manifest.json'))==doc['input_manifest_sha256']
  doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v12.json','candidate_local_path':rel(ap),'sha256':sha(ap),'outcome':'Exact original-P named current repairs and46 bounded literary/owner dependencies are reachable. Historical author/bytes/limits remain; this is not final P or installation.'}
  doc['current_use_and_archive_only_successor']={'mechanical_task_id':TASK,'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'helper_output_lock_sha256':JLOCK,'all_naming_subjects_and_M2_manifest_unchanged':True,'actual_current_records_changed':changed,'no_new_M2_guard_or_cross_call_reuse_claimed':True,'exact_P_operation_count':len(localops),'current_representation_is_explicitly_bound_in_item_actual_uses':bool(localrep),'source_rebinding_is_new_P_not_old_A':package in ('MEASURES','WANGLIN'),'raw_source_and_before_history_preserved':True}
  pnew=STD/'installation-root'/(base+'.producer.json');save(pnew,doc);pkg=STD/(batch+'.output-locks.json');save(pkg,{'status':'unsigned same-P exact current-use/archive successor','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
  report={'batch_id':batch,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(pkg),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'member_count':len(ids),'current_records_changed':changed};reports.append(report);print(json.dumps(report),flush=True)
 assert sha(ROOT/'scripts/novel_pipeline.py')==codehash
 verify(JOB/'output-locks.json',JLOCK);verify(PRE/'output-locks.json',prev['sha256'])
 save(STD/'qa.json',{'packages':reports,'all_three_subjects_and_input_manifest_bytes_unchanged':True,'candidate_output_lock_sha256':sha(OUT/'output-locks.json'),'archive_index_sha256':sha(ap),'pipeline_code_sha256':codehash,'no_new_M2_guard_or_cross_call_cache_claimed':True,'WANGLIN_standard_deferred_for_actual_P_five_alias_subject_successor':True,'script_sha256':sha(Path(__file__))});files_lock(STD)
 print(json.dumps({'standard_output_lock':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
