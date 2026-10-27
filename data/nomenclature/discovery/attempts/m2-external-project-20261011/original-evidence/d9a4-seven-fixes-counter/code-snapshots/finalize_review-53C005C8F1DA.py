from inspect_review import *
from collections import Counter
from datetime import datetime, timezone

V=J/'build'; DEST=J/'data/nomenclature/discovery'
STEM='m2-d9a4-seven-fixes-20261011.counter-review'
report_path=DEST/(STEM+'.json'); report=js(report_path)
assert not (V/'output-locks.json').exists(), 'Already frozen; do not overwrite.'
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def lref(p):return {'path':p.relative_to(J).as_posix(),'sha256':sha(p)}
STAMP=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
checks=[]
def check(name,passed,detail=None):
    checks.append({'check':name,'passed':bool(passed),'detail':detail})
G={x['group_id']:x for x in S['dispositions']}
jud=report['group_reviews']; byid={x['group_id']:x for x in jud}
screen=js(B/'standard-check.json')['screening']
required={k for k,g in G.items() if g['mode'] in ['reuse','new-research'] or g.get('identity_change')}|set(screen['identity_review_group_ids'])
check('real_identity',report['task_id']==json.loads(read(J/'stdout.jsonl').splitlines()[0])['thread_id'])
check('distinct_P_C',report['task_id']!=P['task_id'])
check('current_P_output_binding',report['producer_output_sha256']==sha(D/'m2-d9a4-seven-fixes-20261011.producer.json'))
check('current_subject_and_screening',report['subject_sha256']==P['subject_sha256'] and report['screening_sha256']==sha(N/'nomenclature/input-dispositions.json'))
check('v2_control_required_keys',{'schema_version','stage','scope_id','task_id','producer_output_sha256','group_reviews'}<=set(report) and report['schema_version']==2 and report['stage']=='M2' and report['scope_id']=='PROJECT')
check('no_duplicate_group_records',len(byid)==len(jud))
check('all_current_group_objects_bound',all(x['group_id'] in G and x['record_sha256']==digest(G[x['group_id']]) for x in jud))
check('checked_members_are_actual',all(x['checked_input_ids'] and len(set(x['checked_input_ids']))==len(x['checked_input_ids']) and set(x['checked_input_ids'])<=set(G[x['group_id']]['input_ids']) for x in jud))
check('required_positive_identity_groups_covered',required<=set(byid),{'required':len(required),'missing':sorted(required-set(byid)),'basis':'mode/identity_change直接按当前组计算；结构identity集合沿冻结P标准报告，不冒称新全库扫描'})
check('required_members_fully_covered',all(set(byid[k]['checked_input_ids'])==set(G[k]['input_ids']) for k in required))
check('only_three_explicit_rework_groups',{x['group_id'] for x in jud if x['disposition']!='pass'}=={'M2-SCREEN-ORG-NEW-003362','M2-SCREEN-ORG-NEW-003381','M2-SCREEN-ORG-NEW-003386'})
check('no_fabricated_all_groups_pass',len(jud)==1566 and report['overall_disposition']=='rework-required' and not report['stage_accepted'])
check('N02_scope_only_Qianfeng',byid['M2-SCREEN-NEG-FIRST-N02']['checked_input_ids']==['item:NOM-000463'])
check('N07_others_not_newly_signed','M2-SCREEN-NEG-FIRST-N07' not in byid and byid['M2-SCREEN-LOCAL-HUALING-20261007']['checked_input_ids']==['item:NOM-000058'])
oldgroups={g['group_id']:g for g in js(O/'nomenclature/input-dispositions.json')['dispositions']}
oldA={g['group_id']:g for g in A['group_adjudications']}
inherited=[x for x in jud if x['review_basis_key']=='inherit-unchanged-effective-judgment']
check('inherited_1533_unchanged_and_locally_accepted',len(inherited)==1533 and all(oldgroups[x['group_id']]==G[x['group_id']] and oldA[x['group_id']]['disposition']=='accepted' and oldA[x['group_id']]['checked_input_ids']==x['checked_input_ids'] for x in inherited))
input_locks=js(V/'input-locks.json')['files']
drift=[x['path'] for x in input_locks if sha(R/x['path'])!=x['sha256']]
check('all_review_input_locks_current',not drift,{'files':len(input_locks),'drift':drift})
candidate=js(B/'output-locks.json')['files']
check('68_locked_candidate_files_unchanged',len(candidate)==68 and all(sha(N/x['path'])==x['sha256'] for x in candidate))
def check_localrefs(v):
    errors=[]
    if isinstance(v,dict):
        if v.get('path_base')=='this-job' and 'path' in v and 'sha256' in v:
            if sha(J/v['path'])!=v['sha256']: errors.append(v['path'])
        for z in v.values(): errors+=check_localrefs(z)
    elif isinstance(v,list):
        for z in v:errors+=check_localrefs(z)
    return errors
ref_errors=check_localrefs(report)
check('C_local_supporting_locks_match',not ref_errors,ref_errors)
values=js(V/'reviewed-values.json')
check('eight_proposed_origin_successors_not_preaccepted',len(values['origin_successor_rows_8'])==8 and all(x['status']=='proposed' and not x['evidence_receipt_id'] for x in values['origin_successor_rows_8']))
check('DOS_exact_successor03',values['dossier_successors'][2]['payload']==A['bounded_repair_evidence']['C05_correct_DOS']['selected_payload'])
deps=js(V/'governance-119-continuation.json')['rows']
prior=R/js(D/'m2-local-version-bind-20261007.counter-review.json')['candidate_root']
prev={f:{r['claim_id' if f=='chinese-origins.tsv' else 'name_analysis_id']:r for r in tab(prior/'nomenclature'/f)} for f in ['chinese-origins.tsv','name-analysis.tsv']}
differences=[{'id':x['id'],'field':k} for x in deps for k,v in x['row'].items() if k!=x['field'] and prev[x['table']][x['id']][k]!=v]
check('119_exact_rows_and_unchanged_literary_fields',len(deps)==119 and not differences and all(x['same_as_old_candidate'] for x in deps),{'origins':sum(x['table']=='chinese-origins.tsv' for x in deps),'names':sum(x['table']=='name-analysis.tsv' for x in deps),'changed_fields_vs_prior_P_except_receipt':differences})
check('119_successors_are_conditional_not_applied',all(x['governance_successor_proposal']['application_state']=='not-applied; conditional-on-real-adjudication-and-final-applicable-chain' for x in deps))
qa={'schema_version':1,'task_id':report['task_id'],'checked_at':STAMP,'mechanical_checks_only':True,'full_standard_pipeline_run':False,
 'standard_acceptance_expected':False,'literary_disposition':'rework-required','checks':checks,'all_necessary_consistency_checks_passed':all(x['passed'] for x in checks),
 'meaning':'这些检查只验证本C工件自洽、覆盖范围与字节；不把P自检当C文学判断，不宣告M2接受。'}
save(V/'final-consistency-checks.json',qa)
failures=[x for x in checks if not x['passed']]
assert not failures,failures
receipt={'receipt_id':'RCP-20261011-5005','task_id':report['task_id'],'role':'counter-reviewer','stage':'M2','scope_id':'PROJECT',
 'input_sha256':report['producer_output_sha256'],'output_path':'data/nomenclature/discovery/'+STEM+'.json','output_sha256':sha(report_path),
 'review_of_receipt_id':'RCP-20261011-5004','context_policy':'full-context','status':'completed','created_at':report['created_at'],
 'notes':'真实独立中文C；整体rework-required。C02三条首锚句残留；119条纯治理承接有限支持、未落实；其余修复与未变裁定按完整锁链限域支持。当前只是job交付，canonical归档及正式registry由主任务执行。'}
save(V/'receipt-candidate.json',{'state':'proposal-only-not-formal-registry','staged_output':lref(report_path),'row':receipt})
paths=[J/x for x in ['inspect_review.py','audit_review.py','source_checks.py','verify_scope.py','compose_review.py','finalize_review.py']]
paths += sorted(V.glob('*.json'))
paths += [DEST/(STEM+'.md'),report_path]
assert all(p.resolve().is_relative_to(J.resolve()) for p in paths)
locks={'schema_version':1,'task_id':report['task_id'],'frozen_at':STAMP,'status':'frozen-for-independent-A','path_base':'this-job',
 'overall_disposition':'rework-required','files':[lref(p) for p in paths],
 'exclusions':'宿主prompt/request/stdout/stderr/result及缓存不属于C锁稿；本输出锁不自哈希，交接锁绑定本锁。'}
save(V/'output-locks.json',locks)
save(V/'handoff-locks.json',{'schema_version':1,'task_id':report['task_id'],'frozen_at':STAMP,'state':'ready-for-real-independent-adjudicator','accepted':False,
 'counter_review':lref(report_path),'readable_counter_review':lref(DEST/(STEM+'.md')),'input_locks':lref(V/'input-locks.json'),'output_locks':lref(V/'output-locks.json'),
 'receipt_candidate':lref(V/'receipt-candidate.json'),'producer_output_sha256':report['producer_output_sha256'],'subject_sha256':report['subject_sha256'],
 'must_dispose':['C02三条现行首锚说明残留','C01 119条合法治理承接及最终实际链','C03—C07受限支持与所有未变有效继承范围'],
 'future_A_identity_or_output_prefilled':False,'no_candidate_or_formal_write':True})
out({'frozen':True,'C_json_sha256':sha(report_path),'C_md_sha256':sha(DEST/(STEM+'.md')),'output_locks_sha256':sha(V/'output-locks.json'),'handoff_locks_sha256':sha(V/'handoff-locks.json'),'necessary_checks':len(checks),'failed':0,'output_files':len(paths)})
