"""Exact seven completed C deliveries and blank standard A skeletons; no guard."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,BASE,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

OUT=W/'current7C-receipt-archive-v36-20261018'
SRC=ROOT/'build/cli-construction/m3-final-m2-three-counter-resume-astra-20261018'
BASELINE=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v40.tsv'
DELIVERIES=[
 ('job-01/abilities','594B6373AD98BA67C9028E3199E622A10D41A5D3815DAE7397C20CFA3437414F','01a14c1d-93ee-72b1-bd0b-dfb2f4cd174f',171),
 ('job-01/artifacts','ABFBFDBFD7165029E54A3DDB7F2DE9D9B5424ACC17B5D4FDA6B83B36329D425E','01a14c1d-93ee-72b1-bd0b-dfb2f4cd174f',316),
 ('job-01/species','34D1DCE200077B7259F9E945A7B63F0047C8CDDB5182E0EA6F7B98F5549CC864','01a14c1d-93ee-72b1-bd0b-dfb2f4cd174f',106),
 ('job-02/ALLUSIONS','EF1A3A69CCE1654E789DC4FBD053363C64BF7269495FDBF229452573784FCB71','01a14c1d-9407-7af2-950c-716e9d869db7',174),
 ('job-02/TECHNIQUES','3EDCF75E6C9C1E6925A4752220CBD95768D2B8B0F3C5061A2F270A0338A7EBC6','01a14c1d-9407-7af2-950c-716e9d869db7',445),
 ('job-03/0080','86D990043E776927A65A94451989D6EC1D1459D6DAFA6DB92CEF0E27D279D2DE','01a14c1d-93f7-73b1-9b93-58ee9478bff9',280),
 ('job-03/persons','CF6B4D94A2E87411583518DD77E66764AC0E9782146F4391B9F7F22E5EA76C71','01a14c1d-93f7-73b1-9b93-58ee9478bff9',199),
]

def main():
 assert not OUT.exists()
 assert sha(BASELINE)=='A6C673BCBB3FA7ADA3BA10C40D4129D8EF169FC5F212AB9B3F0FDBCB9B285FEE'
 baseline=tsv(BASELINE);assert len(baseline)==105
 byid={r['receipt_id']:r for r in baseline}
 reservation={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')}
 formal_paths=[ROOT/'data/governance/task-receipts.tsv',ROOT/'scripts/novel_pipeline.py',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json']
 before={rel(p):sha(p) for p in formal_paths}
 candidate=OUT/'candidate-root';at=OUT/'A-mechanical-templates'
 maps=[];targets={};newrows=[];dependencies=[];packages=[];inputs=[];source_locks=[]
 def stage(p,target,h=None,purpose='Actual completed C, exact frozen bytes'):
  actual=sha(p);assert h is None or actual==h.upper()
  assert target.startswith('data/') and '..' not in Path(target).parts
  dst=candidate/target
  if target in targets:assert targets[target]==actual
  else:
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);assert sha(dst)==actual;targets[target]=actual
  existing=sha(ROOT/target) if (ROOT/target).is_file() else None
  assert existing in (None,actual),(target,'formal conflict')
  maps.append({'source_path':rel(p),'source_sha256':actual,'source_bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':target,'candidate_sha256':sha(dst),'formal_existing_sha256':existing,'root_action':'already-identical-do-not-overwrite' if existing else 'new-exact-byte-archive','purpose':purpose})
 for sub,ch,identity,count in DELIVERIES:
  folder=SRC/sub;cp=folder/'counter-review.json';assert sha(cp)==ch
  c=js(cp);assert c['counter_reviewer_task_id']==identity and c['context_policy']=='isolated-context'
  assert len(c['item_reviews'])==count and c['recommendation']=='accepted'
  p=ROOT/c['producer_output_path'];assert sha(p)==c['producer_output_sha256'];d=js(p)
  pr=byid[c['producer_receipt_id']];assert pr['output_sha256']==sha(p) and pr['scope_id']==c['batch_id']
  assert d['batch_id']==c['batch_id'] and d['subject_sha256']==c['subject_sha256'] and d['input_manifest_sha256']==c['input_manifest_sha256']
  assert identity!=d['producer_task_id']
  cr=reservation[(c['batch_id'],'counter-reviewer')];ar=reservation[(c['batch_id'],'adjudicator')]
  assert cr['reserved_receipt_id'] not in byid
  base=BASE+c['batch_id']+'.final-m2-20261015-counter'
  assert cr['future_output_path']==base+'/counter-review.json'
  lp=folder/'output-locks.json';lock=js(lp);copied=[]
  for r in lock['files']:
   src=next((x for x in (ROOT/r['path'],folder/r['path']) if x.is_file()),None)
   assert src is not None and sha(src)==r['sha256'].upper() and src.stat().st_size==r['bytes']
   stage(src,base+'/'+src.name,r['sha256']);copied.append(ref(src))
  stage(lp,base+'/output-locks.json');source_locks.append({'lock':ref(lp),'outputs':len(copied),'root_read_and_normal_check_reused':True})
  assert len(copied)==(5 if sub.startswith('job-01/') else 4)
  stage(ROOT/pr['output_path'],pr['output_path'],pr['output_sha256'],'Already formal actual P dependency for bounded receipt validation; no overwrite')
  dependencies.append(pr)
  newrows.append({'receipt_id':cr['reserved_receipt_id'],'task_id':identity,'role':'counter-reviewer','stage':'M3','scope_id':c['batch_id'],'input_sha256':sha(p),'output_path':base+'/counter-review.json','output_sha256':ch,'review_of_receipt_id':pr['receipt_id'],'context_policy':c['context_policy'],'status':'completed','created_at':evidence_time(cp),'notes':'Actual completed isolated-context current C recommends precise P and final-M2 binding with no required repair; not A acceptance. Full original report/read-scope/chain retained. Frozen primary file last-write UTC is observed evidence creation; root alone archives/registers.'})
  ci={r['item_id']:n for n,r in enumerate(c['item_reviews'])};assert len(ci)==count and set(ci)=={r['item_id'] for r in d['item_records']}
  items=[]
  for n,r in enumerate(d['item_records']):
   review=c['item_reviews'][ci[r['item_id']]];assert r['item_subject_sha256']==review['item_subject_sha256']
   items.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['exact_current_projection']['item']['canonical_owner_id'],'disposition':None,'reason':None,'current_P_pointer':'/item_records/'+str(n),'current_C_pointer':'/item_reviews/'+str(ci[r['item_id']]),'inherited_P_C_use_and_condition_references':{'producer_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','counter_inherited_C_reference':copy.deepcopy(review.get('inherited_counter_review_ref')),'counter_inherited_A_reference':copy.deepcopy(review.get('inherited_adjudication_ref'))},'mechanical_status':'Exact current P/C identifiers and references only; no A decision or reading claim.'})
  template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':c['batch_id'],'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['reserved_receipt_id'],'review_output_sha256':ch,'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'disposition':None,'item_adjudications':items,'adjudicator_task_id':None,'context_policy':None,'reading_scope':None,'overall_reason':None,'mechanical_template':{'task_id':TASK,'intended_actual_A_task_id':None,'reserved_A_receipt_id_only':ar['reserved_receipt_id'],'not_an_A_output_or_signature':True,'instructions':'Root transfers to its actual independent A. A fills its own identity, full-context responsibility, actual read scope, dispositions and reasons, then freezes exact output. Null values are intentionally not valid final decisions. Prior whole effective judgments and limits remain attributed to original authors; no newly claimed reading has been inserted.'},'current_locked_P':ref(p),'current_locked_C':ref(cp),'current_P_formal_target':pr['output_path'],'current_C_formal_target':base+'/counter-review.json','current_C_report':ref(folder/'review.md'),'current_C_reading_scope':ref(folder/'reading-scope.md'),'current_C_input_lock':ref(folder/'input-locks.json'),'current_C_output_lock':ref(lp),'inherited_chain_from_actual_C':copy.deepcopy(c.get('inheritance_assets')),'inherited_attachment_bindings':copy.deepcopy(c.get('inherited_attachment_bindings')),'complete_literary_evidence_archive':copy.deepcopy(c.get('complete_literary_evidence_archive'))}
  name=c['batch_id'].split('-20261011-')[1].lower();tp=at/name/'adjudication.template.json';save(tp,template)
  packages.append({'batch_id':c['batch_id'],'items':count,'template':ref(tp),'actual_P':ref(p),'actual_C':ref(cp),'reserved_C_receipt_id':cr['reserved_receipt_id'],'reserved_A_receipt_id':ar['reserved_receipt_id']})
  inputs.extend([ref(p),ref(cp),ref(lp),ref(folder/'input-locks.json')])
 assert len(newrows)==7 and sum(x['items'] for x in packages)==1691
 save(at/'input-locks.json',{'files':inputs,'boundary':'Exact current P/C and existing direct locks only; root normal literary reading/checks reused, no historical recursive reread'})
 save(at/'handoff.json',{'mechanical_task_id':TASK,'packages':packages,'all_A_judgments_identity_context_and_reading_claims_blank':True,'actual_A_assigned_by_root_only':True,'no_receipts_or_acceptance_created_by_templates':True,'contract_reference':'scripts/novel_pipeline.py existing M3_N2N4_ADJUDICATION_REQUIRED_KEYS / M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS','contract_code_observed':ref(ROOT/'scripts/novel_pipeline.py')});files_lock(at)
 newrows.sort(key=lambda r:(r['created_at'],r['receipt_id']));write_tsv(OUT/'completed-receipts-supplement-7C.tsv',list(baseline[0]),newrows)
 vp=OUT/'validation-current14.tsv';write_tsv(vp,list(baseline[0]),sorted(dependencies+newrows,key=lambda r:(r['created_at'],r['receipt_id'])))
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['receipt_count']==14 and result['accepted_chains']==0
 assert all(sha(ROOT/p)==h for p,h in before.items())
 savejl(OUT/'source-target-hash-manifest.jsonl',maps)
 save(OUT/'mapping-and-receipt-qa.json',{'actual_C_source_locks':source_locks,'mapping_count':len(maps),'unique_candidate_files':len(targets),'copy_hash_differences':0,'formal_target_conflicts':0,'standard_receipt_validation':{k:v for k,v in result.items() if k!='by_id'},'validation_scope':'Only seven actual C plus seven already formal P dependencies; not a new full-registry/final54 validation or guard.','formal_before_after_hashes':before,'observed_timestamp_basis':'Locked primary output filesystem last-write UTC, not invented completion or future time'})
 save(OUT/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'actual7C_receipt_supplement':ref(OUT/'completed-receipts-supplement-7C.tsv'),'source_target_manifest':ref(OUT/'source-target-hash-manifest.jsonl'),'unique_mappings':len(maps),'hash_differences':0,'actual_baseline_v40':ref(BASELINE),'separate_four_P_increment':ref(W/'current4P-receipt-archive-v35-20261018/completed-receipts-supplement-4P.tsv'),'root_total_if_both_increments_appended_to_v40':116,'A_templates_output_lock':ref(at/'output-locks.json'),'scope':'Seven completed C: ABILITIES/ARTIFACTS/SPECIES/ALLUSIONS/TECHNIQUES/0080/PERSONS; 1691 blank A item_adjudications.','no_future_A_or_acceptance_or_new_number':True,'validation':'14 actual rows valid, 0 errors, 0 accepted chains; 7 P rows are pre-existing dependencies, not new receipts.','no_guard_or_formal_write':True,'existing_14_and_4P_deliveries_unchanged':True,'not_final54_transaction':'Historical prepared rows plus supplements are not the final54 m3-assemble incoming; root uses actual complete final chains only.','script':ref(Path(__file__))});files_lock(OUT)
 print(json.dumps({'root':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'seven_C_receipt_sha256':sha(OUT/'completed-receipts-supplement-7C.tsv'),'source_target_manifest_sha256':sha(OUT/'source-target-hash-manifest.jsonl'),'A_template_lock_sha256':sha(at/'output-locks.json'),'mappings':len(maps),'items':1691,'validation_valid':result['valid']}),flush=True)

if __name__=='__main__':main()
