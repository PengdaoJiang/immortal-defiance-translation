"""Seven source metadata mirrors of accepted 0079 content, not a new 94-item literary production."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra';OUT=W/'prepared-0079-seven-source-binding-v28';AR=W/'evidence-archive-v32';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
CAND=W/'all-scopes-v26';CL='2EC2F2EBA3B008853164C7563CCEBDF810C5030F363366CF3845CA80203A68E6';P=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/sep-metaphysics-0079-seven-interface-20261015.md';PH='BEBE8F84904ACBCDF822694B00EEB9192436ED3381BC03600CEC938381F648AB';BASE='data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.rework-01-20261013';OLDP=ROOT/(BASE+'.producer.json');OH='282473E7F5A342C5971FDBE33A70772598F99B575F63111F71CF6C99CFE588CE';SID='SRC-M3-SEP-METAPHYSICS'

def main():
 assert not OUT.exists() and not AR.exists();verify(CAND/'output-locks.json',CL);assert sha(P)==PH and sha(OLDP)==OH;old=js(OLDP);np,tables,owners,tb,sources=model(CAND/'candidate-root');src=sources[SID];proposal=next(r for r in jl(CAND/'candidate-root/materialization/eight-source-coordinated-field-operations.jsonl') if r['source_id']==SID);assert src==proposal['proposed_after_row'];text=P.read_text(encoding='utf-8-sig');assert src['notes'] in text
 ids={'NOM-000052','NOM-001962','NOM-002783','NOM-002786','NOM-002795','NOM-002930','NOM-002931'};rows=[];operations=[];candidate=copy.deepcopy(old);oldby={r['item_id']:r for r in old['item_records']}
 for r in candidate['item_records']:
  i=r['item_id'];assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==r['m2_item_subject_sha256'];h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if i not in ids:assert h==r['item_subject_sha256'];continue
  x=r['exact_current_projection'];assert x['english_precedents']==[v for v in tables['english-precedents'] if v['item_id']==i];index=next(j for j,v in enumerate(x['linked_sources']) if v['source_id']==SID);assert x['linked_sources'][index]==proposal['before_row'];x['linked_sources'][index]=copy.deepcopy(src);r['item_subject_sha256']=h
  for field in ('tier','source_kind','notes'):operations.append({'item_id':i,'pointer':f'/exact_current_projection/linked_sources/{index}/{field}','before':oldby[i]['exact_current_projection']['linked_sources'][index][field],'after':src[field],'producer_task_id':'/root/m3_p_species_artifacts','original_P_path':rel(P),'original_P_sha256':PH})
  probe=copy.deepcopy(r);probe['item_subject_sha256']=oldby[i]['item_subject_sha256'];probe['exact_current_projection']['linked_sources'][index]=copy.deepcopy(proposal['before_row']);assert probe==oldby[i];rows.append({'item_id':i,'actual_prior_P_item_subject_sha256':oldby[i]['item_subject_sha256'],'new_current_item_subject_sha256':h,'exact_current_item_record':r,'no_literary_ENPR_use_owner_or_main_change':True})
 assert len(rows)==7 and len(operations)==21
 previous=W/'evidence-archive-v31/installation-root'/TARGET/'archive-index-v30.json';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[];chain=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dest=AR/'installation-root'/TARGET/'original-files-v31'/rel(p);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);row={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dest),'formal_target_path':dest.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(row);known.add((rel(p),h));added.append(row)
 add(P,PH,'Exact same-P seven-consumer metadata qualification and full unchanged use limits');add(OLDP,OH,'Actual P already reviewed/adjudicated, not a signature for new metadata bytes')
 for suffix in ('-counter','-adjudication'):
  lock=ROOT/(BASE+suffix+'/output-locks.json');check=verify(lock,sha(lock));chain.append(check);add(lock,sha(lock),'Actual accepted antecedent C/A bundle lock')
  for r in check['files']:
   p=ROOT/r['path']
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'],'Full actual bounded antecedent C/A and direct use/reasoning/reading evidence')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['current_addition_scope']='Exact seven SEP metadata mirrors and actual accepted94 antecedent chain; no new94-item literary production.';archive=AR/'installation-root'/TARGET/'archive-index-v31.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 savejl(OUT/'seven-current-item-projections.jsonl',rows);savejl(OUT/'exact-source-field-mirror-operations.jsonl',operations);shutil.copyfile(P,OUT/'original-P-interface.md');ad=js(ROOT/(BASE+'-adjudication/adjudication.json'));assert ad['disposition']=='accepted';subject=np.m3_n2n4_batch_subject_sha256(sorted(oldby),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);save(OUT/'handoff.json',{'mechanical_task_id':TASK,'status':'Exact metadata-only preparation for same-P byte confirmation; not a new full literary P, guard or acceptance','actual_prior_P':{'path':rel(OLDP),'sha256':OH,'subject_sha256':old['subject_sha256']},'actual_current_A':{'path':BASE+'-adjudication/adjudication.json','sha256':sha(ROOT/(BASE+'-adjudication/adjudication.json')),'task_id':ad['adjudicator_task_id'],'disposition':ad['disposition']},'candidate_root_output_lock_sha256':CL,'candidate_batch_subject_sha256':subject,'prior_M2_manifest_sha256_unchanged_projection_only_no_new_guard':old['input_manifest_sha256'],'all94_M2_and_ENPR_and_selected_names_owners_strategies_actual_use_conditions_unchanged':True,'seven_source_metadata_mirrors':21,'other87_item_records_literal':True,'archive_index_path':rel(archive),'archive_index_sha256':sha(archive),'no_new_chain_receipt_IDs_allocated':True,'pending':'Integrate these exact seven projections in the next actual standard/version binding when root schedules it; inherit accepted94 content, no stale old subject signature transfer.'});save(OUT/'input-locks.json',{'original_P_path':rel(P),'original_P_sha256':PH,'actual_prior_P_sha256':OH,'candidate_lock':CL,'actual_C_A_locks':chain,'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'archive_output_lock_sha256':sha(AR/'output-locks.json'),'candidate_batch_subject_sha256':subject,'operations':21,'unchanged_records':87}),flush=True)

if __name__=='__main__':main()
