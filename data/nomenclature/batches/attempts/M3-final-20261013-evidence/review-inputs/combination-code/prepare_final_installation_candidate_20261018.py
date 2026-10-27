"""One final mechanical installation candidate. No guard, assembly, or formal write."""
import argparse,copy,json,shutil,sys
from pathlib import Path
from assemble_four_assets_and_actual2A_v37_v38_20261018 import copier
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,ref,evidence_time
from prepare_use_association import sha,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline
from pipeline_governance import validate_task_receipts

OUT=W/'final-installation-candidate-20261018'
BASE=W/'all-scopes-v30/candidate-root'
PREP=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v44.tsv'
RUN='build/cli-construction/m3-final-repairs-responsibility-six-adjudication-astra-20261018/'
SEVEN=[
 (RUN+'job-01/0078','1E4EC7984E46F836EDFC44AB53C3B2E48F3CB1BA5AF927B0D6B7B64ABB53B67F','01a14c2f-00e7-77b3-969e-a51349dc7796',18),
 (RUN+'job-01/materials','95810CE451F582C40CE87CA989F61DD975BEEC97134F549F1E368ED26F60B259','01a14c2f-00e7-77b3-969e-a51349dc7796',146),
 (RUN+'job-01/titles','0782A8F2DAFA08687FBA8F67F23B19A7951BDD77A58BD9F6FB2840E45403497F','01a14c2f-00e7-77b3-969e-a51349dc7796',343),
 (RUN+'job-02/OTHER','C7478C1D40EB67FEB5F88A8C6C4AE1B8A19371EFEBAEFB715D8D8282EC7C60A7','01a14c2f-00de-77b0-981c-289b61d7670c',129),
 (RUN+'job-02/CULTURE','7220D72B851246650E8701C19F8FCE5690A14FA0E53CD5B70D92E12B872C1910','01a14c2f-00de-77b0-981c-289b61d7670c',206),
 (RUN+'job-02/ORGANIZATIONS','3B7B6E58DB8243136CFA029FB60842434FB2F14269D8E47FB8B841E1A0E2755F','01a14c2f-00de-77b0-981c-289b61d7670c',248),
 ('build/native-construction/m3-final-formations-measures-a-20261018/formations','DDBFD05B40BE07DD63A0BA0D42C880389823C46082E1219BB8DC53307D4DEFC5','/root/m3_final_places_wanglin_a_20261018',78),
]

def loaded():
 assert sha(PREP)=='7207D477343EA99361AD22ABAC6738D91EA09C8A2F4F8BEF1CF80706814E9FE9'
 rows=tsv(PREP);assert len(rows)==135
 formal=tsv(ROOT/'data/governance/task-receipts.tsv');assert len(formal)==3402
 rr=tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')
 return rows,{r['receipt_id']:r for r in rows},formal,rr

def received_A(folder,h,identity,count,byid,reserves,stage):
 ap=folder/'adjudication.json';assert sha(ap)==h;d=js(ap)
 assert d['adjudicator_task_id']==identity and d['context_policy']=='full-context' and d['disposition']=='accepted' and len(d['item_adjudications'])==count
 pr=byid[d['producer_receipt_id']];cr=byid[d['review_receipt_id']]
 assert cr['review_of_receipt_id']==pr['receipt_id'] and cr['output_sha256']==d['review_output_sha256'] and pr['output_sha256']==d['producer_output_sha256']
 assert len({identity,pr['task_id'],cr['task_id']})==3
 rid=reserves[(d['batch_id'],'adjudicator')];assert rid['reserved_receipt_id'] not in byid
 target=rid['future_output_path'];dest=Path(target).parent.as_posix();lp=folder/'output-locks.json';ld=js(lp)
 for r in ld['files']:
  p=next((x for x in (ROOT/r['path'],folder/r['path']) if x.is_file()),None);assert p is not None and p.stat().st_size==r['bytes'];stage(p,dest+'/'+p.name,r['sha256'],'New actual full-context A original frozen output')
 stage(lp,dest+'/output-locks.json',sha(lp),'Actual A output lock original bytes')
 if (folder/'freeze-confirmation.md').is_file():stage(folder/'freeze-confirmation.md',dest+'/freeze-confirmation.md',sha(folder/'freeze-confirmation.md'),'Actual separate author freeze confirmation, preserved unchanged')
 return {'receipt_id':rid['reserved_receipt_id'],'task_id':identity,'role':'adjudicator','stage':'M3','scope_id':d['batch_id'],'input_sha256':cr['output_sha256'],'output_path':target,'output_sha256':h,'review_of_receipt_id':cr['receipt_id'],'context_policy':'full-context','status':'accepted','created_at':evidence_time(ap),'notes':'Actual distinct full-context A accepted exact current P/C, final-M2 binding and bounded successors; complete effective prior reasoning, actual uses, voices, conditions and limits inherited with original authorship. Root read full report/read scope and checked normal outputs. Locked primary last-write UTC observes evidence creation. No M3 PROJECT acceptance or formal installation claimed by assembler.'},ref(lp)

def prepare():
 assert not OUT.exists();rows,byid,formal,rr=loaded();reserves={(r['batch_id'],r['role']):r for r in rr}
 archive,maps,stage=copier(OUT/'archive')
 new=[];locks=[]
 for path,h,identity,count in SEVEN:
  r,lk=received_A(ROOT/path,h,identity,count,byid,reserves,stage);new.append(r);locks.append(lk)
 # Only known current locked installation tables are copied; no archive traversal.
 base_lock=js(W/'all-scopes-v30/output-locks.json');locked={r['path']:r for r in base_lock['files']};tablefiles=[]
 for group,names in (('nomenclature',pipeline.NOMENCLATURE_TABLE_SCHEMAS),('termbase',pipeline.TERMBASE_TABLE_SCHEMAS)):
  tablefiles.extend(f'{group}/{name}.tsv' for name in names)
 tablefiles+=['nomenclature/manifest.json','nomenclature/n0-inventory-coverage.tsv','research/sources.tsv'];tablefiles=sorted(set(tablefiles))
 copied=[]
 for name in tablefiles:
  p=BASE/name;assert sha(p)==locked[rel(p)]['sha256'];dest=OUT/'candidate-root'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);assert sha(dest)==sha(p);copied.append({'relative_path':name,'base':ref(p),'copied_sha256':sha(dest)})
 # Minimal lifecycle: only previously accepted complete triples are superseded.
 finalids={r['reserved_receipt_id'] for r in rr};history=[copy.deepcopy(r) for r in rows if r['stage']=='M3' and r['receipt_id'] not in finalids];assert len(history)==86
 original={r['receipt_id']:copy.deepcopy(r) for r in history};closeids=set()
 for a in history:
  if a['role']=='adjudicator' and a['status']=='accepted':
   c=byid[a['review_of_receipt_id']];p=byid[c['review_of_receipt_id']];closeids.update((p['receipt_id'],c['receipt_id'],a['receipt_id']))
 assert len(closeids)==39
 changes=[]
 for r in history:
  if r['receipt_id'] in closeids:
   old=copy.deepcopy(r);r['status']='superseded';r['notes']+=' | Final-M2 current exact P/C/A successor closes this old acceptance lifecycle. Original literary decisions, uses, limits, identities, outputs and edges remain intact as inherited history; no new reading or retroactive acceptance is asserted.'
   changes.append({'receipt_id':r['receipt_id'],'before':{'status':old['status'],'notes':old['notes']},'after':{'status':r['status'],'notes':r['notes']}})
  assert all(r[k]==original[r['receipt_id']][k] for k in r if k not in ('status','notes'))
 write_tsv(OUT/'historical-receipts-86.tsv',list(rows[0]),history);savejl(OUT/'historical-lifecycle-status-notes-only.jsonl',changes)
 existing={r['receipt_id']:r for r in formal};dedup=[r for r in rows if r['stage']=='M2'];assert len(dedup)==3
 for r in dedup:
  assert r['receipt_id'] in existing and all(r[k]==existing[r['receipt_id']][k] for k in r if k not in ('status','notes'))
 assert not ({r['receipt_id'] for r in history}|finalids)&set(existing)
 previous_reservations=js(W/'receipt-reservations-2146-projects-20261015/reservations.json') if (W/'receipt-reservations-2146-projects-20261015/reservations.json').is_file() else None
 numbers={int(r['receipt_id'].split('-')[-1]) for r in formal+rows}|{int(r['reserved_receipt_id'].split('-')[-1]) for r in rr}|set(range(6001,6055))|set(range(6101,6134))|set(range(7001,7007))
 assert not {7201,7202,7203}&numbers
 save(OUT/'PROJECT-receipt-reservations.json',{'reservation_only':True,'stage':'M3','scope_id':'PROJECT','mechanical_allocator':TASK,'reserved_ids':{'producer':'RCP-20261018-7201','counter-reviewer':'RCP-20261018-7202','adjudicator':'RCP-20261018-7203'},'no_future_task_id_subject_artifact_or_receipt':True,'occurs_only_after_formal_projection':True,'checked_current_registry':ref(ROOT/'data/governance/task-receipts.tsv'),'checked_preparation':ref(PREP),'checked_package_reservations':ref(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv'),'other_known_reserved_number_ranges':['6001-6054','6101-6133','7001-7006']})
 save(OUT/'preparation-state.json',{'not_final_not_frozen':True,'missing_actual_A':'MEASURES','seven_actual_A_rows':new,'seven_actual_A_locks':locks,'archive_mappings':maps,'base_table_files':copied,'history_rows':86,'lifecycle_changed_rows':39,'unchanged_history_rows':47,'M2_already_formal_deduplicated':[r['receipt_id'] for r in dedup],'baseline':ref(PREP),'formal_observed':{p:sha(ROOT/p) for p in ('scripts/novel_pipeline.py','data/governance/task-receipts.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json')}})
 print(json.dumps({'prepared_root':rel(OUT),'actual_A_received':7,'not_final':True,'no_54_receipts_file':not (OUT/'candidate-root/receipts.tsv').exists(),'history':86,'lifecycle_rows':39,'table_files':len(copied)}),flush=True)

def finalize(measures_sha):
 assert measures_sha and not (OUT/'output-locks.json').exists();state=js(OUT/'preparation-state.json');rows,byid,formal,rr=loaded();reserves={(r['batch_id'],r['role']):r for r in rr}
 assert all(sha(ROOT/p)==h for p,h in state['formal_observed'].items())
 archive,maps,stage=copier(OUT/'archive')
 # Previously copied seven frozen outputs are retained; never rewrite source A.
 for m in state['archive_mappings']:assert sha(ROOT/m['candidate_local_path'])==m['source_sha256']
 mrow,mlock=received_A(ROOT/'build/native-construction/m3-final-formations-measures-a-20261018/measures',measures_sha,'/root/m3_final_places_wanglin_a_20261018',18,byid,reserves,stage)
 new=state['seven_actual_A_rows']+[mrow];assert len(new)==8
 allrows=rows+new;lookup={r['receipt_id']:r for r in allrows};finalids={r['reserved_receipt_id'] for r in rr};current=[r for r in allrows if r['receipt_id'] in finalids]
 assert len(current)==54 and {r['receipt_id'] for r in current}==finalids
 packages=[];itemmap={};selection={};docs={}
 for batch in sorted({r['batch_id'] for r in rr}):
  pr=lookup[reserves[(batch,'producer')]['reserved_receipt_id']];cr=lookup[reserves[(batch,'counter-reviewer')]['reserved_receipt_id']];ar=lookup[reserves[(batch,'adjudicator')]['reserved_receipt_id']]
  assert ar['status']=='accepted' and cr['review_of_receipt_id']==pr['receipt_id'] and ar['review_of_receipt_id']==cr['receipt_id'] and cr['input_sha256']==pr['output_sha256'] and ar['input_sha256']==cr['output_sha256']
  assert len({pr['task_id'],cr['task_id'],ar['task_id']})==3
  for r in (pr,cr,ar):
   local=archive/r['output_path']
   if not local.is_file():stage(ROOT/r['output_path'],r['output_path'],r['output_sha256'],'Existing formal primary P/C/A dependency for final54 standard receipt validation; do not overwrite formal bytes')
   assert sha(local)==r['output_sha256']
  p=js(archive/pr['output_path']);c=js(archive/cr['output_path']);a=js(archive/ar['output_path']);docs[batch]=p
  assert p['subject_sha256']==c['subject_sha256']==a['subject_sha256'] and p['input_manifest_sha256']==c['input_manifest_sha256']==a['input_manifest_sha256']==pr['input_sha256']
  im=p['input_manifest'];imp=ROOT/im['formal_target_path'];assert sha(imp)==im['sha256'];imdoc=js(imp);assert pipeline.canonical_payload_sha256(imdoc)==pr['input_sha256']
  assert imdoc['m2_snapshot_sha256']==state['formal_observed']['data/editorial/m2-chinese-nomenclature-snapshot.json']
  pi={r['item_id']:r for r in p['item_records']};ci={r['item_id']:r for r in c['item_reviews']};ai={r['item_id']:r for r in a['item_adjudications']};assert set(pi)==set(ci)==set(ai)
  for iid,record in pi.items():
   assert iid not in itemmap and record['item_subject_sha256']==ci[iid]['item_subject_sha256']==ai[iid]['item_subject_sha256'] and ai[iid]['disposition']=='accepted'
   assert record['selected_rendering_id']==ai[iid]['selected_rendering_id'];itemmap[iid]=(batch,pr,cr,ar);selection[iid]=record['selected_rendering_id']
  packages.append({'batch_id':batch,'item_count':len(pi),'producer':pr,'counter_reviewer':cr,'adjudicator':ar,'subject_sha256':p['subject_sha256'],'input_manifest_sha256':p['input_manifest_sha256'],'input_manifest':im,'complete_literary_evidence_archive':p['complete_literary_evidence_archive'],'actual_use_and_condition_transport':'Exact signed current P and its already archived attachment paths/bytes; no route rewriting or repeated materialization'})
 assert len(itemmap)==3355 and len(packages)==18
 dest=OUT/'candidate-root';dossiers=tsv(BASE/'nomenclature/dossiers.tsv');deltas=[];active=0
 for r in dossiers:
  if r['stage']!='M3' or r['status']=='superseded':continue
  batch,p,c,a=itemmap[r['item_id']];assert r['research_batch_id']==batch and not any(r[k] for k in ('dossier_path','producer_receipt_id','review_receipt_id','adjudication_receipt_id'))
  before=copy.deepcopy(r);r.update(dossier_path=p['output_path'],producer_receipt_id=p['receipt_id'],review_receipt_id=c['receipt_id'],adjudication_receipt_id=a['receipt_id'],status='accepted')
  r['notes']='Current exact final-M2 P/C/A governance is bound. Historical mechanical allocation note: '+r['notes'];active+=1
  deltas.append({'table':'dossiers','id':r['dossier_id'],'item_id':r['item_id'],'before':{k:before[k] for k in r if r[k]!=before[k]},'after':{k:r[k] for k in r if r[k]!=before[k]}})
 assert active==3355;write_tsv(dest/'nomenclature/dossiers.tsv',list(dossiers[0]),dossiers)
 old_renderings=tsv(BASE/'nomenclature/rendering-candidates.tsv');renderings=copy.deepcopy(old_renderings);changed=0
 for r in renderings:
  if r['status']!='approved':continue
  batch,p,c,a=itemmap[r['item_id']];assert selection[r['item_id']]==r['rendering_id'];before=r['review_receipt_id'];r['review_receipt_id']=c['receipt_id'];changed+=1
  deltas.append({'table':'rendering-candidates','id':r['rendering_id'],'item_id':r['item_id'],'before':{'review_receipt_id':before},'after':{'review_receipt_id':r['review_receipt_id']}})
 assert changed==3355 and pipeline.governed_subject_payload(old_renderings,exclude_status=False)==pipeline.governed_subject_payload(renderings,exclude_status=False)
 write_tsv(dest/'nomenclature/rendering-candidates.tsv',list(renderings[0]),renderings)
 manifest=js(BASE/'nomenclature/manifest.json');oldmanifest=copy.deepcopy(manifest);assert manifest['screening_evidence']['sha256']=='2627A97D64541BDCAA59F17388C73E2A29B94923A40E88F25859237C9098888E'
 manifest['english_naming_complete']=True;manifest['notes']='Exact current M2 snapshot retained; 18 real final P/C/A naming chains and all effective inherited uses/conditions are bound. Candidate only: root standard atomic assembly and subsequent PROJECT acceptance remain required. Original M2 screening reference is unchanged.';save(dest/'nomenclature/manifest.json',manifest)
 write_tsv(dest/'receipts.tsv',list(rows[0]),sorted(current,key=lambda r:(r['created_at'],r['receipt_id'])))
 write_tsv(OUT/'completed-receipts-supplement-final8A.tsv',list(rows[0]),sorted(new,key=lambda r:(r['created_at'],r['receipt_id'])))
 for info in state['base_table_files']:
  name=info['relative_path']
  if name not in ('nomenclature/dossiers.tsv','nomenclature/rendering-candidates.tsv','nomenclature/manifest.json'):assert sha(dest/name)==info['copied_sha256']
 assert (dest/'nomenclature/n0-inventory-coverage.tsv').read_bytes()==(ROOT/'data/nomenclature/n0-inventory-coverage.tsv').read_bytes()
 history_report=validate_task_receipts(OUT/'historical-receipts-86.tsv',workspace_root=ROOT);assert history_report['valid'],history_report['errors'];assert history_report['receipt_count']==86 and history_report['accepted_chains']==0
 final_report=validate_task_receipts(dest/'receipts.tsv',workspace_root=archive);assert final_report['valid'],final_report['errors'];assert final_report['receipt_count']==54 and final_report['accepted_chains']==18
 allmaps=state['archive_mappings']+maps;unique={}
 for m in allmaps:
  if m['formal_target_path'] in unique:assert unique[m['formal_target_path']]['source_sha256']==m['source_sha256']
  else:unique[m['formal_target_path']]=m
 savejl(OUT/'source-target-hash-manifest-final8A.jsonl',list(unique.values()));savejl(OUT/'exact-governance-table-deltas.jsonl',deltas)
 save(OUT/'current18-P-C-A-bindings.json',{'mechanical_task_id':TASK,'packages':packages,'current_final_chain_rows':54,'item_count':3355,'not_a_new_P_C_A_signature':True,'all_signed_current_uses_and_conditions_preserved_without_rewriting':True})
 save(OUT/'manifest-governance-delta.json',{'before':oldmanifest,'after':manifest,'M2_screening_reference_unchanged':True})
 assert all(sha(ROOT/p)==h for p,h in state['formal_observed'].items())
 save(OUT/'limited-qa.json',{'scope':'Existing standard receipt validator plus exact governance-only table diff and signed P/C/A/input-manifest identity checks. No public M2 guard, no full nomenclature/termbase QA, no formal assembly, no fourth literary review.','final54':{k:v for k,v in final_report.items() if k!='by_id'},'history86':{k:v for k,v in history_report.items() if k!='by_id'},'history_lifecycle_changed_only_status_notes':39,'unchanged_history_rows':47,'M2_duplicate_rows_not_in_either_incoming':state['M2_already_formal_deduplicated'],'active_dossier_rows':active,'approved_rendering_review_rows':changed,'naming_payload_unchanged':'Every installation input file is byte-identical to locked all-scopes-v30 except dossiers governance, rendering review_receipt_id and manifest completion metadata. Pipeline governed_subject_payload(renderings,exclude_status=False) equal; dossiers are not M2/M3 item subjects. Existing 3355 P subjects/input bindings preserved, not recomputed through guard.','P_C_A_all_subjects_and_selected_ids_equal':True,'all18_input_manifest_canonical_hashes_equal_actualP':True,'formal_before_after':state['formal_observed'],'new_A_outputs':state['seven_actual_A_locks']+[mlock],'stable_delivery_verification_reused':'build/native-construction/m3-final-delivery-verification-sol-20261013/final-m2-stable-v32-20261018/REPORT.md'})
 save(OUT/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(dest),'archive_candidate_root_absolute':str(archive),'final54_receipts':ref(dest/'receipts.tsv'),'historical86_append_candidate':ref(OUT/'historical-receipts-86.tsv'),'actual_final8A_supplement':ref(OUT/'completed-receipts-supplement-final8A.tsv'),'exact_archive_mappings':ref(OUT/'source-target-hash-manifest-final8A.jsonl'),'current18_interfaces':ref(OUT/'current18-P-C-A-bindings.json'),'limited_QA':ref(OUT/'limited-qa.json'),'PROJECT_number_reservations_only':ref(OUT/'PROJECT-receipt-reservations.json'),'root_existing_workflow':['Archive only exact missing mapped bytes; never overwrite existing hashes.','Independent bounded delta check; root appends historical86 via receipts-assemble after candidate lifecycle approval; M2 7004-7006 already formal and excluded.','Root m3-assemble consumes only candidate-root/receipts.tsv exact54 together with this full candidate; operation writes atomically and is not dry-run. Standard formal validations remain required.','Only after formal projection, real PROJECT P/C/A may use reserved7201-7203; root handles old stale M3 snapshot using exact history preservation and existing controlled flow.'],'formal_write_guard_translation_or_PROJECT_acceptance_by_outlet':False,'script':ref(Path(__file__))})
 state['not_final_not_frozen']=False;state['missing_actual_A']=None;state['completed_exact_A_receipts']=8;save(OUT/'preparation-state.json',state)
 files_lock(OUT);print(json.dumps({'root':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'final54_sha256':sha(dest/'receipts.tsv'),'history86_sha256':sha(OUT/'historical-receipts-86.tsv'),'eightA_sha256':sha(OUT/'completed-receipts-supplement-final8A.tsv'),'archive_mapping_sha256':sha(OUT/'source-target-hash-manifest-final8A.jsonl'),'QA_sha256':sha(OUT/'limited-qa.json'),'mappings':len(unique)}),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('prepare','finalize'));ap.add_argument('--measures-sha');args=ap.parse_args()
 if args.mode=='prepare':prepare()
 else:finalize(args.measures_sha)
