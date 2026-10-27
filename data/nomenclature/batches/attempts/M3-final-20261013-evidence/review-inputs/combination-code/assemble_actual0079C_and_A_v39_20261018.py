"""One received actual 0079 C, with blank A formatting only."""
import copy,json,sys
from pathlib import Path
from assemble_four_assets_and_actual2A_v37_v38_20261018 import copier
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,BASE,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

def main():
 out=W/'current0079C-receipt-archive-v39-20261018';assert not out.exists();candidate,maps,stage=copier(out)
 folder=ROOT/'build/cli-construction/m3-final-m2-three-counter-resume-astra-20261018/job-01/0079';cp=folder/'counter-review.json';lp=folder/'output-locks.json'
 assert sha(cp)=='8FF6956881D2FA1AC4A4501BBE34F7AEF781CCA4F63460D93DE0456245F006EE'
 c=js(cp);assert c['counter_reviewer_task_id']=='01a14c1d-93ee-72b1-bd0b-dfb2f4cd174f' and c['context_policy']=='isolated-context' and c['recommendation']=='accepted'
 baseline=tsv(ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v40.tsv');pr=next(r for r in baseline if r['receipt_id']==c['producer_receipt_id'])
 p=ROOT/c['producer_output_path'];assert sha(p)==c['producer_output_sha256']==pr['output_sha256'];d=js(p)
 assert d['subject_sha256']==c['subject_sha256'] and d['input_manifest_sha256']==c['input_manifest_sha256']
 reservations={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')};cr=reservations[(c['batch_id'],'counter-reviewer')];ar=reservations[(c['batch_id'],'adjudicator')]
 assert cr['reserved_receipt_id']=='RCP-20261015-7105' and ar['reserved_receipt_id']=='RCP-20261015-7106'
 target=cr['future_output_path'];base=Path(target).parent.as_posix();lock=js(lp);assert len(lock['files'])==5
 for a in lock['files']:
  src=folder/a['path'];assert src.stat().st_size==a['bytes'];stage(src,base+'/'+src.name,a['sha256'],'Actual completed 0079 C exact frozen bytes')
 stage(lp,base+'/output-locks.json',sha(lp),'Actual C output lock')
 stage(ROOT/pr['output_path'],pr['output_path'],pr['output_sha256'],'Already formal P dependency only; not a new row or overwrite')
 ci={r['item_id']:i for i,r in enumerate(c['item_reviews'])};assert len(ci)==94 and set(ci)=={r['item_id'] for r in d['item_records']}
 items=[]
 for i,r in enumerate(d['item_records']):
  q=c['item_reviews'][ci[r['item_id']]];assert q['item_subject_sha256']==r['item_subject_sha256']
  items.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['exact_current_projection']['item']['canonical_owner_id'],'disposition':None,'reason':None,'current_P_pointer':'/item_records/'+str(i),'current_C_pointer':'/item_reviews/'+str(ci[r['item_id']]),'inherited_P_C_use_and_condition_references':{'producer_actual_uses_pointer':'/item_records/'+str(i)+'/actual_uses','counter_inherited_C_reference':copy.deepcopy(q.get('inherited_counter_review_ref')),'counter_inherited_A_reference':copy.deepcopy(q.get('inherited_adjudication_ref'))},'mechanical_status':'Identifiers/references only; no new A judgment or claimed reading.'})
 template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':c['batch_id'],'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['reserved_receipt_id'],'review_output_sha256':sha(cp),'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'disposition':None,'item_adjudications':items,'adjudicator_task_id':None,'context_policy':None,'reading_scope':None,'overall_reason':None,'mechanical_template':{'task_id':TASK,'intended_actual_A_task_id':'/root/m3_final_places_wanglin_a_20261018','reserved_A_receipt_id_only':ar['reserved_receipt_id'],'not_an_A_output_or_signature':True,'instructions':'Actual A supplies its own final responsibility, dispositions/reasons, read scope and full-context declaration, then freezes exact output. Nulls are intentionally not valid final judgments. Existing judgments/conditions/limits and original responsibilities are referenced intact.'},'current_locked_P':ref(p),'current_locked_C':ref(cp),'current_P_formal_target':pr['output_path'],'current_C_formal_target':target,'current_C_report':ref(folder/'review.md'),'current_C_reading_scope':ref(folder/'reading-scope.md'),'current_C_input_lock':ref(folder/'input-locks.json'),'current_C_output_lock':ref(lp),'inherited_chain_from_actual_C':copy.deepcopy(c.get('inheritance_assets')),'inherited_attachment_bindings':copy.deepcopy(c.get('inherited_attachment_bindings')),'complete_literary_evidence_archive':copy.deepcopy(c.get('complete_literary_evidence_archive'))}
 at=out/'A-mechanical-template';save(at/'adjudication.template.json',template);save(at/'input-locks.json',{'files':[ref(p),ref(cp),ref(lp),ref(folder/'input-locks.json')]});files_lock(at)
 row={'receipt_id':cr['reserved_receipt_id'],'task_id':c['counter_reviewer_task_id'],'role':'counter-reviewer','stage':'M3','scope_id':c['batch_id'],'input_sha256':sha(p),'output_path':target,'output_sha256':sha(cp),'review_of_receipt_id':pr['receipt_id'],'context_policy':c['context_policy'],'status':'completed','created_at':evidence_time(cp),'notes':'Actual independent current 0079 C supports 94-item precise final-M2 binding and seven-consumer/21-field metadata interface with no required repair. Complete old reasoning/uses/voice/conditions inherited, not claimed newly reread. Not A acceptance. Locked primary last-write UTC observes evidence creation.'}
 write_tsv(out/'completed-receipts-supplement-0079C.tsv',list(baseline[0]),[row]);vp=out/'validation-current2.tsv';write_tsv(vp,list(baseline[0]),[pr,row])
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['accepted_chains']==0
 savejl(out/'source-target-hash-manifest.jsonl',maps);save(out/'receipt-and-mapping-qa.json',{'validation':{k:v for k,v in result.items() if k!='by_id'},'seven_exact_mappings':len(maps),'new_C_files':6,'already_formal_P':1,'copy_hash_differences':0,'formal_conflicts':0,'root_normal_reading_and_delivery_checks_reused':True})
 save(out/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'source_target_manifest':ref(out/'source-target-hash-manifest.jsonl'),'actual_0079C_supplement':ref(out/'completed-receipts-supplement-0079C.tsv'),'A_template':ref(at/'adjudication.template.json'),'A_template_lock':ref(at/'output-locks.json'),'items':94,'all_A_decisions_readscope_and_signatures_blank':True,'validation':'2 actual rows,0 errors,0 accepted chains. P dependency row is existing, only7105 is new supplement.','no_guard_or_formal_write_or_future_receipt':True,'previous_PLACES_WANGLIN_A_unchanged':True,'script':ref(Path(__file__))});files_lock(out)
 print(json.dumps({'root':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'handoff_sha256':sha(out/'handoff.json'),'receipt_sha256':sha(out/'completed-receipts-supplement-0079C.tsv'),'mapping_sha256':sha(out/'source-target-hash-manifest.jsonl'),'A_template_lock_sha256':sha(at/'output-locks.json'),'A_template_sha256':sha(at/'adjudication.template.json')}),flush=True)

if __name__=='__main__':main()
