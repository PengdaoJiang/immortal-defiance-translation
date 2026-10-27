"""Ten newly delivered real outputs, exact archive/receipts, and two blank A forms."""
import copy,json,sys
from pathlib import Path
from assemble_four_assets_and_actual2A_v37_v38_20261018 import copier
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

RUN='build/cli-construction/m3-final-ready-seven-adjudication-astra-20261018/'
AS=[
 (RUN+'job-01/abilities','9A8B6683B0B73B2F496E491A6DDEFC314A0A6399B12EC41B6CF6C34754A2EF3D','01a14c24-a330-7722-ba90-0bfa6b241995',171),
 (RUN+'job-01/artifacts','79C3120D20FC6E74B2713CE15806848A3A79B7D3F49AD4024544446664335772','01a14c24-a330-7722-ba90-0bfa6b241995',316),
 (RUN+'job-01/species','32BBC800B836E9399E3641F71753BE71C3E70AB88CE58FD32493966914021768','01a14c24-a330-7722-ba90-0bfa6b241995',106),
 (RUN+'job-02/ALLUSIONS','462D22F2400EF8BE0C41B0172EBB139FE72DD19C758F918010B509377D6EF563','01a14c24-a308-7eb3-bd21-66ac7428baa9',174),
 (RUN+'job-02/TECHNIQUES','48DB57A3F4D1E016114F41D279809A67461388552B0ADB29D4A9831874EB2C36','01a14c24-a308-7eb3-bd21-66ac7428baa9',445),
 (RUN+'job-02/0080','F755AB96578A8E85D4964F2D95DFB00164C7C97F24C6D5E0078DEA8F54CBE3E5','01a14c24-a308-7eb3-bd21-66ac7428baa9',280),
 (RUN+'job-02/persons','80F8EABDA4BAA033458286FE8B443694EFC0D5B211DB0F35B85ED1ED0265C42B','01a14c24-a308-7eb3-bd21-66ac7428baa9',199),
 ('build/native-construction/m3-final-0079-a-20261018','8604D60AAB19DC94F08E117CCA2A088DC01858D4AFF3EC031E0BB6B7CB5D6B3F','/root/m3_final_places_wanglin_a_20261018',94),
]
CS=[('formations','CF124AA3B52D3EEBA3985F4D70C6ABCFC0FEDA0462CB4C20B6C08DCD802DABE6',78),('measures','6F6D7BF61C9366F7E9C68BF7EB937C36521FA21A266163E54483877E3A7768E3',18)]

def main():
 out=W/'current8A2C-receipt-archive-v41-20261018';assert not out.exists();candidate,maps,stage=copier(out);at=out/'A-mechanical-templates'
 bp=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v43.tsv';assert sha(bp)=='4BCEF83429FFE46BE20CB7B3604981B90C2CDB873D58158258DAD3B223B8D543'
 baseline=tsv(bp);assert len(baseline)==125;byid={r['receipt_id']:r for r in baseline}
 reserves={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')}
 rows=[];deps={};locks=[];packages=[];templateinputs=[]
 before={x:sha(ROOT/x) for x in ('scripts/novel_pipeline.py','data/governance/task-receipts.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json')}
 def outputs(folder,target,count):
  lp=folder/'output-locks.json';lock=js(lp);assert len(lock['files'])==count
  destbase=Path(target).parent.as_posix()
  for r in lock['files']:
   src=next((p for p in (ROOT/r['path'],folder/r['path']) if p.is_file()),None);assert src is not None and src.stat().st_size==r['bytes']
   stage(src,destbase+'/'+src.name,r['sha256'],'Actual locked output original bytes; root completed report/read-scope/normal checks reused')
  stage(lp,destbase+'/output-locks.json',sha(lp),'Original output lock with real author confirmation');locks.append(ref(lp))
 def dependency(row):
  if row['receipt_id'] not in deps:
   stage(ROOT/row['output_path'],row['output_path'],row['output_sha256'],'Existing formal P/C dependency only, not new receipt or overwrite');deps[row['receipt_id']]=row
 for path,h,identity,count in AS:
  folder=ROOT/path;p=folder/'adjudication.json';assert sha(p)==h;d=js(p)
  assert d['adjudicator_task_id']==identity and d['context_policy']=='full-context' and d['disposition']=='accepted' and len(d['item_adjudications'])==count
  pr=byid[d['producer_receipt_id']];cr=byid[d['review_receipt_id']];assert cr['review_of_receipt_id']==pr['receipt_id'] and cr['output_sha256']==d['review_output_sha256'] and pr['output_sha256']==d['producer_output_sha256']
  assert len({pr['task_id'],cr['task_id'],identity})==3
  pd=js(ROOT/pr['output_path']);cd=js(ROOT/cr['output_path']);assert pd['subject_sha256']==d['subject_sha256']==cd['subject_sha256'] and pd['input_manifest_sha256']==d['input_manifest_sha256']==cd['input_manifest_sha256']
  rr=reserves[(d['batch_id'],'adjudicator')];assert rr['reserved_receipt_id'] not in byid;target=rr['future_output_path'];outputs(folder,target,6 if count==94 else 5);dependency(pr);dependency(cr)
  rows.append({'receipt_id':rr['reserved_receipt_id'],'task_id':identity,'role':'adjudicator','stage':'M3','scope_id':d['batch_id'],'input_sha256':cr['output_sha256'],'output_path':target,'output_sha256':h,'review_of_receipt_id':cr['receipt_id'],'context_policy':'full-context','status':'accepted','created_at':evidence_time(p),'notes':'Actual distinct full-context A accepted exact final-M2 P/C and complete inherited reasoning, actual uses, voice, conditions and original limits; no required rework. Root read complete report/read-scope and normal locks. Locked primary last-write UTC observes evidence creation. Receipt preparation only; no project acceptance or formal installation by assembler.'})
 for name,h,count in CS:
  folder=ROOT/'build/native-construction/m3-final-four-repairs-c-20261018'/name;cp=folder/'counter-review.json';assert sha(cp)==h;c=js(cp)
  assert c['counter_reviewer_task_id']=='/root/m3_final_four_repairs_c_20261018' and c['context_policy']=='isolated-context' and c['recommendation']=='accepted'
  p=ROOT/c['producer_output_path'];d=js(p);pr=byid[c['producer_receipt_id']];assert sha(p)==c['producer_output_sha256']==pr['output_sha256']
  assert d['subject_sha256']==c['subject_sha256'] and d['input_manifest_sha256']==c['input_manifest_sha256']
  cr=reserves[(c['batch_id'],'counter-reviewer')];ar=reserves[(c['batch_id'],'adjudicator')];assert cr['reserved_receipt_id'] not in byid;target=cr['future_output_path'];outputs(folder,target,4);dependency(pr)
  rows.append({'receipt_id':cr['reserved_receipt_id'],'task_id':c['counter_reviewer_task_id'],'role':'counter-reviewer','stage':'M3','scope_id':c['batch_id'],'input_sha256':sha(p),'output_path':target,'output_sha256':h,'review_of_receipt_id':pr['receipt_id'],'context_policy':'isolated-context','status':'completed','created_at':evidence_time(cp),'notes':'Actual independent C supports accurate current final-M2 P and bounded real successors, no required rework. Original full report/read-scope and inherited limits retained; not A acceptance. Locked primary last-write UTC observes evidence creation; root alone formally writes.'})
  ci={x['item_id']:n for n,x in enumerate(c['item_reviews'])};assert len(ci)==count and set(ci)=={r['item_id'] for r in d['item_records']};items=[]
  for n,r in enumerate(d['item_records']):
   q=c['item_reviews'][ci[r['item_id']]];assert q['item_subject_sha256']==r['item_subject_sha256']
   refs={k:copy.deepcopy(q[k]) for k in ('inherited_exact_C_reference','inherited_exact_A_reference','inherited_counter_review_ref','inherited_adjudication_ref') if k in q};assert refs
   items.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['exact_current_projection']['item']['canonical_owner_id'],'disposition':None,'reason':None,'current_P_pointer':'/item_records/'+str(n),'current_C_pointer':'/item_reviews/'+str(ci[r['item_id']]),'current_P_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','exact_inherited_C_A_references_from_current_C':refs,'mechanical_status':'Exact references/identifiers only; no A judgment or claimed reading.'})
  template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':c['batch_id'],'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['reserved_receipt_id'],'review_output_sha256':h,'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'disposition':None,'item_adjudications':items,'adjudicator_task_id':None,'context_policy':None,'reading_scope':None,'overall_reason':None,'mechanical_template':{'task_id':TASK,'intended_actual_A_task_id':'/root/m3_final_places_wanglin_a_20261018','reserved_A_receipt_id_only':ar['reserved_receipt_id'],'not_an_A_output_or_signature':True,'instructions':'Actual A supplies its own identity, full-context responsibility, accurate reading scope and decisions/reasons, then freezes exact output. All null decisions are intentionally incomplete; no previous A signature approves this future output.'},'current_locked_P':ref(p),'current_locked_C':ref(cp),'current_P_formal_target':pr['output_path'],'current_C_formal_target':target,'current_C_report':ref(folder/'review.md'),'current_C_reading_scope':ref(folder/'reading-scope.md'),'current_C_input_lock':ref(folder/'input-locks.json'),'current_C_output_lock':ref(folder/'output-locks.json'),'current_P_inherited_chain_pointer':'/final_binding_and_inheritance','current_P_attachment_bindings':copy.deepcopy(c['current_P_attachment_bindings']),'complete_literary_evidence_archive':copy.deepcopy(c['complete_literary_evidence_archive'])}
  tp=at/name/'adjudication.template.json';save(tp,template);packages.append({'batch_id':c['batch_id'],'items':count,'template':ref(tp),'reserved_A_receipt_id_only':ar['reserved_receipt_id']});templateinputs.extend([ref(p),ref(cp),ref(folder/'input-locks.json'),ref(folder/'output-locks.json')])
 save(at/'input-locks.json',{'files':templateinputs,'boundary':'Only two exact current P/C and direct locks; root normal reading/checks reused'})
 save(at/'handoff.json',{'mechanical_task_id':TASK,'packages':packages,'all_A_decision_identity_context_and_readscope_fields_blank':True,'actual_A_assigned_by_root':'/root/m3_final_places_wanglin_a_20261018','no_receipt_or_acceptance_from_templates':True});files_lock(at)
 rows.sort(key=lambda r:(r['created_at'],r['receipt_id']));assert len(rows)==10;write_tsv(out/'completed-receipts-supplement-8A2C.tsv',list(baseline[0]),rows)
 vp=out/'validation-current28.tsv';write_tsv(vp,list(baseline[0]),sorted(list(deps.values())+rows,key=lambda r:(r['created_at'],r['receipt_id'])))
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['receipt_count']==28 and result['accepted_chains']==8
 assert all(sha(ROOT/x)==h for x,h in before.items())
 savejl(out/'source-target-hash-manifest.jsonl',maps);save(out/'receipt-and-mapping-qa.json',{'actual_source_locks':locks,'mapping_count':len(maps),'new_A_C_files':59,'already_formal_P_C_dependencies':18,'copy_hash_differences':0,'formal_conflicts':0,'validation':{k:v for k,v in result.items() if k!='by_id'},'formal_before_after_hashes':before,'scope':'28 actual rows only;8 real accepted chains. Not a whole historical-registry/final54 validation or public guard.'})
 save(out/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'source_target_manifest':ref(out/'source-target-hash-manifest.jsonl'),'actual10row_supplement':ref(out/'completed-receipts-supplement-8A2C.tsv'),'baseline':ref(bp),'root_preparation_rows_after_increment':135,'current_final_chain_actual_rows_after_increment':46,'remaining_current_A_rows_not_yet_received':8,'A_template_lock':ref(at/'output-locks.json'),'validation':'28 actual rows,8 real accepted chains,0 errors;18 P/C dependencies already exist and are not new supplement.','no_guard_or_formal_write_or_new_ID_or_future_signature':True,'script':ref(Path(__file__))});files_lock(out)
 print(json.dumps({'root':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'handoff_sha256':sha(out/'handoff.json'),'receipt_sha256':sha(out/'completed-receipts-supplement-8A2C.tsv'),'mapping_sha256':sha(out/'source-target-hash-manifest.jsonl'),'A_template_lock_sha256':sha(at/'output-locks.json'),'mappings':len(maps),'newrows':10,'accepted_chains':8}),flush=True)

if __name__=='__main__':main()
