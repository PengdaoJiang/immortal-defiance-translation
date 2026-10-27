"""Serialize the real P's authored confirmation; retain all governed bytes/values."""
import copy,hashlib,json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013';STD=M/'standard-packages-culture-current-v12'
TASK='/root/m3_p_culture_techniques'
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return p.relative_to(ROOT).as_posix()
def locked(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def save(p,x,lines=False):
 b=(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x) if lines else json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
 if p.exists():assert p.read_bytes()==b,p
 else:p.write_bytes(b)
checks=j(OUT/'successor-checks.json');assert checks['unexpected_differences']==0
ownops=jl(P/'final-standard-inspection-v7-20261013/current-use-exact-repairs.jsonl')
byitem={r['item_id']:r['basis'] for r in ownops}
known_noops={r['item_id']:r for r in jl(P/'final-standard-inspection-v7-20261013/current-use-explicit-noops.jsonl')}
for group in sys.argv[1:]:
 q=next(r for r in checks['packages'] if r['package']==group);src=ROOT/q['input_producer']['path'];assert sha(src)==q['input_producer']['sha256'];before=j(src)
 dest=P/('final-standard-'+group+'-20261013');assert (dest/'confirmation.md').is_file()
 rows=[]
 for n,r in enumerate(before['item_records']):
  s=r['exact_current_projection']['selection'];old=r['effective_inherited_literary_chain']['selected_english_main']
  assert r['selected_rendering_id']==s['rendering_id']==r['n3_rendering_design']['selected_rendering_id']
  assert s['rendering_id'] in r['n3_rendering_design']['candidate_ids']
  assert r['n4_system_review']['canonical_rendering']==s['english_main']
  assert r['n4_system_review']['canonical_owner_id']==s['standard_owner_id']
  if old==s['english_main']:continue
  iid=r['item_id'];basis=byitem.get(iid)
  if basis is None:
   assert iid in known_noops
   basis={'decision_nature':['inherit actual old A typed after; preserve genuine before'],'typed_object':known_noops[iid]}
  rows.append({'item_id':iid,'package':group,'producer_task_id':TASK,'unchanged_historical_summary_pointer':f'/item_records/{n}/effective_inherited_literary_chain/selected_english_main','historical_mechanical_summary_kept':old,'effective_current_selection_pointer':f'/item_records/{n}/exact_current_projection/selection/english_main','current_english_main':s['english_main'],'selected_rendering_id':s['rendering_id'],'literary_basis':basis,'interpretation':'The inherited-chain field is a historical mechanical locator/summary, not a competing current head or a verbatim quotation of old A. Preserve it unchanged. The exact current selection, REND, N4 and explicit current-P composition govern; full old P/C/A remains authoritative within its actual unchanged scope. Do not attribute the truncation or this P new Five Elements choice to old A.'})
 assert len(rows)=={'allusions':9,'culture':4,'other':23,'techniques':4}[group]
 save(dest/'lineage-head-interpretations.jsonl',rows,True)
 explanation=[locked(dest/'confirmation.md'),locked(dest/'lineage-head-interpretations.jsonl'),locked(OUT/'producer-inheritance-confirmation.md'),locked(OUT/'successor-checks.json'),locked(OUT/'all-current-use-inheritance-bindings.jsonl'),locked(OUT/'effective-literary-archive-bindings.jsonl')]
 after=copy.deepcopy(before)
 after['candidate_state']='confirmed and frozen by the actual original literary producer for distinct independent C/A; not accepted or installed'
 after['mechanical_preparation']['final_producer_confirmed']=True
 after['safe_representation_successor']['final_producer_confirmed']=True
 after['safe_representation_successor']['prior_actual_P_does_not_sign_new_bytes']=False
 after['producer_task_id']=TASK
 after['actual_producer_confirmation']={'task_id':TASK,'date':'2026-10-13','role':'producer','scope_id':before['batch_id'],'exact_mechanical_input':locked(src),'subject_sha256':before['subject_sha256'],'input_manifest_sha256':before['input_manifest_sha256'],'item_count':q['item_records'],'actual_use_aggregate_record_count':q['actual_use_records'],'governed_item_records_unchanged':True,'confirmation_and_interpretation_artifacts':explanation,'literary_priority':'Read the locked confirmation and item-bound lineage interpretation with the full attached old P/C/A. Historical metadata outcome wording describes assembly time. Actual current P confirmation supersedes only unsigned state, never source history, old A authorship, C/A requirement or formal acceptance.','new_P_judgments':'The already declared Five Elements proposals (including 669), 671 strategy, explicitly adopted strategies and exact N4 representation relationships remain current real P proposals for independent C/A; old effective adjudications keep their exact scope and identities.','not_claimed':['independent counter-review','adjudication','formal receipt','installation','M3 acceptance','new complete M2 guard','whole-project transmission acceptance','M4 or translation']}
 test=copy.deepcopy(after)
 for k in ['producer_task_id','actual_producer_confirmation']:del test[k]
 test['candidate_state']=before['candidate_state'];test['mechanical_preparation']['final_producer_confirmed']=before['mechanical_preparation']['final_producer_confirmed'];test['safe_representation_successor']['final_producer_confirmed']=before['safe_representation_successor']['final_producer_confirmed'];test['safe_representation_successor']['prior_actual_P_does_not_sign_new_bytes']=before['safe_representation_successor']['prior_actual_P_does_not_sign_new_bytes']
 assert test==before
 save(dest/'producer.json',after)
 paths=[src,STD/'output-locks.json',ROOT/q['package_output_lock']['path'],OUT/'input-locks.json',OUT/'successor-checks.json',P/'output-locks.json',P/'strategy-supplement-20261013/supplement-bundle-lock.json',P/'final-candidate-check-20261013/output-locks.json',P/'final-standard-check-20261013/promotion-representation-output-locks.json',P/'final-standard-inspection-v7-20261013/current-use-repair-output-locks.json',P/'final-standard-inspection-v7-20261013/archive-requirement-output-locks.json',M/'standard-packages-culture-species-v2/guard-and-input-binding.json',Path(__file__)]
 paths.extend(ROOT/a['candidate_local_path'] for a in before['attachments']);paths.append(ROOT/before['complete_literary_evidence_archive']['candidate_local_path'])
 save(dest/'input-locks.json',{'task_id':TASK,'role':'producer','exact_standard_subject_sha256':before['subject_sha256'],'exact_standard_input_manifest_sha256':before['input_manifest_sha256'],'files':[locked(p) for p in paths]})
 save(dest/'confirmation-checks.json',{'task_id':TASK,'package':group,'exact_input_producer_sha256':sha(src),'final_producer_sha256':sha(dest/'producer.json'),'item_records_unchanged':True,'all_nonconfirmation_metadata_unchanged':True,'item_count':q['item_records'],'actual_use_record_count':q['actual_use_records'],'historical_summary_interpretations':len(rows),'metadata_changes_only':['candidate_state','mechanical_preparation.final_producer_confirmed','safe_representation_successor.final_producer_confirmed','safe_representation_successor.prior_actual_P_does_not_sign_new_bytes','producer_task_id','actual_producer_confirmation'],'acceptance_claimed':False})
 save(dest/'output-locks.json',{'task_id':TASK,'role':'producer','scope_id':before['batch_id'],'subject_sha256':before['subject_sha256'],'input_manifest_sha256':before['input_manifest_sha256'],'files':[locked(dest/n) for n in ['producer.json','confirmation.md','lineage-head-interpretations.jsonl','input-locks.json','confirmation-checks.json']],'shared_confirmation_files':explanation[2:],'status':'producer completed; independent C/A and formal handling remain'})
 print(json.dumps({'package':group,'producer':locked(dest/'producer.json'),'output_lock':locked(dest/'output-locks.json')},ensure_ascii=False))
