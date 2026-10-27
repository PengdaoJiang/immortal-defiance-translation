"""Scoped exact MATERIALS source proposal, not the shared final source decision."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
P=ROOT/'build/native-construction/m3-p-places-materials-20261013/materials-hau-current-return-20261013';PL='193B2349976C8ECFC4D9BFA18E35089E590E10EC284ED01AB69763B421D62B2C'
PRE=WORK/'all-scopes-v16';OUT=WORK/'local-materials-hau-v1';AR=WORK/'evidence-archive-v20';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OLDROOT=WORK/'standard-package-materials-v15/installation-root';BASE='data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013'

def main():
 assert not OUT.exists() and not AR.exists()
 locks=[verify(PRE/'output-locks.json','456C0E442EF7E70846AFB5E52A79B7E1AA29626B6F51EA3E9F1F3CA8C77ED883'),verify(P/'output-locks.json',PL),verify(P/'input-locks.json',sha(P/'input-locks.json'))]
 oldp=OLDROOT/(BASE+'.producer.json');assert sha(oldp)=='CA92D7BE9DC698DA8B9D4195F9D16039CBD41694DD140FA0662D521C211D43EF';doc=js(oldp);old=copy.deepcopy(doc);deltas=jl(P/'exact-current-delta.jsonl');assert len(deltas)==10
 dest=OUT/'local-candidate-root';shutil.copytree(PRE/'candidate-root',dest);loaded={}
 for d in deltas:
  o,k=pointer(doc,d['json_pointer']);assert o[k]==d['before'];o[k]=d['after'];key=d['standard_row_key'];name='nomenclature/english-precedents.tsv' if 'precedent_id' in key else 'research/sources.tsv'
  if name not in loaded:loaded[name]=load_table(dest/name)
  matches=[r for r in loaded[name][1] if all(r[k]==v for k,v in key.items())];assert len(matches)==1 and matches[0][d['field']]==d['before'];matches[0][d['field']]=d['after']
 for name,(cols,rows) in loaded.items():write_tsv(dest/name,cols,rows)
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changes=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if a!=b:changes.append({'item_id':i,'before':a,'after':b})
 expected={'NOM-000048','NOM-000094','NOM-000112','NOM-000120','NOM-000141','NOM-000190','NOM-000221','NOM-000296','NOM-000592','NOM-001524','NOM-001525','NOM-001526'};assert {r['item_id'] for r in changes}==expected
 assert sources['SRC-M3-HAU-SOUL']['accessed_at']==ps['SRC-M3-HAU-SOUL']['accessed_at']=='2026-08-26'
 mat=dest/'materialization';handoffs=jl(mat/'exact-scope-P-handoffs.jsonl');h=next(r for r in handoffs if r['item_id']=='NOM-001525');h['current_original_P_source_return']=copy.deepcopy(deltas);h['current_english_precedents']=[r for r in tables['english-precedents'] if r['item_id']=='NOM-001525'];h['current_linked_HAU_source']=copy.deepcopy(sources['SRC-M3-HAU-SOUL']);savejl(mat/'exact-scope-P-handoffs.jsonl',handoffs)
 for name in ('producer.md','exact-current-delta.jsonl','current-rows.json','input-locks.json','output-locks.json'):shutil.copyfile(P/name,OUT/('original-P-'+name))
 for r in doc['item_records']:
  i=r['item_id'];h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if i=='NOM-001525':
   assert h!=r['item_subject_sha256'];r['item_subject_sha256']=h;r['effective_current_N2_source_return']={'producer_task_id':'/root/m3_p_places_materials','original_P_output_lock_sha256':PL,'exact_after':copy.deepcopy(deltas),'current_scope':'NOM-001525 only; no project-wide source prohibition, no transfer of other-P reading responsibility'}
  else:assert h==r['item_subject_sha256'] and r==next(x for x in old['item_records'] if x['item_id']==i)
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(r['item_id'] for r in doc['item_records']),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 doc['candidate_state']='local unsigned exact MATERIALS HAU proposal only; shared-source final combination pending other actual P/A dispositions; no fresh guard or acceptance claimed'
 doc['scoped_source_interface']={'mechanical_task_id':'/root/m3_final_combination_astra','original_P_output_lock_sha256':PL,'local_source_fields':3,'item_ENPR_fields':7,'shared_subject_impact':changes,'other11_packages_not_reissued_or_modified':True,'all_use_and_tree_three_layer_conditions_unchanged':True,'source_accessed_at_preserved':True,'not_ready_for_final_shared_source_installation':True}
 save(OUT/'local-unsigned-P-projection.json',doc)
 # This is a local proposal directory, not an alternative all-scope outlet.
 # All actual-use/raw assets and naming fields are unchanged from the only root.
 for prefix in ('termbase','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 for name in ('current-use-payloads.jsonl','additional-current-use-projections.jsonl','places-package-condition-carriers.jsonl','conditional-forms-and-local-limits.jsonl'):assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 previous=WORK/'evidence-archive-v19/installation-root'/TARGET/'archive-index-v18.json';assert sha(previous)=='18DCDE9A1E33EB4E770B0B135E2867EF626507A8527F39224F68D42481A90E45';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v19'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Original MATERIALS HAU item-bounded P and exact directly named effective sources; no global literary source disposition','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:add(ROOT/r['path'],r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};ap=AR/'installation-root'/TARGET/'archive-index-v19.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'shared_source_global_disposition_not_claimed':True,'script_sha256':sha(Path(__file__))});files_lock(AR)
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))});report={'local_P_projection_sha256':sha(OUT/'local-unsigned-P-projection.json'),'MATERIALS_subject_sha256':doc['subject_sha256'],'shared_subject_changes':changes,'source_and_ENPR_delta_fields':10,'all3355_M2_unchanged':True,'all_actual_use_and_145_other_MATERIALS_item_records_unchanged':True,'not_final_shared_source_combination':True,'no_guard_or_final_P_C_A_claimed':True,'archive_index_sha256':sha(ap),'archive_lock_sha256':sha(AR/'output-locks.json')};save(OUT/'qa.json',report);files_lock(OUT);print(json.dumps({**report,'local_output_lock_sha256':sha(OUT/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
