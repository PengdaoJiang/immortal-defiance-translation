"""Apply exactly coordinated source metadata and two TECH785 notes, not consumer dispositions."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
PRE=W/'all-scopes-v23';CL='0886B3D687E6AD5AA8BC2269403DBFF9F25986F8078BFDF46F45E186A7846B33';OUT=W/'all-scopes-v24';AR=W/'evidence-archive-v28';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
P=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/eight-source-interface-20261015.md';PH='7E2FFC2129897DF8FE878268420CD271F038F4C438DD7158AD0AE389EAA208D8';INTER=W/'eight-source-current-interfaces-v1';IL='2994DAFD839E55D8768973EE17FFC66194DF3FC37B247761F0322E7CF177B502'

def main():
 assert not OUT.exists() and not AR.exists();verify(PRE/'output-locks.json',CL);verify(INTER/'output-locks.json',IL);assert sha(P)==PH
 text=P.read_text(encoding='utf-8-sig');quotes=re.findall(r'^> (.*)$',text,re.M);assert len(quotes)==4;proposals=jl(INTER/'eight-source-exact-proposals-and-consumers.jsonl');proposals=copy.deepcopy(proposals)
 owen=next(x for x in proposals if x['source_id']=='SRC-M3-OWEN-ANTHOLOGY');oldproposed=owen['proposed_after_row']['allowed_use'];assert oldproposed in text;owen['proposed_after_row']['allowed_use']=quotes[0]
 for op in owen['exact_field_operations']:
  if op['field']=='allowed_use':op['previous_P_proposed_after_retained_in_history']=op['after'];op['after']=quotes[0]
 for p in proposals:p['current_original_P_coordination']={'producer_task_id':'/root/m3_p_culture_techniques','path':rel(P),'sha256':PH,'scope':'Only common metadata and explicitly named consumer limits; no automatic disposition changes for other ENPR.'}
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 cols,rows=load_table(dest/'research/sources.tsv');sources={r['source_id']:r for r in rows}
 for p in proposals:
  row=sources[p['source_id']];assert row==p['before_row'];row.update(p['proposed_after_row']);assert row['accessed_at']==p['before_row']['accessed_at']
 write_tsv(dest/'research/sources.tsv',cols,rows);cols,rows=load_table(dest/'nomenclature/english-precedents.tsv');en={r['precedent_id']:r for r in rows};notesops=[]
 for ep,after in zip(('ENPR-000919','ENPR-000920'),quotes[2:]):
  row=en[ep];assert row['item_id']=='NOM-000785' and row['notes']==quotes[1] and row['evidence_type']=='analytical-equivalent' and row['status']=='verified';notesops.append({'item_id':'NOM-000785','precedent_id':ep,'field':'notes','before':quotes[1],'after':after,'producer_task_id':'/root/m3_p_culture_techniques','source_path':rel(P),'source_sha256':PH});row['notes']=after
 write_tsv(dest/'nomenclature/english-precedents.tsv',cols,rows);mat=dest/'materialization';savejl(mat/'eight-source-coordinated-field-operations.jsonl',proposals);savejl(mat/'TECH785-exact-original-P-notes-operations.jsonl',notesops);shutil.copyfile(P,mat/'eight-source-original-P-coordination.md')
 np,tables,owners,tb,src=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=src,termbase_tables=tb)
  if b!=a:changed.append({'item_id':i,'before':b,'after':a})
 expected={c['item_id'] for p in proposals for c in p['actual_ENPR_consumers']};assert {r['item_id'] for r in changed}==expected and len(expected)==61
 for p in mat.rglob('*'):
  prior=PRE/'candidate-root'/p.relative_to(dest)
  if p.is_file() and prior.exists():assert sha(p)==sha(prior)
 previous=W/'evidence-archive-v27/installation-root'/TARGET/'archive-index-v26.json';assert sha(previous)=='9494CBE7EA3E29FA300543FF961612207EE361FE6E5AB8B4FCAE5C803E8B87A8';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v27'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 add(P,PH,'Exact current original-P eight-source/TECH785 interface clarification')
 original=P.parent/'literary-rework-20261013/allusions-fields.md';add(original,'693E928292A710336FE7DF3BD0C71E4653F11C475851FA0F2BC4B93C0B1B9FEE','Exact original-P source field request')
 needed=['build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/n2-sources.md','build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/n2-sources.md','build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/sources-review.md']
 for p in needed:add(ROOT/p,sha(ROOT/p),'Full bounded TECH785 directly named N2 dependency, original access authorship retained')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['eight_source_scope']='26 exactly coordinated metadata fields and two original-P TECH785 notes; no automatic foreign consumer qualification or signature.';archive=AR/'installation-root'/TARGET/'archive-index-v27.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'three_named_N2_dependencies':needed,'script_sha256':sha(Path(__file__))});files_lock(AR)
 report={'source_field_operations':26,'TECH785_notes_fields':2,'changed_M3_items':changed,'all3355_M2_unchanged':True,'all_actual_use_and_conditions_unchanged':True,'all_ENPR_status_and_other_fields_unchanged':True,'foreign_0079_FORM_MEAS_current_P_confirmation_still_required':js(INTER/'outside-current-CULTURE-ALLUSIONS-consumers.json'),'TECH_v23_unsigned_predecessor_not_final_for_new785_subject':True,'no_new_guard_or_acceptance':True,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive)};save(OUT/'qa.json',report);save(OUT/'input-locks.json',{'previous_candidate_lock':CL,'original_P_path':rel(P),'original_P_sha256':PH,'exact_interface_lock':IL,'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'changed_item_count':len(changed)}),flush=True)

if __name__=='__main__':main()
