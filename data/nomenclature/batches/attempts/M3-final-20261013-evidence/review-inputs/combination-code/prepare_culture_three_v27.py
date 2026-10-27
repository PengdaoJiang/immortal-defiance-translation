"""Prepare one combined known-change return for the three culture-P scopes."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra';AUTHOR='/root/m3_p_culture_techniques'
CAND=W/'all-scopes-v26';CL='2EC2F2EBA3B008853164C7563CCEBDF810C5030F363366CF3845CA80203A68E6';OUT=W/'prepared-culture-three-v27';AR=W/'evidence-archive-v31';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OLDHASH={'CULTURE':'123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C','ALLUSIONS':'67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599','TECHNIQUES':'51EEEA60290C2F1CEB057847EC2943C5759D31854241E7F35488A46B9823182C'}
TECH=W/'standard-package-techniques-rework-v23/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.rework-01-20261015.producer.json';TH='7BBDA4E9EC6559333289B51463B9E37320AFD79FFB84EEB27AE4E220FE0F9A40'

def main():
 assert not OUT.exists() and not AR.exists();verify(CAND/'output-locks.json',CL);assert sha(TECH)==TH
 oldpaths={n:ROOT/('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+n+'.final-20261013.producer.json') for n in OLDHASH}
 for n,p in oldpaths.items():assert sha(p)==OLDHASH[n]
 olds={n:js(p) for n,p in oldpaths.items()};np,tables,owners,tb,sources=model(CAND/'candidate-root');mat=CAND/'candidate-root/materialization';selections={r['item_id']:r for r in tsv(CAND/'candidate-root/nomenclature/english-main-selections.tsv')};curr=jl(mat/'current-use-payloads.jsonl');assoc=jl(mat/'source-association-index.jsonl');currentby={a['source_key_sha256']:r for a,r in zip(assoc,curr)}
 previous=W/'evidence-archive-v30/installation-root'/TARGET/'archive-index-v29.json';assert sha(previous)=='392EE12A45396F0E9DAABA1CE5CAE622E39C0D06B2BAA4FB16DA14F67AFE0B66';archiveidx=js(previous);known={(r['original_path'],r['sha256']) for r in archiveidx['files']};added=[];direct=[]
 # These are the actual signed P's direct interpretation/binding attachments, not a recursive history sweep.
 for n,doc in olds.items():
  for r in doc['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
   p=ROOT/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'];direct.append({'batch':n,**r})
   if (r['path'],r['sha256']) in known:continue
   dst=AR/'installation-root'/TARGET/'original-files-v30'/r['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);entry={'original_path':r['path'],'sha256':r['sha256'],'bytes':r['bytes'],'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Actual predecessor P directly signed confirmation, complete lineage interpretation or exact current-use/reading binding; original responsibility retained','installed':False};archiveidx['files'].append(entry);known.add((r['path'],r['sha256']));added.append(entry)
 for r in archiveidx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 archiveidx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};archiveidx['current_addition_scope']='Only the three actual old P documents explicitly named direct interpretation/confirmation assets; no new literary judgment or expanded historical review.';archive=AR/'installation-root'/TARGET/'archive-index-v30.json';save(archive,archiveidx);save(AR/'qa.json',{'exact_direct_P_references':direct,'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 sourcesops=jl(mat/'eight-source-coordinated-field-operations.jsonl');hauops=jl(mat/'hau-twelve-original-P-ENPR-operations.jsonl');allusionsops=jl(mat/'allusions-exact-original-P-ENPR-and-strategy-operations.jsonl');cultureops=jl(mat/'culture-exact-original-P-field-operations.jsonl');all_expected={o['item_id'] for o in hauops+allusionsops+cultureops}|{c['item_id'] for o in sourcesops for c in o['actual_ENPR_consumers']}|{'NOM-001361'}
 knownreservations=[]
 for p in CAND.glob('receipt-id-reservations*.tsv'):knownreservations+=tsv(p)
 reports=[];reservations=[]
 for n,start in [('CULTURE',6128),('ALLUSIONS',6131),('TECHNIQUES',None)]:
  original=olds[n];seed=js(TECH) if n=='TECHNIQUES' else original;doc=copy.deepcopy(seed);oldby={r['item_id']:r for r in original['item_records']};ids=sorted(oldby);batch=original['batch_id'];base='data/nomenclature/batches/attempts/'+batch+'.rework-01-20261015';folder=OUT/'installation-root'/base;folder.mkdir(parents=True);assets={}
  for a in seed['attachments']:
   src=ROOT/a['candidate_local_path'];assert sha(src)==a['sha256'];dst=OUT/'installation-root'/a['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assets[a['formal_target_path']]={**a,'candidate_local_path':rel(dst)}
  def asset(name,obj=None,rows=None,source=None):
   p=folder/name
   if source is not None:shutil.copyfile(source,p)
   elif rows is not None:savejl(p,rows)
   else:save(p,obj)
   formal=p.relative_to(OUT/'installation-root').as_posix();assets[formal]={'formal_target_path':formal,'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size};return formal
  scope_sources=[o for o in sourcesops if any(c['item_id'] in oldby for c in o['actual_ENPR_consumers'])];asset('exact-eight-source-metadata-and-original-P-authority.jsonl',rows=scope_sources);asset('eight-source-original-P-coordination.md',source=mat/'eight-source-original-P-coordination.md')
  relevant_hau=[o for o in hauops if o['item_id'] in oldby]
  if relevant_hau:
   asset('HAU-exact-ENPR-operations.jsonl',rows=relevant_hau);asset('HAU-exact-shared-source-operations.json',source=mat/'hau-shared-source-operations.json');asset('HAU-full-original-P-requests-and-interface.json',source=mat/'hau-exact-source-requests-and-interface.json')
  if n=='CULTURE':
   for f in ['culture-exact-original-P-field-operations.jsonl','culture-420-current-use-operations.jsonl','culture-420-current-construction.json','culture-Toh19-source-allocation.json','culture-original-P-owner-and-use-fields.md','culture-original-P-evidence-successor.md']:asset(f,source=mat/f)
  elif n=='ALLUSIONS':asset('allusions-exact-original-P-ENPR-and-strategy-operations.jsonl',source=mat/'allusions-exact-original-P-ENPR-and-strategy-operations.jsonl')
  else:asset('TECH785-exact-original-P-notes-operations.jsonl',source=mat/'TECH785-exact-original-P-notes-operations.jsonl')
  # Fully preserve all prior source wrappers; only the named current projections may differ.
  ua=next(a for a in reversed(seed['attachments']) if a['formal_target_path'].endswith('/actual-use-current.jsonl'));uses=jl(ROOT/ua['candidate_local_path']);updated=copy.deepcopy(uses);use_changes=[]
  for j,u in enumerate(updated):
   key=u['association']['source_key_sha256'];now=currentby[key]
   if now!=u['current_projection']:
    assert n=='CULTURE' and key in ('5014037F85D6ACA9895858C7C6D07D344AC8778772AA00EDD46A1B4752E64BAC','F9FE172C763CAFE435B0C3BF0E4056C058A916CB4B5D68C9F930659F4A23D0A0');u['current_projection']=copy.deepcopy(now);use_changes.append({'source_key_sha256':key,'package_line_1_based':j+1})
  if n=='CULTURE':assert len(use_changes)==2;asset('actual-use-current.jsonl',rows=updated)
  else:assert not use_changes
  if start is not None:
   rr=[]
   for k,role,suffix in [(0,'producer','.producer.json'),(1,'counter-reviewer','-counter/counter-review.json'),(2,'adjudicator','-adjudication/adjudication.json')]:
    num=start+k;rid=f'RCP-20261015-{num}';assert not any(x['reserved_receipt_id'].endswith('-'+str(num)) for x in knownreservations+reservations);assert not any(x['receipt_id']==rid for x in tsv(ROOT/'data/governance/task-receipts.tsv'));r={'batch_id':batch,'role':role,'reserved_receipt_id':rid,'future_output_path':base+suffix,'reservation_only':'true'};rr.append(r);reservations.append(r)
   doc['reserved_receipts_only']=rr
  changed=[];same=0;changed_records=[]
  for r in doc['item_records']:
   i=r['item_id'];before=copy.deepcopy(r);x=r['exact_current_projection'];assert x['item']==owners[i];assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
   x['rendering_candidates']=[v for v in tables['rendering-candidates'] if v['item_id']==i];x['name_analysis']=[v for v in tables['name-analysis'] if v['item_id']==i];x['english_precedents']=[v for v in tables['english-precedents'] if v['item_id']==i];x['promotion']=np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
   required={v['source_id'] for v in x['english_precedents'] if v['source_id']};order=[v['source_id'] for v in x['linked_sources'] if v['source_id'] in required];order+=sorted(required-set(order));x['linked_sources']=[copy.deepcopy(sources[s]) for s in order]
   if n=='CULTURE' and i=='NOM-000420':
    assert x['selection']['english_main']=="the opening of Heaven's Way";x['selection']['english_main']=selections[i]['english_main'];r['n4_system_review']['canonical_rendering']=selections[i]['english_main'];r['actual_uses']['current_use_asset']=base+'/actual-use-current.jsonl';r['actual_uses']['conditional_carrier']=base+'/culture-420-current-construction.json';r['actual_uses']['current_condition_successor_source_keys']=js(mat/'culture-420-current-construction.json')['source_key_sha256s'];r['actual_uses']['current_condition_successor_asset']=base+'/culture-420-current-construction.json'
   h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);r['item_subject_sha256']=h
   if h!=oldby[i]['item_subject_sha256']:changed.append({'item_id':i,'before':oldby[i]['item_subject_sha256'],'after':h})
   if r!=before:r['exact_original_P_current_return']={'producer_task_id':AUTHOR,'current_change_bundle':base,'unmodified_valid_A_substance_directly_inherited':True,'new_metadata_not_old_signature':True}
   if r==oldby[i]:same+=1
   else:changed_records.append(i)
  assert {r['item_id'] for r in changed}==all_expected&set(oldby),(n,[r['item_id'] for r in changed],sorted(all_expected&set(oldby)))
  expected_recordchanges={r['item_id'] for r in changed}|({'NOM-001557','NOM-001667'} if n=='TECHNIQUES' else set());assert set(changed_records)==expected_recordchanges
  if n!='TECHNIQUES':
   ap=ROOT/(str(oldpaths[n].relative_to(ROOT))[:-len('.producer.json')]+'-adjudication/adjudication.json');ad=js(ap);inherit={'actual_prior_P_path':rel(oldpaths[n]),'actual_prior_P_sha256':OLDHASH[n],'actual_A_path':rel(ap),'actual_A_sha256':sha(ap),'actual_A_disposition':ad['disposition'],'full_item_dispositions':ad['item_adjudications'],'unchanged_valid_substance_and_limits_directly_inherited':True,'new_fields_not_falsely_attributed_to_old_A':True,'old_chain_not_signature_for_current_bytes':True};asset('actual-A-inheritance.json',inherit);doc['actual_prior_adjudication_inheritance']={k:v for k,v in inherit.items() if k!='full_item_dispositions'};doc['actual_prior_adjudication_inheritance']['full_item_dispositions_asset']=base+'/actual-A-inheritance.json'
  oldmanifest=next(a for a in reversed(seed['attachments']) if a['formal_target_path'].endswith('/input-manifest.json'));asset('input-manifest.json',source=ROOT/oldmanifest['candidate_local_path']);doc['input_manifest']={**doc['input_manifest'],'formal_target_path':base+'/input-manifest.json'}
  for k in ('producer_task_id','producer_confirmation','actual_producer_confirmation','role','status'):doc.pop(k,None)
  historical=doc.setdefault('historical_predecessor_delivery_metadata_not_current_signature',{})
  for k in ('safe_representation_successor','current_use_only_successor','bounded_literary_archive_successor','current_original_P_rework_materialization'):
   if k in doc:historical[k]=doc.pop(k)
  doc['candidate_state']='unsigned exact same-original-P combined known-change preparation; no new guard, signature or acceptance';doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':AUTHOR,'final_producer_confirmed':False};doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v30.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Exact current original-P return, bounded actual inherited closed chain and directly signed predecessor interpretation/conditions retained. Candidate-local only, not installed or accepted.'};doc['current_original_P_rework_materialization']={'candidate_root_version':'all-scopes-v26','candidate_output_lock_sha256':CL,'guard_not_yet_run':True,'changed_M3_items':changed,'changed_item_records':changed_records,'unchanged_item_records_literal':same,'same_original_P_combined_known_changes':True,'current_use_changes_relative_preparation_seed':use_changes,'no_whole_package_re_adjudication_required_for_directory_or_metadata_alone':True};doc['signature_boundary']={'actual_old_P_path':rel(oldpaths[n]),'actual_old_P_sha256':OLDHASH[n],'actual_old_confirmation_preserved_only_in_predecessor':True,'unsigned_new_current_bytes':True,'same_original_P_must_confirm_exact_future_standard':True}
  doc['attachments']=list(assets.values());pnew=OUT/'installation-root'/(base+'.producer.json');save(pnew,doc);reports.append({'batch':n,'batch_id':batch,'base':base,'member_count':len(ids),'prepared_producer_path':rel(pnew),'prepared_producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'actual_old_P_path':rel(oldpaths[n]),'actual_old_P_sha256':OLDHASH[n],'changed_M3_items':changed,'changed_item_records':changed_records,'unchanged_item_records_literal':same,'current_use_changed_records':use_changes,'current_use_record_count':len(updated),'reserved_receipts_only':doc['reserved_receipts_only']})
 assert sum(r['member_count'] for r in reports)==825;write_tsv(OUT/'receipt-id-reservations-culture-allusions-rework.tsv',list(reservations[0]),reservations);save(OUT/'qa.json',{'packages':reports,'candidate_output_lock_sha256':CL,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_path':rel(archive),'archive_index_sha256':sha(archive),'all825_M2_prior_P_unchanged':True,'guard_not_yet_run':True,'exact_source_changes_are_not_whole_package_literary_reopening':True});save(OUT/'input-locks.json',{'candidate_root_lock':CL,'actual_old_Ps':{rel(p):OLDHASH[n] for n,p in oldpaths.items()},'TECH_unsigned_predecessor':{'path':rel(TECH),'sha256':TH},'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'prepared_output_lock_sha256':sha(OUT/'output-locks.json'),'archive_output_lock_sha256':sha(AR/'output-locks.json'),'packages':[{k:r[k] for k in ('batch','member_count','prepared_producer_sha256','subject_sha256','unchanged_item_records_literal')} for r in reports]}),flush=True)

if __name__=='__main__':main()
