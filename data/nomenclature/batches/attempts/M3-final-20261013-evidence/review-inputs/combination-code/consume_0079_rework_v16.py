"""Actual-A/true-original-P exact 0079 return, with no historical overwrite."""
import argparse,copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
P=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/0079-adjudication-rework-20261013';PL='3960BF77C8C0609EEEED9BDBE5FEA895E96088CA1371E9EBF70530526DEC30F5'
PRE=WORK/'all-scopes-v15';OUT=WORK/'all-scopes-v16';AR=WORK/'evidence-archive-v19';STD=WORK/'standard-package-0079-rework-v19'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';BATCH='M3-N2N4-20261011-0079';BASE='data/nomenclature/batches/attempts/'+BATCH+'.rework-01-20261013'
OLDP=ROOT/('data/nomenclature/batches/attempts/'+BATCH+'.final-20261013.producer.json');PH='DC8C89035D48C4DE1107E95B412A09E0D01758DA34336B263D5B91BA1EADB557'

def prepare():
 assert not OUT.exists() and not AR.exists();assert sha(OLDP)==PH
 locks=[verify(PRE/'output-locks.json','8C1136EF65AA8366A1B4F695CE5C03FE5803DE6D7FB38659ED1709C69E7BDC3A'),verify(P/'output-locks.json',PL),verify(P/'input-locks.json',sha(P/'input-locks.json'))]
 old=js(OLDP);doc=copy.deepcopy(old);successors=jl(P/'current-record-successors.jsonl');assert len(successors)==14;assert len({r['source_key_sha256'] for r in successors})==14
 inherit=js(P/'inheritance.json');assert len(inherit['item_dispositions'])==94;assert sum(r['disposition']=='accept' for r in inherit['item_dispositions']) in (0,79)
 assets={Path(r['formal_target_path']).name:ROOT/r['candidate_local_path'] for r in old['attachments']}
 current=jl(assets['actual-use-current.jsonl']);originalcurrent=copy.deepcopy(current);assert len(current)==12122
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 mat=dest/'materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');raw=(mat/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines();idxchanges=[]
 for d in successors:
  n=d['attachment_line_1_based']-1;before=d['before'];after=d['after'];assert current[n]==before;assert before['association']['source_key_sha256']==after['association']['source_key_sha256']==d['source_key_sha256']
  assert before['raw_source']==after['raw_source'];a=before['association']['aggregate_line_1_based']-1;assert rows[a]==before['current_projection'];assert index[a]['source_key_sha256']==d['source_key_sha256'];assert sha_bytes(raw[a])==index[a]['raw_record_sha256']
  for key in ('source_key_sha256','source_tuple','raw_record_sha256','aggregate_line_1_based'):assert before['association'][key]==after['association'][key]
  current[n]=copy.deepcopy(after);rows[a]=copy.deepcopy(after['current_projection'])
  for k,v in after['association'].items():
   if before['association'].get(k)!=v:
    assert index[a].get(k)==before['association'].get(k);idxchanges.append({'source_key_sha256':d['source_key_sha256'],'field':k,'before':copy.deepcopy(index[a].get(k)),'after':copy.deepcopy(v)});index[a][k]=copy.deepcopy(v)
 assert sum(a!=b for a,b in zip(current,originalcurrent))==14
 for d in jl(P/'n2-correspondence-delta.jsonl'):
  # The field view is only an equality check of the whole-record replacement.
  r=next(x for x in successors if x['source_key_sha256']==d['source_key_sha256']);path=d.get('json_pointer',d.get('pointer'));o,k=pointer(r['after'],path);assert o[k]==d['after']
 savejl(mat/'current-use-payloads.jsonl',rows);savejl(mat/'source-association-index.jsonl',index)
 owner=jl(P/'owner-field-delta.jsonl');assert len(owner)==1;d=owner[0];cols,terms=load_table(dest/'termbase/terms.tsv');term=next(r for r in terms if r['term_id']==d['owner_key']['term_id']);assert term[d['field']]==d['before'];term[d['field']]=d['after'];write_tsv(dest/'termbase/terms.tsv',cols,terms)
 o,k=pointer(doc,d['json_pointer']);assert o[k]==d['before'];o[k]=d['after']
 # The shared names/places handoff list never owned 0079. Keep that list exact;
 # publish the real 0079 owner mirror in its own current carrier and standard P.
 save(mat/'0079-current-owner-return.json',{'item_id':'NOM-000029','current_owner_row':copy.deepcopy(term),'exact_original_P_operation':copy.deepcopy(d)})
 for name in ('current-record-successors.jsonl','current-source-bindings.json','inheritance.json','n2-correspondence-delta.jsonl','owner-field-delta.jsonl','source-reading.json','producer-rework.md'):shutil.copyfile(P/name,mat/('0079-rework-'+name))
 reserved=[];previousreserved=[]
 for path in PRE.glob('receipt-id-reservations*.tsv'):previousreserved+=tsv(path)
 for number,role,suffix in [(6104,'producer','.producer.json'),(6105,'counter-reviewer','-counter/counter-review.json'),(6106,'adjudicator','-adjudication/adjudication.json')]:
  rid=f'RCP-20261013-{number}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'));assert not any(r['reserved_receipt_id']==rid for r in previousreserved);reserved.append({'batch_id':BATCH,'role':role,'reserved_receipt_id':rid,'future_output_path':BASE+suffix,'reservation_only':'true'})
 write_tsv(OUT/'receipt-id-reservations-0079-rework-01.tsv',list(reserved[0]),reserved)
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changes=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changes.append({'item_id':i,'before':a,'after':b})
 assert [r['item_id'] for r in changes]==['NOM-000029']
 for prefix in ('nomenclature','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 # Retain original assets and signed P in the true archive; current new-attempt
 # assets are distinct files, while unchanged item records keep old references.
 draft=OUT/'prepared-standard-root'/BASE;draft.mkdir(parents=True)
 for name,path in assets.items():shutil.copyfile(path,draft/name)
 savejl(draft/'actual-use-current.jsonl',current)
 for name in ('current-record-successors.jsonl','current-source-bindings.json','inheritance.json','n2-correspondence-delta.jsonl','owner-field-delta.jsonl','source-reading.json','producer-rework.md','input-locks.json','output-locks.json'):shutil.copyfile(P/name,draft/('original-P-'+name))
 bindings=js(P/'current-source-bindings.json');assert len(bindings['bindings'])==10;by={r['item_id']:r for r in doc['item_records']};affected={r['item_id'] for r in inherit['item_dispositions'] if r['disposition']=='rework-required'};assert len(affected)==15
 for b in bindings['bindings']:
  r=by[b['item_id']];keys=r['actual_uses']['source_key_sha256s'];key=b['source_key_sha256'];assert (key in keys)==b['source_key_already_present']
  if not b['source_key_already_present']:keys.append(key)
  assert r['selected_rendering_id']==b['selected_rendering_id'];matches=[u for u in current if u['association']['source_key_sha256']==key];assert len(matches)==1 and b['item_id'] in matches[0]['association']['linked_item_ids']
 for i,r in by.items():
  h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert r['exact_current_projection']['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  if i=='NOM-000029':r['item_subject_sha256']=h
  else:assert h==r['item_subject_sha256']
  if i in affected:r['actual_uses']['current_use_asset']=BASE+'/actual-use-current.jsonl';r['actual_uses']['actual_A_required_current_successor_bindings']=BASE+'/original-P-current-source-bindings.json';r['effective_current_original_P_rework']={'producer_task_id':'/root/m3_p_species_artifacts','original_P_output_lock_sha256':PL,'actual_A_sha256':inherit['actual_A']['sha256'],'exact_rework_asset':BASE+'/original-P-producer-rework.md','scope':'Only F01-F03 exact after; inherited main, limits, M2 and real authorship unchanged. No new acceptance.'}
  else:assert r==next(x for x in old['item_records'] if x['item_id']==i)
 assert all(by[r['item_id']]['item_subject_sha256']==r['item_subject_sha256'] for r in inherit['item_dispositions'] if r['item_id']!='NOM-000029')
 for key in ('producer_task_id','producer_confirmation','same_P_standard_repair'):doc.pop(key,None)
 doc['candidate_state']='unsigned exact 0079 rework-01; original DC8/C/A remain closed historical evidence, not signatures on these bytes'
 doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':'/root/m3_p_species_artifacts','final_producer_confirmed':False}
 doc['reserved_receipts_only']=reserved;doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(by),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 doc['actual_prior_adjudication_inheritance']={'actual_A':inherit['actual_A'],'actual_C':inherit['actual_C'],'prior_P':inherit['prior_P'],'item_dispositions_asset':BASE+'/original-P-inheritance.json','79_unchanged_item_records_exact':True,'old_attempt_closed_rework_required':True,'no_old_identity_signs_this_new_attempt':True}
 doc['same_original_P_rework_materialization']={'mechanical_task_id':TASK,'original_P_lock_sha256':PL,'current_replacements':14,'N2_field_view_checks_not_second_operations':16,'complete_route_replacements':6,'current_target_bindings':10,'R06_same_existing_key_five_targets_one_emission':True,'owner_definition_fields':1,'changed_M3_subjects':changes,'all94_M2_and_main_REND_strategy_preserved':True,'new_objects_or_occurrences_or_standard_IDs':0,'guard_not_yet_run':True}
 save(OUT/'prepared-standard-root'/(BASE+'.producer.json'),doc)
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});save(OUT/'qa.json',{'changed_M3_items':changes,'current_replacements':14,'all_other_12108_current_records_exact':True,'source_index_field_changes':idxchanges,'all3355_M2_unchanged':True,'79_old_A_accepted_item_records_exact':True,'15_bounded_rework_item_records':'current asset binding, explicit target keys, original-P authority; only29 changes subject','reserved_receipts_only':reserved,'guard_not_yet_run':True});files_lock(OUT)
 previous=WORK/'evidence-archive-v18/installation-root'/TARGET/'archive-index-v17.json';assert sha(previous)=='ABD5BB7720A8042B21E12070C8A6FB168B707152DF57122938EEBED499C94F1B';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[];sourceonly=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v18'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact 0079 actual closed P/C/A, original-P rework packet and expressly locked direct BA/BJ/BF/BO/A components; no future signature','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   if r['path'] in ('build/manifests/paragraphs.jsonl','build/zh-critical.txt'):sourceonly.append(r);continue
   add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['0079_rework_bounded_archive']={'original_P_output_lock_sha256':PL,'actual_A':inherit['actual_A'],'source_version_locks_not_corpus_copies':sourceonly,'17_complete_paragraphs_archived_in_original_P_source_reading':True,'scope':'Only actual exact input/output closure named by original P; no recursive history requirement.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v18.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'source_version_only':sourceonly,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'changed_M3_subjects':changes,'prepared_subject':doc['subject_sha256']}),flush=True)

def standard():
 assert not STD.exists();cl=sha(OUT/'output-locks.json');al=sha(AR/'output-locks.json');verify(OUT/'output-locks.json',cl);verify(AR/'output-locks.json',al);verify(P/'output-locks.json',PL);assert sha(OLDP)==PH
 np,tables,owners,tb,sources=model(OUT/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 doc=js(OUT/'prepared-standard-root'/(BASE+'.producer.json'));old=js(OLDP);ids=sorted(r['item_id'] for r in doc['item_records']);formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};m2={}
 for r in doc['item_records']:
  i=r['item_id'];m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2[i]==r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal)
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',OLDP,Path(__file__)]
 before={rel(p):sha(p) for p in paths};reads=M3M2GuardReadSet();print('Running genuine fresh 0079 public M2 guard',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH);manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]};assert actual==np.canonical_payload_sha256(manifest)==old['input_manifest_sha256']
 oldassets=[]
 for a in old['attachments']:
  p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'];target=STD/'installation-root'/a['formal_target_path'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);oldassets.append({**a,'candidate_local_path':rel(target)})
 folder=STD/'installation-root'/BASE;shutil.copytree(OUT/'prepared-standard-root'/BASE,folder);assert js(folder/'input-manifest.json')==manifest
 archive=AR/'installation-root'/TARGET/'archive-index-v18.json';doc['input_manifest']={**old['input_manifest'],'formal_target_path':BASE+'/input-manifest.json'};doc['same_original_P_rework_materialization']['guard_not_yet_run']=False;doc['same_original_P_rework_materialization']['actual_fresh_guard_return']=actual
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v18.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Exact closed actualP/C/A and new original-P payload/direct literary closure, no signature transfer; candidate-local not installed.'}
 doc['attachments']=oldassets+[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=doc.keys();pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items());verify(OUT/'output-locks.json',cl);verify(P/'output-locks.json',PL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One genuine fresh public guard and exact same-call canonical assertion; no proof minted or cross-call reuse','actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all94_M2_subjects_equal_formal_and_prior_P':True,'candidate_output_lock_sha256':cl,'script_sha256':sha(Path(__file__))})
 pkg=STD/(BATCH+'.rework-01.output-locks.json');save(pkg,{'status':'unsigned exact original-P rework confirmation candidate','files':[{'path':r['candidate_local_path'],'sha256':r['sha256'],'bytes':r['bytes']} for r in doc['attachments']]+[{'path':rel(pnew),'sha256':sha(pnew),'bytes':pnew.stat().st_size}]})
 report={'producer_path':rel(pnew),'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'package_lock_sha256':sha(pkg),'candidate_lock_sha256':cl,'archive_lock_sha256':al,'archive_index_sha256':sha(archive),'current_replacements':14,'current_records':12122,'79_accepted_item_records_exact':True,'producer_confirmed':False,'full_acceptance_QA_not_claimed':True};save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')}),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('prepare','standard'));a=p.parse_args();prepare() if a.mode=='prepare' else standard()
