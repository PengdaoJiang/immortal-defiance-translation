"""Freeze completed local adjudication; writes only this job's handoff once."""
from read_locked import *
import csv,datetime
assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
A='01a12964-d550-7660-88e7-66f7479b1ea4'
inputs=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
for e in inputs['inputs']:assert digest(ROOT/e['path'])==e['sha256'],e['path']
qa=json.loads((JOB/'qa-report.json').read_text(encoding='utf-8'))
assert qa['literary_and_source_lock_mismatches']==0 and not qa['current_1518_installable']
delta=json.loads((JOB/'delta-adjudications.json').read_text(encoding='utf-8'))
assert len(delta['operations'])==182
assert [r['operation_index_0_based'] for r in delta['operations'] if not r['current_B571_installation_eligible']]==[5]
uses=json.loads((JOB/'use-adjudications.json').read_text(encoding='utf-8'))
assert [r['use_index_0_based'] for r in uses['records']]==list(range(175))
for n,c in [('item-form-adjudication.tsv',424),('additional-adjudication.tsv',69),('use-adjudication-index.tsv',101)]:
 rows=list(csv.DictReader((JOB/n).open(encoding='utf-8'),delimiter='\t'));assert len(rows)==c and all(r['A_task_id']==A for r in rows)
outputs=['adjudication.md','handoff.md','reading-scope.md','identity-evidence.json','input-locks.json','input-verification.json','qa-report.json','package-qa-reproduction.json','item-form-adjudication.tsv','additional-adjudication.tsv','use-adjudication-index.tsv','delta-adjudications.json','use-adjudications.json','display-log.jsonl','read_locked.py','compact_read.py','verify_inputs.py','prepare_delivery.py','freeze_delivery.py']
rows=[{'path':(JOB/n).relative_to(ROOT).as_posix(),'sha256':digest(JOB/n),'bytes':(JOB/n).stat().st_size} for n in outputs]
manifest={'adjudicator_task_id':A,'role':'adjudicator','stage':'M3','context_policy':'isolated-context','status':'completed-adjudication-effective-scope-adopted-with-one-current-installation-hold','frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identity_source':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix()+' line 1 thread.started','binding':inputs['binding'],'scope':{'active_places':369,'forms':55,'additional_C_table_rows_not_objects':69,'full_effective_P_manuscripts':9,'use_review_blocks':101,'local_delta_operations':182,'local_use_bindings':175},'direct_review_chains':[{'P_task_id':'01a115c3-0f75-7fb3-a57e-05db8cc4f29f','C_task_id':'01a11617-3144-7942-ac64-85f15ffa55a8','P_handoff_sha256':digest(path('BS','handoff-locks.json')),'C_handoff_sha256':digest(path('CC','handoff-locks.json')),'C_dossier_sha256':digest(path('CC','counter-review.md')),'A_scope':'Remaining effective scope only; original root local rejections inherited, not re-signed.'},{'P_task_id':'01a1166a-4659-7120-8321-cb54a2c61412','C_task_id':'01a11680-b490-7ff2-9863-daed76149243','P_handoff_sha256':digest(path('CR','handoff-locks.json')),'C_handoff_sha256':digest(path('CV','handoff-locks.json')),'C_dossier_sha256':digest(path('CV','counter-review.md')),'A_scope':'All 182 exact operations; operation5 conditional design only, remaining181 current bounded proposals adopted.'}],'inherited_adjudications':inputs['inherited_adjudications'],'unresolved':[{'anchor':'SU-001518-P0010','status':'Chinese literary correction already adjudicated; uninstalled; actual successor English rebinding remains','current_B571_consumable':False,'future_bytes_approved':False,'reason_section':'adjudication.md A08'}],'new_literary_rework':[],'cross_package_limit':'Nie/title rank and culture roots remain their dedicated scopes; shared local use adopted only as specified. New semantic conflicts require applicable independent chain.','outputs':rows,'local_payload_sha256':hashlib.sha256(json.dumps(rows,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper(),'formal_subject':None,'formal_receipts_written':False,'formal_tables_written':False,'source_written':False,'pipeline_changed':False,'M3_passed':False,'write_boundary':str(JOB),'stop_after_freeze':True}
(JOB/'handoff-locks.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for e in rows:assert digest(ROOT/e['path'])==e['sha256']
print(json.dumps({'handoff_sha256':digest(JOB/'handoff-locks.json'),'adjudication_sha256':digest(JOB/'adjudication.md'),'outputs':len(rows),'frozen':True,'stop_after_freeze':True},ensure_ascii=False))
