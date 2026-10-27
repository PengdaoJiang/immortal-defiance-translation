"""Check the completed A representation and freeze its exact handoff; no acceptance QA."""
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode=True
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as np
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def write(rel,x):
    (JOB/rel).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ap='data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.json'
A=read(JOB/ap)
P=read(ROOT/'data/nomenclature/discovery/m2-local-version-bind-20261007.producer.json')
C=read(ROOT/'data/nomenclature/discovery/m2-local-version-bind-20261007.counter-review.json')
cjob=ROOT/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01'
report=read(cjob/'build/standard-candidate-validation.json')
groups={g['group_id']:g for g in report['external_screening']['groups']}
required={gid for gid,g in groups.items() if g['mode'] in {'reuse','new-research'} or g.get('identity_change')}
required.update(report['external_screening']['identity_review_group_ids'])
assert len(required)==1511
with (JOB/'build/a-receipt-candidate.tsv').open(encoding='utf-8',newline='') as f:
    rr=list(csv.DictReader(f,delimiter='\t'))
assert len(rr)==1
r=rr[0]
assert list(r)==['receipt_id','task_id','role','stage','scope_id','input_sha256','output_path','output_sha256','review_of_receipt_id','context_policy','status','created_at','notes']
assert r['task_id']==A['task_id']==read(JOB/'build/runtime-identity.json')['event']['thread_id']
assert len({r['task_id'],P['task_id'],C['task_id'],'01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})==4
assert r['receipt_id']=='RCP-20261007-4003' and r['review_of_receipt_id']=='RCP-20261007-4002'
assert r['input_sha256']==A['review_output_sha256']=='1E39528D240CFE53F053235AD6FDCBF18F8FBC174981B54FCF2494A1AEF38A24'
assert r['output_path']==ap and r['output_sha256']==sha(JOB/ap)
assert r['status']==A['status']==A['overall_disposition']=='accepted'
assert A['schema_version']==2 and A['stage']=='M2' and A['scope_id']=='PROJECT'
assert r['role']=='adjudicator' and r['stage']=='M2' and r['scope_id']=='PROJECT'
assert r['context_policy']=='full-context' and not A['stage_accepted']
assert len(A['group_adjudications'])==len(C['group_reviews'])==1514
seen=set()
for i,(a,c) in enumerate(zip(A['group_adjudications'],C['group_reviews'])):
    gid=a['group_id'];assert gid==c['group_id'] and gid not in seen;seen.add(gid)
    assert a['record_sha256']==c['record_sha256']==np.canonical_payload_sha256(groups[gid])
    assert a['checked_input_ids']==c['checked_input_ids'] and a['disposition']=='accepted'
    assert a['counter_review_pointer']==f'/group_reviews/{i}'
    assert a['reason']==A['shared_adjudication_reasons'][a['adjudication_basis_key']]
    assert a['adjudication_basis_key']==c['review_basis_key']
    if 'inheritance_basis' in c:assert a['inheritance_basis']==c['inheritance_basis']
    if gid in required:assert set(a['checked_input_ids'])==set(groups[gid]['input_ids'])
assert required<=seen
assert [x['C_finding_index'] for x in A['producer_description_discrepancy_adjudications']]==list(range(5))
for k in ['subject_sha256','chinese_projection_sha256','screening_sha256']:
    assert A[k]==P[k]==C[k]
assert np.m2_nomenclature_snapshot_subject_sha256(report,A['source_critical_sha256'])==A['subject_sha256']
assert A['global_adjudications']['exact_stale_predecessor']['sha256']=='135F8451A6D25AE9E1E4EED02CD1F2163C44EEF7C9AD6F447D093A1FB5FE1AE1'
assert A['governance_adjudications']['name106']['delta_sha256']==sha(cjob/'build/name106-review-receipt-delta.json')
assert A['readable_adjudication']['sha256']==sha(JOB/'adjudication.md')
for val in A['qa_evidence'].values():
    if isinstance(val,dict) and {'path','sha256'}<=val.keys():assert sha(ROOT/val['path'])==val['sha256']
upstream=read(JOB/'build/upstream-lock-verification.json')
for item in upstream:assert sha(ROOT/item['path'])==item['sha256']
verification={'task_id':A['task_id'],'A_receipt_schema_and_exact_edge_match':True,'distinct_real_task_ids':True,'adjudicated_groups':len(seen),'required_groups':len(required),'C_checked_scope_exactly_preserved':True,'all_five_C_description_findings_explicitly_disposed':True,'unchanged_subject_protocol':True,'upstream_locks_rechecked':len(upstream),'all_upstream_locks_still_match':True,'formal_acceptance_QA_run':False,'m2_repair_dry_run':False,'formal_registry_or_gate_written':False,'stage_accepted':False,'scope':'本地候选结构、身份、边、组锁/checked、理由映射及文件锁检查；不是原标准完整M2接受QA。'}
write('build/final-verification.json',verification)
outputs=[]
for p in sorted(JOB.rglob('*')):
    if not p.is_file():continue
    rel=p.relative_to(JOB).as_posix()
    if rel in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'} or rel.endswith('.tmp'):continue
    outputs.append({'local_path':rel,'sha256':sha(p),'bytes':p.stat().st_size})
handoff={'schema_version':1,'artifact_type':'m2-local-version-bind-adjudicator-handoff','status':'frozen-accepted-literary-adjudication; formal-M2-not-accepted','task_id':A['task_id'],'created_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'identity_source':'本job stdout.jsonl 的 thread.started.thread_id；宿主管理文件只读','formal_candidate':{'local_path':ap,'formal_path':ap,'sha256':sha(JOB/ap)},'readable_adjudication':{'local_path':'adjudication.md','formal_path':'data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.md','sha256':sha(JOB/'adjudication.md')},'adjudication_receipt_candidate':{'local_path':'build/a-receipt-candidate.tsv','sha256':sha(JOB/'build/a-receipt-candidate.tsv'),**r},'locked_producer_and_counter':A['locked_P_C'],'subject_sha256':A['subject_sha256'],'chinese_projection_sha256':A['chinese_projection_sha256'],'screening_sha256':A['screening_sha256'],'adopted_governance_delta':A['governance_adjudications']['name106'],'exact_stale_predecessor':A['global_adjudications']['exact_stale_predecessor'],'input_lock_manifest':{'local_path':'build/upstream-lock-verification.json','sha256':sha(JOB/'build/upstream-lock-verification.json'),'checks':len(upstream)},'outputs':outputs,'actual_scope':A['actual_scope'],'rework_required':[],'formal_merge_performed':False,'formal_acceptance_QA_run':False,'stage_accepted':False,'next_step':'根精确装配锁P+C106差分+真实4001/4002/4003，按原m2-repair-assemble完整dry-run及正式QA决定安装。本A不改根，不改锁P/C，不改变协议或validator。'}
write('handoff-locks.json',handoff)
print(json.dumps({'A_json_sha256':sha(JOB/ap),'A_md_sha256':sha(JOB/'adjudication.md'),'A_receipt_sha256':sha(JOB/'build/a-receipt-candidate.tsv'),'handoff_sha256':sha(JOB/'handoff-locks.json'),'outputs':len(outputs),'verification':verification},ensure_ascii=False,indent=2))
