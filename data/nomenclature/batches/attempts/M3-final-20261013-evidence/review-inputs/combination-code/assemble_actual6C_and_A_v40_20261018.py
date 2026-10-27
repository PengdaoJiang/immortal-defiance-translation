"""Six delivered current C archives and existing-format blank A skeletons."""
import copy,json,sys
from pathlib import Path
from assemble_four_assets_and_actual2A_v37_v38_20261018 import copier
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

NATIVE='build/native-construction/m3-final-four-repairs-c-20261018/'
CLI='build/cli-construction/m3-final-m2-three-counter-resume-astra-20261018/'
DELIVERIES=[
 (NATIVE+'0078','4E500DC8FAAEFC65FA465757778F1DBF078EC7AC26069F11F31742FE514C608F','/root/m3_final_four_repairs_c_20261018',18),
 (NATIVE+'materials','F67971B903B6CCE9DC8A846798FFEE5F216BFBE34B7BE7074E8D3F8654BB6C11','/root/m3_final_four_repairs_c_20261018',146),
 (CLI+'job-02/CULTURE','977872BB3A30EACB11F42C98F6C4E530CD830E198B612FEAE942B58592B108A5','01a14c1d-9407-7af2-950c-716e9d869db7',206),
 (CLI+'job-02/OTHER','FC30981EAD0F78675020479D54144350D3714DA3788C18A0397D2AFFD6E7F215','01a14c1d-9407-7af2-950c-716e9d869db7',129),
 (CLI+'job-03/organizations','3B9543691A0A900903CF5281C2222124305B852E2315B6C7199885A8037B20D6','01a14c1d-93f7-73b1-9b93-58ee9478bff9',248),
 (CLI+'job-03/titles','6CDFA99FAE52FCB2DC5853D5A812A540B853C99DCE30B74670FBE1956B11A813','01a14c1d-93f7-73b1-9b93-58ee9478bff9',343),
]

def main():
 out=W/'current6C-receipt-archive-v40-20261018';assert not out.exists();candidate,maps,stage=copier(out);at=out/'A-mechanical-templates'
 baselinepath=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v42.tsv';assert sha(baselinepath)=='9AC0DA89EF91F01AEF571F4E931EC415E6485B9056C3441A1F2D5773B386A619'
 baseline=tsv(baselinepath);assert len(baseline)==116;byid={r['receipt_id']:r for r in baseline}
 reservations={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')}
 rows=[];deps=[];packages=[];inputs=[];source_locks=[]
 before={x:sha(ROOT/x) for x in ('scripts/novel_pipeline.py','data/governance/task-receipts.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json')}
 for path,h,identity,count in DELIVERIES:
  folder=ROOT/path;cp=folder/'counter-review.json';lp=folder/'output-locks.json';assert sha(cp)==h;c=js(cp)
  assert c['counter_reviewer_task_id']==identity and c['context_policy']=='isolated-context' and c['recommendation']=='accepted'
  p=ROOT/c['producer_output_path'];d=js(p);pr=byid[c['producer_receipt_id']]
  assert sha(p)==c['producer_output_sha256']==pr['output_sha256'] and d['producer_task_id']!=identity
  assert d['subject_sha256']==c['subject_sha256'] and d['input_manifest_sha256']==c['input_manifest_sha256']
  cr=reservations[(c['batch_id'],'counter-reviewer')];ar=reservations[(c['batch_id'],'adjudicator')];assert cr['reserved_receipt_id'] not in byid
  target=cr['future_output_path'];base=Path(target).parent.as_posix();lock=js(lp);assert len(lock['files'])==4
  for a in lock['files']:
   src=ROOT/a['path'];assert src.stat().st_size==a['bytes'];stage(src,base+'/'+src.name,a['sha256'],'Actual completed C exact frozen bytes; original author/read-scope retained')
  stage(lp,base+'/output-locks.json',sha(lp),'Actual C output lock');stage(ROOT/pr['output_path'],pr['output_path'],pr['output_sha256'],'Already formal P dependency for bounded standard receipt validation only')
  deps.append(pr);source_locks.append(ref(lp))
  rows.append({'receipt_id':cr['reserved_receipt_id'],'task_id':identity,'role':'counter-reviewer','stage':'M3','scope_id':c['batch_id'],'input_sha256':sha(p),'output_path':target,'output_sha256':h,'review_of_receipt_id':pr['receipt_id'],'context_policy':c['context_policy'],'status':'completed','created_at':evidence_time(cp),'notes':'Actual independent current C supports precise final-M2 P and current bounded successors; no required rework. Full original report/read-scope and effective prior reasoning, uses, voice and limits retained, not claimed newly reread. Not A acceptance. Locked primary last-write UTC observes evidence creation; root alone formally writes.'})
  ci={q['item_id']:n for n,q in enumerate(c['item_reviews'])};assert len(ci)==count and set(ci)=={r['item_id'] for r in d['item_records']};items=[]
  for n,r in enumerate(d['item_records']):
   q=c['item_reviews'][ci[r['item_id']]];assert q['item_subject_sha256']==r['item_subject_sha256']
   refs={key:copy.deepcopy(q[key]) for key in ('inherited_counter_review_ref','inherited_adjudication_ref','inherited_exact_C_reference','inherited_exact_A_reference') if key in q}
   assert refs
   items.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['exact_current_projection']['item']['canonical_owner_id'],'disposition':None,'reason':None,'current_P_pointer':'/item_records/'+str(n),'current_C_pointer':'/item_reviews/'+str(ci[r['item_id']]),'current_P_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','exact_inherited_C_A_references_from_current_C':refs,'mechanical_status':'Exact current P/C identity/selection and inherited references only; no A judgment or reading claim.'})
  template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':c['batch_id'],'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['reserved_receipt_id'],'review_output_sha256':h,'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'disposition':None,'item_adjudications':items,'adjudicator_task_id':None,'context_policy':None,'reading_scope':None,'overall_reason':None,'mechanical_template':{'task_id':TASK,'intended_actual_A_task_id':None,'reserved_A_receipt_id_only':ar['reserved_receipt_id'],'not_an_A_output_or_signature':True,'instructions':'Root assigns actual independent A; A fills actual identity, dispositions/reasons, read scope and full-context responsibility, then freezes accurate bytes. Nulls are intentionally not acceptable as final decisions. Preserve all valid inherited judgments and conditions with original authorship. Prior isolated-context A opinions are not relabeled as valid acceptance.'},'current_locked_P':ref(p),'current_locked_C':ref(cp),'current_P_formal_target':pr['output_path'],'current_C_formal_target':target,'current_C_report':ref(folder/'review.md'),'current_C_reading_scope':ref(folder/'reading-scope.md'),'current_C_input_lock':ref(folder/'input-locks.json'),'current_C_output_lock':ref(lp),'inherited_chain_from_actual_C':copy.deepcopy(c.get('inheritance_assets')),'current_P_inherited_chain_pointer':'/final_binding_and_inheritance','inherited_attachment_bindings':copy.deepcopy(c.get('inherited_attachment_bindings',c.get('current_P_attachment_bindings'))),'complete_literary_evidence_archive':copy.deepcopy(c['complete_literary_evidence_archive'])}
  name=c['batch_id'].split('-20261011-')[1].lower();tp=at/name/'adjudication.template.json';save(tp,template)
  packages.append({'batch_id':c['batch_id'],'items':count,'template':ref(tp),'current_P':ref(p),'current_C':ref(cp),'reserved_C_receipt_id':cr['reserved_receipt_id'],'reserved_A_receipt_id':ar['reserved_receipt_id']});inputs.extend([ref(p),ref(cp),ref(lp),ref(folder/'input-locks.json')])
 assert sum(p['items'] for p in packages)==1090
 save(at/'input-locks.json',{'files':inputs,'boundary':'Exact six current P/C and direct locks only; no recursive historical scan'})
 save(at/'handoff.json',{'mechanical_task_id':TASK,'packages':packages,'all_A_judgments_reading_claims_and_signature_fields_blank':True,'no_receipt_or_acceptance_from_templates':True});files_lock(at)
 rows.sort(key=lambda r:(r['created_at'],r['receipt_id']));write_tsv(out/'completed-receipts-supplement-6C.tsv',list(baseline[0]),rows)
 vp=out/'validation-current12.tsv';write_tsv(vp,list(baseline[0]),sorted(deps+rows,key=lambda r:(r['created_at'],r['receipt_id'])))
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['receipt_count']==12 and result['accepted_chains']==0
 assert all(sha(ROOT/x)==h for x,h in before.items())
 savejl(out/'source-target-hash-manifest.jsonl',maps)
 save(out/'receipt-and-mapping-qa.json',{'actual_source_C_locks':source_locks,'mapping_count':len(maps),'new_C_files':30,'already_formal_P_dependencies':6,'copy_hash_differences':0,'formal_conflicts':0,'validation':{k:v for k,v in result.items() if k!='by_id'},'formal_before_after_hashes':before,'root_existing_reading_and_normal_results_reused':True})
 save(out/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'source_target_manifest':ref(out/'source-target-hash-manifest.jsonl'),'actual6C_supplement':ref(out/'completed-receipts-supplement-6C.tsv'),'A_template_lock':ref(at/'output-locks.json'),'baseline':ref(baselinepath),'packages':packages,'validation':'12 actual rows valid,0 errors,0 accepted chains; six P dependencies already exist and are not supplement.','no_guard_or_formal_write_or_new_ID_or_future_A':True,'other_deliveries_unchanged':True,'timestamp_basis':'Actual locked primary file last-write UTC, not invented completion','script':ref(Path(__file__))});files_lock(out)
 print(json.dumps({'root':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'handoff_sha256':sha(out/'handoff.json'),'receipt_sha256':sha(out/'completed-receipts-supplement-6C.tsv'),'mapping_sha256':sha(out/'source-target-hash-manifest.jsonl'),'A_template_lock_sha256':sha(at/'output-locks.json'),'mappings':len(maps),'items':1090}),flush=True)

if __name__=='__main__':main()
