"""Final immutable handoff inventory; never touches a supplied input or host file."""
from datetime import datetime, timezone
from audit import *

target=JOB/'handoff-locks.json'
assert not target.exists(),'Handoff already frozen; no rewrite permitted.'
formal='data/nomenclature/discovery/m2-local-version-bind-20261007.counter-review.json'
c=read(JOB/formal);receipt=rows(OUT/'c-receipt-candidate.tsv')[0]
assert receipt['task_id']==c['task_id']=='01a11436-4252-73e0-b918-187e69fc8ac5'
assert receipt['output_sha256']==sha(JOB/formal)
assert receipt['input_sha256']==c['producer_output_sha256']=='0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB'
assert receipt['status']=='completed' and receipt['review_of_receipt_id']=='RCP-20261007-4001'
assert c['overall_disposition']=='pass' and c['substantive_rework_required']==[]

files={}
def add(path,mode,expected=None):
    path=Path(path)
    actual=sha(path)
    if expected: assert actual==expected,(path,actual,expected)
    rel=str(path.relative_to(ROOT)).replace('\\','/')
    if rel not in files: files[rel]={'path':rel,'sha256':actual,'checked_scope':[mode]}
    elif mode not in files[rel]['checked_scope']:files[rel]['checked_scope'].append(mode)

for f in read(ROOT/'data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json')['files']:
    mode='P列明依赖：字节锁重新核验；实质阅读范围另见本C说明'
    if any(x in f['path'] for x in ['english-precedents.tsv','rendering-candidates.tsv','M3-N2N4-0078']):mode='仅字节锁；未读英语候选'
    add(ROOT/f['path'],mode,f['sha256'])
for part in ['producer_json','producer_md','producer_inputs','producer_handoff']:
    f=c['locked_input_basis'][part];add(ROOT/f['path'],'完整已读锁P工件',f['sha256'])
h=read(PJOB/'build/handoff-locks.json')
for f in h['diff_artifacts']:add(PJOB/f['path'],'完整已读P五份差分',f['sha256'])
for f in h['formal_candidate_artifacts']:
    add(PJOB/f['local_path'],'P原job正式候选字节与归档一致',f['sha256'])
add(CAND/'task-receipts.tsv','全字段比较；只三旧PROJECT行生命周期及新增P',h['candidate_receipt_registry']['sha256'])
add(PJOB/'build/old-m2-project-lifecycle-candidate.tsv','旧链生命周期字段与候选registry核对',h['candidate_receipt_registry']['lifecycle_fragment_sha256'])
add(PJOB/'build/qa-status.json','完整QA时点说明',h['qa_status']['sha256'])
add(PJOB/'build/pre-review-validation.json','P历史QA时点及119错误锁',h['qa_status']['prior_read_only_report_sha256'])
for f in read(CAND/'nomenclature/input-dispositions.json')['tp_source_migration']['evidence']:
    add(ROOT/f['path'],'原四证/三字链实际所读范围见C说明',f['sha256'])
extra={
 'data/editorial/history/m2-chinese-nomenclature-snapshot-104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B.json':'完整旧captured快照及标准subject',
 'data/governance/incidents/m2-current-name106-20261004.adjudication.md':'完整文学裁定已读',
 'build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01/name-fields-after.tsv':'106行当前中文字段逐字段与此锁C-after比较',
 'project.json':'标准pipeline当前配置',
 '仙逆.txt':'标准pipeline只读生成验证；未改底本，非全文文学阅读',
 'data/editorial/patches.json':'标准pipeline只读生成验证',
}
for p,mode in extra.items():add(ROOT/p,mode)
assert sha(ROOT/'build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01/name-fields-after.tsv')=='FC487988813EA4D049B4ADCDF3E230C3861229FDBB4ECB5511C441F2D6D2B494'
for name in ['items','forms','chinese-origins','name-analysis','dossiers']:
    add(OLD/f'nomenclature/{name}.tsv','旧PROJECT生产锁表与正式表、当前P逐字段比较')
for role in ['producer','counter-review','adjudication']:
    f=c['inheritance_chains']['old-project-20261004']['artifacts'][role]
    add(ROOT/f['path'],'P完整/C及A责任边界与局部意见实读；1512组record机械映射继承',f['sha256'])
for f in read(OUT/'input-lock-verification.json'):
    p=ROOT/f['path']
    # The original P diff records are job-relative in this report.
    if not p.exists() and f['path'].startswith('build/step-'):p=PJOB/f['path']
    assert sha(p)==f['actual_sha256'] and f['match']

delta=read(OUT/'name106-review-receipt-delta.json')
assert delta['candidate_after_table_sha256']==sha(OUT/'governance-projection-check/nomenclature/name-analysis.tsv')
assert len(delta['changes'])==106 and all(x['field']=='review_receipt_id' and x['after']=='RCP-20261007-4002' for x in delta['changes'])
groups={g['group_id']:g for g in read(OUT/'standard-candidate-validation.json')['external_screening']['groups']}
assert len(c['group_reviews'])==1514 and len({g['group_id'] for g in c['group_reviews']})==1514
assert all(g['disposition']=='pass' and set(g['checked_input_ids'])<=set(groups[g['group_id']]['input_ids']) for g in c['group_reviews'])

save('final-local-delivery-check.json',{'status':'completed','producer_locks_rechecked':True,'supplied_input_drift':False,'C_identity_from_own_thread_started':True,'C_receipt_output_hash_matches':True,'review_of_4001_and_input_P_json_correct':True,'C_status_completed_not_accepted':True,'review_group_records':1514,'governance_delta_rows':106,'all_three_subject_locks_unchanged_after_governance_delta':read(OUT/'governance-projection-summary.json')['subject_unchanged'],'formal_root_merge_or_acceptance_run':False,'adjudicator_created':False,'checks_are_delivery_integrity_not_literary_acceptance':True})
host={'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
outputs=[]
for p in sorted(JOB.rglob('*')):
    if not p.is_file() or p==target:continue
    if p.parent==JOB and (p.name in host or p.name.startswith('request.json.') or p.name.startswith('prompt.txt.')):continue
    outputs.append({'local_path':str(p.relative_to(JOB)).replace('\\','/'),'sha256':sha(p),'bytes':p.stat().st_size})
handoff={'schema_version':1,'artifact_type':'m2-local-version-bind-counter-review-handoff','status':'frozen-completed-C; not accepted','task_id':c['task_id'],'created_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'identity_source':'本job stdout.jsonl 的 thread.started.thread_id；宿主文件只读','producer_json_sha256':c['producer_output_sha256'],'subject_sha256':c['subject_sha256'],'chinese_projection_sha256':c['chinese_projection_sha256'],'screening_sha256':c['screening_sha256'],'formal_candidate':{'local_path':formal,'formal_path':formal,'sha256':sha(JOB/formal)},'readable_review':{'local_path':'counter-review.md','sha256':sha(JOB/'counter-review.md')},'counter_receipt_candidate':{'local_path':'build/c-receipt-candidate.tsv','receipt_id':'RCP-20261007-4002','sha256':sha(OUT/'c-receipt-candidate.tsv'),'input_sha256':c['producer_output_sha256'],'review_of_receipt_id':'RCP-20261007-4001','status':'completed'},'governance_delta':{'local_path':'build/name106-review-receipt-delta.json','sha256':sha(OUT/'name106-review-receipt-delta.json'),'rows':106,'field':'review_receipt_id','after':'RCP-20261007-4002','subject_unchanged':True},'inputs':list(files.values()),'outputs':outputs,'actual_scope':c['actual_review_scope'],'limits':c['bounded_uncertainty'],'formal_merge_performed':False,'formal_acceptance_qa_run':False,'requires_distinct_real_A':True,'A4003_created':False,'handoff_order':'第三真实A读锁P/C并裁；根唯一归档、合并106治理差分及完整接受QA。输入/P/旧史/宿主文件均未改。'}
target.write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'handoff_sha256':sha(target),'C_json_sha256':sha(JOB/formal),'readable_sha256':sha(JOB/'counter-review.md'),'receipt_sha256':sha(OUT/'c-receipt-candidate.tsv'),'inputs':len(files),'outputs':len(outputs),'status':'frozen'},ensure_ascii=False))
