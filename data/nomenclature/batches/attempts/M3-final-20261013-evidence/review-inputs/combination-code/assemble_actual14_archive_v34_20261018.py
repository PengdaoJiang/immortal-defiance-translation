"""Archive only the twelve completed P and two completed C received by root."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,OUT,NAMES,PC,CR,V39,PREFIX,BASE,CH,TASK,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

def main():
 assert not OUT.exists();assert sha(V39)=='DA7A78D532CE948CF1550FF1A0505788CCD552E681FD4F694A3AFF065E918034'
 baseline=tsv(V39);assert len(baseline)==91
 formal=ROOT/'data/governance/task-receipts.tsv';assert sha(formal)=='C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444'
 before_formal={rel(p):sha(p) for p in [formal,ROOT/'scripts/novel_pipeline.py',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json']}
 reservations=tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv');reservation={(r['batch_id'],r['role']):r for r in reservations}
 maps=[];targets={};locks=[];primary=[];row_bindings=[];candidate=OUT/'candidate-root'
 def stage(p,target,h=None,purpose='current frozen output'):
  actual=sha(p);assert h is None or actual==h.upper(),str(p);assert target.startswith('data/') and '..' not in Path(target).parts
  dst=candidate/target
  if target in targets:assert targets[target]==actual,(target,'conflicting exact target')
  else:
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);assert sha(dst)==actual;targets[target]=actual
  formal_target=ROOT/target;existing=sha(formal_target) if formal_target.is_file() else None;assert existing in (None,actual),(target,'existing formal bytes conflict')
  maps.append({'source_path':rel(p),'source_sha256':actual,'source_bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':target,'candidate_sha256':sha(dst),'formal_existing_sha256':existing,'root_action':'already-identical-do-not-overwrite' if existing else 'new-exact-byte-archive','purpose':purpose})
  return dst
 def lock_entries(folder,expected):
  lp=folder/'output-locks.json';assert sha(lp)==expected;d=js(lp);result=[]
  for r in d['files']:
   p=next((p for p in (ROOT/r['path'],folder/r['path']) if p.is_file()),None);assert p is not None and sha(p)==r['sha256'].upper();assert p.stat().st_size==r['bytes'];result.append((p,r))
  locks.append({'path':rel(lp),'sha256':sha(lp),'output_count':len(result),'read_boundary':'Root already completed substantive reading and normal checks; here only exact outgoing bytes/mapping are checked. Upstream input locks are copied, not recursively reread.'});return result
 name_locks={'0080':'4298EA5AC40AAE493C2DFEB04BA8F21FE928CCBC972F1E1BABBDEE6788BA86C3','persons':'441A7D75E4AD1D8437F2CCC36A5FD939089E8F2C230FAAD694CEE74753F25568','titles':'A442383685C71E86DF7955836C12116D2FE0D5259AC4AB932258A6DA38523938','organizations':'D4A7C2E6A396F50BC107FE1C274143A1CCEB3BFF3C6423109C18B2CE32C2EF5D'}
 for name,h in name_locks.items():
  folder=NAMES/name;entries=lock_entries(folder,h);p=next(p for p,r in entries if p.name.endswith('.producer.json'));d=js(p);base=BASE+d['batch_id']+'.final-m2-20261015';assert d['producer_task_id']=='/root/m3_p_names_titles'
  for src,r in entries:
   if src==p:target=base+'.producer.json'
   elif src.name=='producer-confirmation.md':target=d['producer_confirmation']['confirmation_formal_target_path'];assert sha(src)==d['producer_confirmation']['confirmation_sha256']
   else:target=base+'/producer-evidence/'+src.name
   stage(src,target,r['sha256'])
  stage(folder/'output-locks.json',base+'/producer-evidence/output-locks.json',h)
  primary.append((p,base+'.producer.json','producer',d))
 for job,h,expected in [('job-01','50FFF0F47555B0CA1F6E285810E65AB4721D19D07016D6F43A6F4B5ACFE1072D','01a13f7a-5be2-7552-b9d0-b235f6dc40f2'),('job-02','59FA7022EEDB79CDF301DE2C7831554EBC948A876209AD3E6E313EF47A497EB6','01a13f7a-5bf7-7963-9a3c-e1e18f1bfc1e')]:
  folder=PC/job;entries=lock_entries(folder,h);group='CULTURE-OTHER-ALLUSIONS-TECHNIQUES' if job=='job-01' else '0079-ABILITIES-ARTIFACTS-SPECIES';evidence=BASE+PREFIX+group+'.final-m2-20261015-producer-evidence'
  with (folder/'stdout.jsonl').open(encoding='utf-8-sig') as stream:
   identity=next(json.loads(line) for line in stream if json.loads(line).get('type')=='thread.started')
  assert identity['thread_id']==expected
  save(OUT/'runtime-identity-evidence'/f'{job}.json',{'source_path':rel(folder/'stdout.jsonl'),'scope':'Exact first thread.started event only; host log is not literary evidence and is not repackaged','exact_event':identity})
  docs=[]
  for src,r in entries:
   if src.is_relative_to(folder/'installation-root'):target=src.relative_to(folder/'installation-root').as_posix()
   else:target=evidence+'/'+src.relative_to(folder).as_posix()
   stage(src,target,r['sha256'])
   if src.name.endswith('.producer.json'):
    d=js(src);assert d['producer_task_id']==expected;primary.append((src,target,'producer',d));docs.append(d)
  stage(folder/'output-locks.json',evidence+'/output-locks.json',h)
  if job=='job-02':
   # The actual locked delivery expressly incorporates these unchanged copies.
   for d in docs:
    for a in d['attachments']:
     src=folder/'installation-root'/a['formal_target_path'];assert src.is_file();stage(src,a['formal_target_path'],a['sha256'],'Unchanged attachment expressly incorporated by actual species P output-lock; normal delivery result reused')
 for name,(ch,cl) in CH.items():
  folder=CR/name;entries=lock_entries(folder,cl);base=BASE+PREFIX+name.upper()+'.final-m2-20261015-counter'
  for src,r in entries:stage(src,base+'/'+src.name,r['sha256'])
  stage(folder/'output-locks.json',base+'/output-locks.json',cl);p=folder/'counter-review.json';assert sha(p)==ch;d=js(p);assert d['counter_reviewer_task_id']=='01a13f80-02bf-79e3-a875-21fc57a013bd';primary.append((p,base+'/counter-review.json','counter-reviewer',d))
 assert len(primary)==14 and len([p for p in primary if p[2]=='producer'])==12
 oldids={r['receipt_id'] for r in baseline};newrows=[];validation_dependencies=[]
 unsigned={r['batch_id']:r for r in js(W/'standard-packages-final-m2-v32/qa.json')['packages']}
 for p,target,role,d in primary:
  res=reservation[(d['batch_id'],role)];rid=res['reserved_receipt_id'];assert rid not in oldids and res['future_output_path']==target
  if role=='producer':
   expected=unsigned[d['batch_id']];assert d['subject_sha256']==expected['subject_sha256'] and d['input_manifest_sha256']==expected['input_manifest_sha256']
   confirm=d.get('producer_confirmation') or d.get('actual_producer_confirmation') or d.get('current_producer_confirmation');assert confirm
   context=d.get('context_policy') or confirm['context_policy'];assert context=='full-context'
   row={'receipt_id':rid,'task_id':d['producer_task_id'],'role':role,'stage':'M3','scope_id':d['batch_id'],'input_sha256':d['input_manifest_sha256'],'output_path':target,'output_sha256':sha(p),'review_of_receipt_id':'','context_policy':context,'status':'completed','created_at':evidence_time(p),'notes':'Actual current P completed exact final-M2 binding and inherited full effective literary content/uses/limits; original authors and context boundaries retained. Source frozen-output last-write UTC records evidence creation. Archive preparation only; distinct C/A and formal installation remain required.'}
  else:
   upstream=next(r for r in baseline if r['receipt_id']==d['producer_receipt_id']);assert upstream['output_sha256']==d['producer_output_sha256'] and upstream['scope_id']==d['batch_id']
   pp=ROOT/upstream['output_path'];assert sha(pp)==upstream['output_sha256'];stage(pp,upstream['output_path'],upstream['output_sha256'],'Already formal P dependency for private existing receipt validator only; do not overwrite')
   validation_dependencies.append(upstream)
   row={'receipt_id':rid,'task_id':d['counter_reviewer_task_id'],'role':role,'stage':'M3','scope_id':d['batch_id'],'input_sha256':d['producer_output_sha256'],'output_path':target,'output_sha256':sha(p),'review_of_receipt_id':d['producer_receipt_id'],'context_policy':d['context_policy'],'status':'completed','created_at':evidence_time(p),'notes':'Actual independent current C supports precise P binding/inheritance with no rework; not A acceptance. Complete review/read-scope and historical responsibility retained. Source frozen-output last-write UTC records evidence creation; root alone archives/registers.'}
  newrows.append(row);row_bindings.append({'receipt_id':rid,'actual_source':ref(p),'formal_target_path':target,'actual_identity':row['task_id'],'timestamp_basis':'Source locked primary output filesystem last-write UTC; observed evidence creation, not an ETA or invented completion time','observed_source_mtime_utc':row['created_at'],'no_future_A_or_receipt':True})
 newrows.sort(key=lambda r:(r['created_at'],r['receipt_id']));write_tsv(OUT/'completed-receipts-supplement-14.tsv',list(baseline[0]),newrows)
 validation_rows=sorted(validation_dependencies+newrows,key=lambda r:(r['created_at'],r['receipt_id']));vp=OUT/'validation-current16.tsv';write_tsv(vp,list(baseline[0]),validation_rows)
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['receipt_count']==16 and result['accepted_chains']==0
 assert all(sha(ROOT/p)==h for p,h in before_formal.items())
 savejl(OUT/'source-target-hash-manifest.jsonl',maps);save(OUT/'actual-receipt-bindings.json',{'base':ref(V39),'base_rows':91,'actual_new_rows':row_bindings,'supplement_only':True,'root_merge_expected_rows':105,'formal3402_and_v39_unchanged':True,'not_m3_assemble_input':'The v39 historical preparation plus this supplement is not the final54 incoming transaction. Only actual final18 complete chains go to m3-assemble after root-managed history lifecycle.'})
 save(OUT/'input-output-mapping-qa.json',{'mechanical_task_id':TASK,'actual_source_output_locks':locks,'source_target_mappings':len(maps),'unique_candidate_files':len(targets),'copy_hash_differences':0,'formal_target_conflicts':0,'receipt_validation':{k:v for k,v in result.items() if k!='by_id'},'validation_scope':'Existing standard receipt validator only,16 actual rows comprising14 supplement plus2 already-formal P dependencies. Existing valid v39/91 rows/14 old accepted chains reused, not revalidated as a new final transaction. No M2/M3 guard or literature adjudication.','formal_before_after_hashes':before_formal,'old_P_and_C_bytes_never_rewritten':True})
 save(OUT/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'source_target_manifest':ref(OUT/'source-target-hash-manifest.jsonl'),'actual14_receipt_supplement':ref(OUT/'completed-receipts-supplement-14.tsv'),'existing_v39':ref(V39),'scope':'12 completed current P: names4,culture4,species4;2 completed current C:PLACES/WANGLIN. No future A.','standard_receipt_validation':'16 actual rows valid,0 accepted chains in bounded validation,0 errors;2 P rows are existing formal dependencies not new supplement rows.','normal_existing_results_reused':True,'formal_write_or_guard':False,'new_number_allocation':False,'all_7101_7154_reserved_identity_mapping_preserved':True,'next':'Root copies exact mapped bytes and appends14 actual rows to existing preparation; historical preparation must not be passed wholesale as final54 m3-assemble input. Current A remains assigned actual A work, not pre-accepted.','script':ref(Path(__file__))});files_lock(OUT)
 print(json.dumps({'candidate_root':str(candidate),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'supplement_sha256':sha(OUT/'completed-receipts-supplement-14.tsv'),'manifest_sha256':sha(OUT/'source-target-hash-manifest.jsonl'),'mapping_count':len(maps),'unique_files':len(targets),'standard_receipt_validation_valid':result['valid']}),flush=True)

if __name__=='__main__':main()
