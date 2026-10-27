"""Necessary delivery consistency checks and immutable handoff manifest.

This verifies serialization, exact inputs and scope; it is not an independent
literary review and does not grant acceptance.
"""
from audit_adjudication import ROOT, JOB, CJOB, CAN, PREFIX, OLD, read, sha, objsha, save
from collections import Counter
from datetime import datetime, timezone
import json

if (JOB/'build/handoff-locks.json').exists():
    raise SystemExit('Already frozen; inspect existing handoff without rewriting.')

a=read(JOB/(PREFIX+'.adjudication.json'))
c=read(ROOT/(PREFIX+'.counter-review.json'))
p=read(ROOT/(PREFIX+'.producer.json'))
old=read(ROOT/(OLD+'.adjudication.json'))
current={g['group_id']:g for g in read(CAN/'nomenclature/input-dispositions.json')['dispositions']}
governance=read(JOB/'build/governance-119-adjudication.json')['rows']
cg=read(CJOB/'build/governance-119-continuation.json')['rows']
checks={}
def check(key, value):
    checks[key]=bool(value)

check('all_157_locked_inputs_still_exact',all(sha(ROOT/x['path'])==x['sha256'] for x in read(JOB/'build/input-locks.json')['files']))
check('three_real_distinct_task_ids',len({a['task_id'],a['producer_task_id'],a['counter_reviewer_task_id']})==3)
check('actual_A_event_identity',a['identity_source']['event']['thread_id']==a['task_id']=='01a12b14-6829-7650-b224-0d1eba0bfa25')
check('exact_C_input_hash',a['input_sha256']==a['review_output_sha256']==sha(ROOT/(PREFIX+'.counter-review.json')))
check('subject_bindings_match_locked_PC',all(a[k]==c[k]==p[k] for k in ['subject_sha256','screening_sha256','source_critical_sha256','chinese_projection_sha256','input_census_sha256']))
check('seven_C_findings_explicitly_disposed',len(a['finding_adjudications'])==7 and [x['counter_review_opinion'] for x in a['finding_adjudications']]==c['findings'])
check('all_C_actual_groups_exact_and_ordered',len(a['group_adjudications'])==1566 and all(x['group_id']==y['group_id'] and x['record_sha256']==y['record_sha256']==objsha(current[x['group_id']]) and x['checked_input_ids']==y['checked_input_ids'] and x['counter_review_pointer']==f'/group_reviews/{i}' for i,(x,y) in enumerate(zip(a['group_adjudications'],c['group_reviews']))))
check('unique_groups',len({x['group_id'] for x in a['group_adjudications']})==1566)
check('1533_inherited_and_33_current',Counter(x['adjudication_basis_key'] for x in a['group_adjudications'])=={'inherit-exact-unchanged-effective-judgment':1533,'current-repair-application-examined':33})
check('1563_local_accepts_and_three_reworks',Counter(x['disposition'] for x in a['group_adjudications'])=={'accepted':1563,'rework-required':3})
inherited=[x for x in a['group_adjudications'] if x['adjudication_basis_key']=='inherit-exact-unchanged-effective-judgment']
check('inherited_checked_scope_and_old_acceptance_exact',all((lambda q:q['disposition']=='accepted' and q['group_id']==x['group_id'] and q['record_sha256']==x['record_sha256'] and q['checked_input_ids']==x['checked_input_ids'])(old['group_adjudications'][int(x['inheritance_basis']['adjudication_pointer'].rsplit('/',1)[1])]) for x in inherited))
changed=[x for x in a['group_adjudications'] if x['adjudication_basis_key']=='current-repair-application-examined']
check('all_33_current_group_objects_exact',len(changed)==33 and all(x['actual_current_group']==current[x['group_id']] for x in changed))
expected={'NOM-003362':'SU-000247-P0038','NOM-003381':'SU-000655-P0019','NOM-003386':'SU-000645-P0035'}
check('only_three_current_sentence_repairs',len(a['C02_residual_adjudications'])==3 and all(x['supported_replacement_sentence']=='当前首个字面称名锚为'+expected[x['item_id']]+'。' and x['current_full_value'].count(x['conflicting_current_sentence'])==1 for x in a['C02_residual_adjudications']))
check('rework_groups_exact', {x['group_id'] for x in a['group_adjudications'] if x['disposition']=='rework-required'}=={'M2-SCREEN-ORG-NEW-'+key.removeprefix('NOM-') for key in expected})
check('all_119_actual_rows_exact_C',len(governance)==119 and all(x['current_exact_row']==y['row'] and x['current_row_sha256']==objsha(y['row'])==y['row_sha256'] and x['line_1based']==y['line'] and x['field']==y['field'] and x['current_old_pointer']==y['current_receipt_value'] for x,y in zip(governance,cg)))
check('13_origin_106_NAME_only_governance_fields',Counter(x['field'] for x in governance)=={'evidence_receipt_id':13,'review_receipt_id':106})
check('no_future_receipts_prefilled',all(x['successor_pointer_value'] is None for x in governance) and all(a['attempt_closure'][k] is None for k in ['future_P_receipt_id','future_C_receipt_id','future_A_receipt_id']))
check('26_notes_exact_values',len(a['changed_notes_adjudications'])==26 and all(x['current_exact_notes']==y['current_exact_notes'] for x,y in zip(a['changed_notes_adjudications'],read(CJOB/'build/reviewed-values.json')['notes_26'])))
check('8_origins_exact_and_still_proposed',len(a['origin_successor_adjudications'])==8 and all(x['current_exact_row']==y and y['status']=='proposed' and y['evidence_receipt_id']=='' for x,y in zip(a['origin_successor_adjudications'],read(CJOB/'build/reviewed-values.json')['origin_successor_rows_8'])))
check('88_unique_complete_paragraphs',len(read(JOB/'build/source-paragraphs-read.json'))==88 and len({x['paragraph_id'] for x in read(JOB/'build/source-paragraphs-read.json')})==88)
check('5_actual_source_checks',len(read(JOB/'build/external-source-checks.json')['checks'])==5)
check('16_targeted_repair_checks_pass',len(read(JOB/'build/repair-consistency.json'))==16 and all(read(JOB/'build/repair-consistency.json').values()))
check('local_not_project_acceptance',a['status']==a['overall_disposition']=='rework-required' and a['stage_accepted'] is False and a['qa_evidence']['full_standard_QA_run'] is False and a['qa_evidence']['final_standard_QA_required'] is True)
receipt=read(JOB/'build/receipt-candidate.json')['row']
check('receipt_5006_exact_chain_output',receipt['receipt_id']=='RCP-20261011-5006' and receipt['task_id']==a['task_id'] and receipt['input_sha256']==sha(ROOT/(PREFIX+'.counter-review.json')) and receipt['output_sha256']==sha(JOB/(PREFIX+'.adjudication.json')) and receipt['review_of_receipt_id']=='RCP-20261011-5005' and receipt['status']=='rework-required')
check('chronological_chain',p['created_at']<c['created_at']<a['created_at']==receipt['created_at'])

# Check only references explicitly labelled by this adjudication. Unlabelled
# upstream historical references retain their origin-job resolution contract.
ref_errors=[]
hash_cache={}
json_cache={}
def refs(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x and x.get('path_base') in {'repository-root','this-adjudicator-job'}:
            path=(ROOT if x['path_base']=='repository-root' else JOB)/x['path']
            if path not in hash_cache:hash_cache[path]=sha(path) if path.exists() else None
            if hash_cache[path]!=x['sha256']:ref_errors.append(str(path))
            if x.get('pointer'):
                if path not in json_cache:json_cache[path]=read(path)
                v=json_cache[path]
                try:
                    for part in x['pointer'].strip('/').split('/'):
                        v=v[int(part)] if isinstance(v,list) else v[part.replace('~1','/').replace('~0','~')]
                except Exception:ref_errors.append(str(path)+'#'+x['pointer'])
        for v in x.values():refs(v)
    elif isinstance(x,list):
        for v in x:refs(v)
refs(a)
refs(read(JOB/'build/governance-119-adjudication.json'))
check('all_explicit_hash_refs_and_pointers_resolve',not ref_errors)
if not all(checks.values()):
    print(json.dumps({'checks':checks,'reference_errors':ref_errors},ensure_ascii=False,indent=2))
    raise SystemExit('Validation failed; nothing frozen.')

timestamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
save('delivery-validation.json',{'task_id':a['task_id'],'checked_at':timestamp,'checks':checks,'reference_errors':ref_errors,'standard_project_QA_run':False,'independent_literary_review':False,'formal_acceptance':False,'meaning':'仅验证本A交付对齐已读锁稿和实际scope；最终标准QA仍强制。'})
paths=[JOB/'audit_adjudication.py',JOB/'compose_adjudication.py',JOB/'freeze_adjudication.py']
paths+=sorted((JOB/'build').glob('*.json'))
paths+=[JOB/(PREFIX+'.adjudication.md'),JOB/(PREFIX+'.adjudication.json')]
assert all(x.resolve().is_relative_to(JOB.resolve()) for x in paths)
assert not any(x.name in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md','output-locks.json','handoff-locks.json'} for x in paths)
manifest={'schema_version':1,'task_id':a['task_id'],'frozen_at':timestamp,'path_base':'this-adjudicator-job','meaning':'冻结本A裁定和必要证据；非自动接受。','files':[{'path':x.relative_to(JOB).as_posix(),'sha256':sha(x),'bytes':x.stat().st_size} for x in paths]}
save('output-locks.json',manifest)
handoff={'schema_version':1,'task_id':a['task_id'],'adjudication_receipt_id':'RCP-20261011-5006','frozen_at':timestamp,'overall_disposition':'rework-required','stage_accepted':False,'path_base':'this-adjudicator-job','output_locks':{'path':'build/output-locks.json','sha256':sha(JOB/'build/output-locks.json')},'input_locks':{'path':'build/input-locks.json','sha256':sha(JOB/'build/input-locks.json')},'adjudication':{'path':PREFIX+'.adjudication.json','sha256':sha(JOB/(PREFIX+'.adjudication.json'))},'readable_adjudication':{'path':PREFIX+'.adjudication.md','sha256':sha(JOB/(PREFIX+'.adjudication.md'))},'receipt_candidate':{'path':'build/receipt-candidate.json','sha256':sha(JOB/'build/receipt-candidate.json')},'required_next_step':'归档本A原字节并记录5006返修终裁；后继新P只修三句并承接未变支持及119行实际责任，新C/A按真实链审裁，最后标准QA。不得把本次预审化或自动接受。','formal_writes_made':False}
save('handoff-locks.json',handoff)
print(json.dumps({'checks_passed':len(checks),'locked_outputs':len(paths),'adjudication_sha256':sha(JOB/(PREFIX+'.adjudication.json')),'readable_sha256':sha(JOB/(PREFIX+'.adjudication.md')),'output_locks_sha256':sha(JOB/'build/output-locks.json'),'handoff_locks_sha256':sha(JOB/'build/handoff-locks.json'),'status':'frozen; rework-required'},ensure_ascii=False,indent=2))
