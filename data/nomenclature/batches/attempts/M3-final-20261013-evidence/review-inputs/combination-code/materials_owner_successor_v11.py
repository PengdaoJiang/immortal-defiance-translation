"""Exact original-P MATERIALS owner return; no literary inference or formal write."""
import argparse,copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
P=ROOT/'build/native-construction/m3-p-places-materials-20261013/material-owner-return-20261013'
PL='811DEBA49FA5FAD4A34D3D0DE86F5AD04C28C09074B44AA65E4BAA7A5FD813D1'
PRE=WORK/'all-scopes-v10';OUT=WORK/'all-scopes-v11';AR=WORK/'evidence-archive-v14';STD=WORK/'standard-package-materials-v15'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
BATCH='M3-N2N4-20261011-MATERIALS';BASE='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013'

def model(dest):
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS}
 owners={r['item_id']:r for r in tables['items']};tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS}
 sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 return np,tables,owners,tb,sources

def prepare():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','4B84C790A6405969F5E0A1F22EC1CEDF7D3011C6B5665714FA02501D51446FF8'),verify(P/'output-locks.json',PL),verify(P/'input-locks.json','AA6898C5CAB117D6BAC711F960F00D134DF576E4540058682F9F9E611F737106')]
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.glob('*.tsv'):shutil.copyfile(p,OUT/p.name)
 shutil.copyfile(PRE/'successor-id-allocation.jsonl',OUT/'successor-id-allocation.jsonl')
 edits=jl(P/'exact-owner-delta.jsonl');assert len(edits)==12
 cols,rows=load_table(dest/'termbase/terms.tsv');byterm={r['term_id']:r for r in rows}
 for d in edits:
  original=js(ROOT/d['carrier']['path']);assert sha(ROOT/d['carrier']['path'])==d['carrier']['sha256']
  o,k=pointer(original,d['pointer']);assert o[k]==d['before']
  row=byterm[d['owner_id']];assert row['en_preferred']==d['before'];row['en_preferred']=d['after']
 write_tsv(dest/'termbase/terms.tsv',cols,rows)
 mat=dest/'materialization';handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');hby={r['item_id']:r for r in handoffs}
 for d in edits:
  h=hby[d['item_id']];h.setdefault('current_original_P_operations',[]).append(copy.deepcopy(d));h['current_owner_row']=copy.deepcopy(byterm[d['owner_id']])
  h['current_carrier_authority']='Exact original places P owner return; old main/choice/conditions/Chinese and raw source remain. No new signature or acceptance.'
 savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs)
 shutil.copyfile(P/'exact-owner-delta.jsonl',mat/'materials-owner-return-deltas.jsonl');shutil.copyfile(P/'retained-controls.json',mat/'materials-owner-return-controls.json')
 np,tables,owners,tb,sources=model(dest);_,ptables,_,ptb,_=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=ptables)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=ptables,research_source_metadata=sources,termbase_tables=ptb)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changed.append({'item_id':i,'before':a,'after':b})
 assert {r['item_id'] for r in changed}=={r['item_id'] for r in edits}
 for r in js(P/'retained-controls.json'):assert byterm[owners[r['item_id']]['canonical_owner_id']]['en_preferred']==r['owner']
 excluded={'materialization/exact-scope-P-handoffs.jsonl','termbase/terms.tsv','materialization/materials-owner-return-deltas.jsonl','materialization/materials-owner-return-controls.json'}
 for p in dest.rglob('*'):
  if p.is_file() and p.relative_to(dest).as_posix() not in excluded:assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'exact_owner_fields':12,'changed_M3_items':changed,'all3355_M2_subjects_unchanged':True,'raw_and_all_current_use_and_37_relations_and_6_prose_operations_byte_unchanged':True,'retained_legal_controls':4,'all_other_candidate_fields_unchanged':True,'no_guard_or_acceptance_claimed':True})
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});files_lock(OUT)
 previous=WORK/'evidence-archive-v13/installation-root'/TARGET/'archive-index-v12.json';assert sha(previous)=='F9A20889E5AC5C9BDA79D4F7D006EF3D605F8909F9A39D3B81043A70A75F1792'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v13'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original-P MATERIALS12 owner return and its expressly locked effective dependencies; old authorship/conditions preserved','installed':False}
  idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   if not r['path'].startswith(rel(WORK)+'/'):add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['materials_owner_return']={'P_output_lock_sha256':PL,'added_files':len(added),'scope':'Exact12 owner fields and named effective inputs; previously restored46 dependencies and complete BG current representation remain reachable. No recursive historical completeness claim.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v13.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'changed_items':changed}),flush=True)

def standard():
 assert not STD.exists()
 cl=sha(OUT/'output-locks.json');al=sha(AR/'output-locks.json');verify(OUT/'output-locks.json',cl);verify(AR/'output-locks.json',al);verify(P/'output-locks.json',PL)
 np,tables,owners,tb,sources=model(OUT/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 src=WORK/'standard-packages-places-local-v14/installation-root';oldp=src/(BASE+'.producer.json');old=js(oldp);doc=copy.deepcopy(old)
 assert sha(oldp)=='3F09B93AD561AAF16EE96371D5690F3CEB5F15BFF992A1B1E5F344CFDC606AD6' and 'producer_confirmation' not in doc
 ids=sorted(r['item_id'] for r in doc['item_records']);by={r['item_id']:r for r in doc['item_records']}
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};formalowners={r['item_id']:r for r in formal['items']};m2={}
 for i in ids:
  m2[i]=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
  assert m2[i]==by[i]['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=formalowners,tables=formal)
 lockpaths=[ROOT/'scripts'/n for n in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]
 lockpaths += [np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json',oldp,Path(__file__)]
 before={rel(p):sha(p) for p in lockpaths if p.is_file()}
 print('Running genuine public M2 guard for MATERIALS; no reused proof or cache',flush=True)
 reads=M3M2GuardReadSet()
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(BATCH,ids,item_owners=owners,tables=tables)
 observed=reads.freeze();snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
 manifest={'schema_version':1,'stage':'M3','batch_id':BATCH,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]}
 assert actual==np.canonical_payload_sha256(manifest)==old['input_manifest_sha256']
 assert all(sha(ROOT/p)==h for p,h in before.items())
 folder=STD/'installation-root'/BASE;shutil.copytree(src/BASE,folder)
 assert js(folder/'input-manifest.json')==manifest
 mat=OUT/'candidate-root/materialization';handoffs=[r for r in jl(mat/'exact-scope-P-handoffs.jsonl') if r['package']=='materials']
 savejl(folder/'exact-P-scope-handoffs.jsonl',handoffs)
 savejl(folder/'current-original-P-operations.jsonl',[{'item_id':h['item_id'],'operations':h.get('current_original_P_operations',[]),'scope_clarification':h.get('current_scope_clarification'),'effective_priority':h.get('current_effective_priority')} for h in handoffs if h.get('current_original_P_operations') or h.get('current_scope_clarification')])
 for name in ('producer.md','exact-owner-delta.jsonl','retained-controls.json','input-locks.json','output-locks.json'):shutil.copyfile(P/name,folder/('original-P-owner-return-'+name))
 edits=jl(P/'exact-owner-delta.jsonl');changed=[]
 for d in edits:
  o,k=pointer(doc,d['pointer']);assert o[k]==d['before'];o[k]=d['after']
 for r in doc['item_records']:
  i=r['item_id'];previous=next(x for x in old['item_records'] if x['item_id']==i)
  assert r['exact_current_projection']['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
  h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if i in {d['item_id'] for d in edits}:
   assert h!=previous['item_subject_sha256'];r['item_subject_sha256']=h
   r['effective_owner_return']={'original_producer_task_id':'/root/m3_p_places_materials','original_P_output_lock_sha256':PL,'exact_owner_field_asset':BASE+'/original-P-owner-return-exact-owner-delta.jsonl','scope':'Existing AC/AN/A choice and full current conditions inherited; not a new literary choice or final signature.'}
   changed.append({'item_id':i,'before':previous['item_subject_sha256'],'after':h})
  else:assert h==previous['item_subject_sha256'] and r==previous
 # Every complete current-use/representation asset is inherited byte for byte
 # from v14, not regenerated from headline strings or abbreviated relations.
 preserved=[]
 for p in (src/BASE).iterdir():
  if p.name not in ('exact-P-scope-handoffs.jsonl','current-original-P-operations.jsonl'):
   assert sha(p)==sha(folder/p.name);preserved.append({'path':p.name,'sha256':sha(p)})
 archive=AR/'installation-root'/TARGET/'archive-index-v13.json'
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 assert doc['subject_sha256']!=old['subject_sha256']
 doc['historical_current_use_and_archive_only_successor']=doc.pop('current_use_and_archive_only_successor')
 doc['exact_original_P_owner_successor']={'mechanical_task_id':TASK,'P_output_lock_sha256':PL,'predecessor_producer_path':rel(oldp),'predecessor_producer_sha256':sha(oldp),'owner_fields':12,'changed_items':changed,'retained_controls':4,'complete_current_use_and_representation_assets_byte_unchanged':preserved,'guard_actual_return':actual,'no_final_P_C_A_signature':True}
 doc['candidate_state']='unsigned exact same-original-P MATERIALS candidate:12 owner return plus complete37 relations/6 current prose corrections and named BG dependencies; not installed or accepted'
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v13.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Version-appended exact original-P specified literary dependencies, full current use and historical conditions; candidate-local, not installed.'}
 doc['attachments']=[{'formal_target_path':p.relative_to(STD/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
 pnew=STD/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items())
 verify(OUT/'output-locks.json',cl);verify(P/'output-locks.json',PL)
 save(STD/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One genuine current public manifest guard in this synchronous call; exact same-call canonical projection assertion; no proof minted or cross-call cache','actual_function_return':actual,'pure_projection_equal':True,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'observed_dependencies_unchanged':True,'all_MATERIALS_M2_subjects_equal_formal_and_old_P':len(ids),'candidate_output_lock_sha256':cl,'script_sha256':sha(Path(__file__))})
 package=STD/(BATCH+'.output-locks.json');save(package,{'status':'unsigned exact original-P confirmation candidate','candidate_output_lock_sha256':cl,'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
 report={'batch_id':BATCH,'producer_path':rel(pnew),'producer_sha256':sha(pnew),'package_lock_sha256':sha(package),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':actual,'member_count':len(ids),'changed_items':changed,'archive_index_sha256':sha(archive),'candidate_output_lock_sha256':cl,'producer_confirmed':False,'full_acceptance_QA_not_claimed':True}
 save(STD/'qa.json',report);files_lock(STD);print(json.dumps({**report,'output_lock_sha256':sha(STD/'output-locks.json')},ensure_ascii=False),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','standard']);args=ap.parse_args();prepare() if args.mode=='prepare' else standard()
