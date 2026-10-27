"""Direct four-P asset archive and two real A receipt increments; no formal writes."""
import json,shutil,sys
from pathlib import Path
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,BASE,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock

def copier(out):
 candidate=out/'candidate-root';maps=[];targets={}
 def stage(src,target,expected,purpose):
  assert target.startswith('data/') and '..' not in Path(target).parts
  h=sha(src);assert h==expected.upper(),str(src)
  if target in targets:
   assert targets[target]==h;return
  dest=candidate/target;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);assert sha(dest)==h
  existing=sha(ROOT/target) if (ROOT/target).is_file() else None;assert existing in (None,h),(target,'conflicting formal bytes')
  targets[target]=h
  maps.append({'source_path':rel(src),'source_sha256':h,'source_bytes':src.stat().st_size,'candidate_local_path':rel(dest),'formal_target_path':target,'candidate_sha256':sha(dest),'formal_existing_sha256':existing,'root_action':'already-identical-do-not-overwrite' if existing else 'new-exact-byte-archive','purpose':purpose})
 return candidate,maps,stage

def assets():
 out=W/'current4P-direct-assets-v37-20261018';assert not out.exists()
 candidate,maps,stage=copier(out);inputs=[];summary=[]
 expected={'0078':'40F771FC8945E16F997A1D27CB0EEEC772D1552B77771F20106C69B24C04E666','FORMATIONS':'BB457C31392A6ECAC447BF7488E28A1B57CC27CDB3C07E82703198732C12145B','MATERIALS':'A816DB5E09016434E7BA85CDB3104970909A2AD1AF0A2457EEC0BF8C4FB690F5','MEASURES':'F8119175B3B1BDAADAABBF99541C4DE607086F8E54E3B611E9194093558CBA6F'}
 for scope,h in expected.items():
  p=ROOT/(BASE+'M3-N2N4-20261011-'+scope+'.final-m2-20261015.producer.json');assert sha(p)==h;d=js(p);inputs.append(ref(p));count=0
  for a in d['attachments']:
   src=ROOT/a['candidate_local_path'];assert src.stat().st_size==a['bytes']
   stage(src,a['formal_target_path'],a['sha256'],'Direct attachment expressly bound by actual current P; original current/history distinction remains unchanged');count+=1
  im=d['input_manifest'];assert im['formal_target_path'] in {a['formal_target_path'] for a in d['attachments']}
  a=d['complete_literary_evidence_archive'];stage(ROOT/a['candidate_local_path'],a['formal_target_path'],a['sha256'],'Shared explicitly bound archive index only; underlying frozen archive payload installation is separately required and not asserted here')
  summary.append({'batch_id':d['batch_id'],'direct_attachment_count':count,'input_manifest_already_in_direct_list':True,'current_subject_sha256':d['subject_sha256'],'current_input_manifest_sha256':d['input_manifest_sha256']})
 assert sum(x['direct_attachment_count'] for x in summary)==126 and len(maps)==127
 savejl(out/'source-target-hash-manifest.jsonl',maps)
 save(out/'input-locks.json',{'files':inputs,'scope':'Only four current exact signed P and each explicitly declared direct attachment; no full history traversal'})
 save(out/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'source_target_manifest':ref(out/'source-target-hash-manifest.jsonl'),'packages':summary,'exact_direct_attachments':126,'shared_archive_index':1,'copy_hash_differences':0,'formal_conflicts':0,'literary_or_subject_or_signature_changes':False,'not_a_complete_archive_installation':'The referenced shared archive-index-v35 is staged intact. No underlying archive-v36 full-payload scan/copy is claimed. Root must retain/use the existing immutable evidence-archive-v36 installation-root and output-lock for that separate required archive installation.','existing_full_archive_entry':{'installation_root':rel(W/'evidence-archive-v36/installation-root'),'output_lock':ref(W/'evidence-archive-v36/output-locks.json')},'no_guard_receipts_or_formal_write':True,'script':ref(Path(__file__))});files_lock(out)
 print(json.dumps({'direct_assets_root':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'handoff_sha256':sha(out/'handoff.json'),'mapping_sha256':sha(out/'source-target-hash-manifest.jsonl'),'mappings':len(maps)}),flush=True)

def actual2A():
 out=W/'current2A-receipt-archive-v38-20261018';assert not out.exists()
 candidate,maps,stage=copier(out)
 basepath=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v40.tsv';assert sha(basepath)=='A6C673BCBB3FA7ADA3BA10C40D4129D8EF169FC5F212AB9B3F0FDBCB9B285FEE'
 baseline=tsv(basepath);byid={r['receipt_id']:r for r in baseline}
 reservations={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')}
 sources=ROOT/'build/native-construction/m3-final-places-wanglin-a-20261018'
 locks={'places':('5D51D8E39A0EA75C19ACFA3E560464B22345419F52C588A9F9EAF96D06CF4E28','74A7DC9840761E6688103EE170F138F9073C5E2E53B06A09F704256F14E99BE2',369),'wanglin':('767BA25060238D8A63AD8A28ADFFCF060A135A7B6DF1E7E5991F94D18D17EE51','574888EE42FD2664DB2C18063F64D4FF66EACD5B76BFA6FE0AF667BA4D0EFC2E',15)}
 newrows=[];deps=[];directlocks=[]
 for scope,(h,lh,count) in locks.items():
  folder=sources/scope;p=folder/'adjudication.json';lp=folder/'output-locks.json';assert sha(p)==h and sha(lp)==lh;d=js(p)
  assert d['adjudicator_task_id']=='/root/m3_final_places_wanglin_a_20261018' and d['context_policy']=='full-context' and d['disposition']=='accepted' and len(d['item_adjudications'])==count
  pr=byid[d['producer_receipt_id']];cr=byid[d['review_receipt_id']];assert cr['review_of_receipt_id']==pr['receipt_id'] and pr['output_sha256']==d['producer_output_sha256'] and cr['output_sha256']==d['review_output_sha256']
  assert len({pr['task_id'],cr['task_id'],d['adjudicator_task_id']})==3
  currentp=js(ROOT/pr['output_path']);currentc=js(ROOT/cr['output_path']);assert currentp['subject_sha256']==d['subject_sha256']==currentc['subject_sha256'] and currentp['input_manifest_sha256']==d['input_manifest_sha256']==currentc['input_manifest_sha256']
  ar=reservations[(d['batch_id'],'adjudicator')];assert ar['reserved_receipt_id'] not in byid
  target=ar['future_output_path'];foldertarget=str(Path(target).parent).replace('\\','/');assert target.endswith('/adjudication.json')
  lock=js(lp);assert len(lock['files'])==6
  for r in lock['files']:
   src=ROOT/r['path'];assert src.stat().st_size==r['bytes'];stage(src,foldertarget+'/'+src.name,r['sha256'],'Actual accepted full-context A original frozen output; no mechanical rewriting or new literary review')
  stage(lp,foldertarget+'/output-locks.json',lh,'Actual A output lock original bytes');directlocks.append(ref(lp))
  for row in (pr,cr):stage(ROOT/row['output_path'],row['output_path'],row['output_sha256'],'Already formal P/C validation dependency; not a new receipt or overwrite');deps.append(row)
  newrows.append({'receipt_id':ar['reserved_receipt_id'],'task_id':d['adjudicator_task_id'],'role':'adjudicator','stage':'M3','scope_id':d['batch_id'],'input_sha256':cr['output_sha256'],'output_path':target,'output_sha256':h,'review_of_receipt_id':cr['receipt_id'],'context_policy':d['context_policy'],'status':'accepted','created_at':evidence_time(p),'notes':'Actual distinct full-context A accepted accurate final-M2 P/C and inherited whole effective literary content, uses, voices, limits and original unresolved boundaries without repair. Root read report/confirmation and reused 6-output normal checks. Frozen primary last-write UTC is evidence creation. Exact archive/receipt preparation only, not project acceptance or formal installation.'})
 newrows.sort(key=lambda r:(r['created_at'],r['receipt_id']));write_tsv(out/'completed-receipts-supplement-2A.tsv',list(baseline[0]),newrows)
 vp=out/'validation-current6.tsv';write_tsv(vp,list(baseline[0]),sorted(deps+newrows,key=lambda r:(r['created_at'],r['receipt_id'])))
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(vp,workspace_root=candidate);assert result['valid'],result['errors'];assert result['receipt_count']==6 and result['accepted_chains']==2
 savejl(out/'source-target-hash-manifest.jsonl',maps)
 save(out/'receipt-and-mapping-qa.json',{'actual_A_output_locks':directlocks,'exact_mappings':len(maps),'new_A_files':14,'already_formal_PC_dependencies':4,'hash_differences':0,'formal_conflicts':0,'standard_receipt_validation':{k:v for k,v in result.items() if k!='by_id'},'scope':'Six actual rows only, two genuine accepted P/C/A chains. No full-history registry, no M2/M3 public guard, no fourth literary adjudication.'})
 save(out/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'actual2A_receipt_supplement':ref(out/'completed-receipts-supplement-2A.tsv'),'source_target_manifest':ref(out/'source-target-hash-manifest.jsonl'),'actual_A_task_id':'/root/m3_final_places_wanglin_a_20261018','actual_A_receipt_ids':[r['receipt_id'] for r in newrows],'standard_receipt_validation':'6 actual rows,2 accepted chains,0 errors;4 P/C dependency rows already exist and are not supplement.','root_total_if_v41_plus_seven_C_plus_two_A':118,'no_future_receipts_or_new_ID':True,'no_guard_or_formal_write':True,'original_A_bytes_and_authorship_unchanged':True,'project_acceptance_not_claimed':True,'timestamp_basis':'Actual frozen primary file last-write UTC; no invented timestamp','script':ref(Path(__file__))});files_lock(out)
 print(json.dumps({'actual2A_root':rel(out),'output_lock_sha256':sha(out/'output-locks.json'),'handoff_sha256':sha(out/'handoff.json'),'receipt_sha256':sha(out/'completed-receipts-supplement-2A.tsv'),'mapping_sha256':sha(out/'source-target-hash-manifest.jsonl'),'mappings':len(maps),'accepted_chains':result['accepted_chains']}),flush=True)

if __name__=='__main__':
 before={p:sha(ROOT/p) for p in ('data/governance/task-receipts.tsv','scripts/novel_pipeline.py','data/editorial/m2-chinese-nomenclature-snapshot.json')}
 assets();actual2A()
 assert all(sha(ROOT/p)==h for p,h in before.items())
