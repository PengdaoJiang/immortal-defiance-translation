"""本任务C最终核锁并冻结；写handoff后不再写任何文件。"""
import json
import sys
from datetime import datetime, timezone
sys.dont_write_bytecode=True
from audit_candidate import JOB, ROOT, PJOB, BASE, TASK, sha, readj, tsv, writej, p

def main():
    assert not (JOB/'handoff-locks.json').exists()
    assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())=={'type':'thread.started','thread_id':TASK}
    verification=readj(JOB/'build/independent-verification.json')
    receiptqa=readj(JOB/'build/counter-receipt-validation.json')
    assert verification['valid'] and receiptqa['valid'] and receiptqa['accepted_chains']==0
    inputs=readj(JOB/BASE/'input-locks.counter.json')['locks']
    authorities=readj(JOB/BASE/'direct-authorities.counter.json')
    known={x['path']:x for x in inputs}
    for x in authorities['additional_direct_reading']+authorities['seven_direct_adjudications']:
        path=ROOT/x['path']; assert sha(path)==x['sha256']
        if x['path'] not in known:
            ref={'path':x['path'],'sha256':x['sha256'],'bytes':path.stat().st_size,'group':'本C额外直接阅读'}
            inputs.append(ref);known[x['path']]=ref
    for x in inputs:
        assert sha(ROOT/x['path'])==x['sha256'],x['path']
        assert (ROOT/x['path']).stat().st_size==x['bytes']
    index=readj(JOB/BASE/'counter-review-index.json')
    receipts=tsv(JOB/BASE/'counter-review-receipts.candidate.tsv')
    prows=tsv(PJOB/BASE/'producer-receipts.candidate.tsv')
    assert len(index['batches'])==len(receipts)==len(prows)==182
    seen_scopes=[]
    for n,(batch,crow,prow) in enumerate(zip(index['batches'],receipts,prows),1):
        assert batch['ordinal']==n and batch['counter_receipt_id']==crow['receipt_id']==f'RCP-20261011-{2000+n:04d}'
        assert crow['role']=='counter-reviewer' and crow['status']=='completed' and crow['task_id']==TASK
        assert crow['review_of_receipt_id']==prow['receipt_id'] and crow['input_sha256']==prow['output_sha256']
        assert crow['task_id']!=prow['task_id'] and crow['stage']==prow['stage']=='M1'
        assert crow['scope_id']==prow['scope_id']==batch['batch_id']
        cpath=JOB/crow['output_path']; assert sha(cpath)==crow['output_sha256']==batch['counter_output']['sha256']
        doc=readj(cpath);prod=readj(PJOB/prow['output_path'])
        assert doc['producer_output_sha256']==sha(PJOB/prow['output_path'])==prow['output_sha256']
        assert doc['subject_sha256']==prod['subject_sha256']==batch['subject_sha256']
        assert doc['reviewed_input_manifest']['sha256']==sha(PJOB/doc['reviewed_input_manifest']['path'])
        assert doc['reviewed_inheritance']['sha256']==sha(PJOB/doc['reviewed_inheritance']['path'])
        for key in index['shared_review_locks']:
            assert doc[key]==index['shared_review_locks'][key]
            assert sha(JOB/doc[key]['path'])==doc[key]['sha256']
        assert [x['scope_id'] for x in doc['scope_reviews']]==batch['scope_ids']
        for c,pr in zip(doc['scope_reviews'],prod['scope_records']):
            assert c['scope_subject_sha256']==pr['scope_subject_sha256']
            assert c['recommendation']==pr['review_status']
            seen_scopes.append(c['scope_id'])
    assert len(seen_scopes)==len(set(seen_scopes))==2093
    # C实际产物不含A、不含复制的P；验证镜像单列为非交付辅助。
    real_batches=list((JOB/'data/alignment/batches').glob('*.json'))
    assert len(real_batches)==182 and all(x.name.endswith('.counter-review.json') for x in real_batches)
    writej('build/final-byte-check.json',{'valid':True,'task_id':TASK,'input_locks_verified':len(inputs),
        'counter_artifacts':182,'counter_receipts':182,'scope_count':2093,'all_counter_shared_locks_valid':True,
        'all_producer_edges_and_manifest_locks_valid':True,'no_adjudication_artifacts_or_receipts':True,
        'formal_registry_unchanged':True,'source_inputs_unchanged':True,'dr_consumed':False,
        'verification_mirror':'build/receipt-validation-root仅供标准收据解析，不是交付候选，不另立receipt链'})
    excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
    outputs=[]
    for path in sorted(JOB.rglob('*')):
        if not path.is_file():continue
        rel=path.relative_to(JOB).as_posix()
        if rel in excluded or rel.startswith('build/receipt-validation-root/') or '__pycache__' in path.parts:continue
        outputs.append({'path':rel,'sha256':sha(path),'bytes':path.stat().st_size})
    stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    review=JOB/BASE/'counter-review.md'
    h={'schema_version':1,'task_id':TASK,'identity_source':'本job首条thread.started.thread_id',
        'role':'counter-reviewer','stage':'M1','context_policy':'full-context','status':'completed','accepted':False,
        'frozen_at':stamp,'formal_installation':False,'formal_receipt_created':False,'main_task_retains_formal_merge':True,
        'input_path_base':str(ROOT),'output_path_base':str(JOB),
        'reviewed_producer':{'task_id':'01a129a8-9256-7811-967e-c3102c924add',
            'job_path':PJOB.relative_to(ROOT).as_posix(),'handoff_sha256':sha(PJOB/'handoff-locks.json'),
            'producer_sha256':sha(PJOB/'producer.md'),'input_paths':'仓库根','output_paths':'Pjob'},
        'readable_review':{'path':review.relative_to(JOB).as_posix(),'sha256':sha(review)},
        'counter_receipt_ids':{'first':'RCP-20261011-2001','last':'RCP-20261011-2182','count':182,'status':'completed'},
        'reviewed_producer_receipt_ids':{'first':'RCP-20261011-1001','last':'RCP-20261011-1182','count':182},
        'counter_opinion':'支持准确三十处源修表示及未变M1继承；670引号等义表示已明确评议，交A显式处分',
        'representation_observations':['670四组单双引号八码点差异不改语义或定位，不能称逐字照录；本C建议保EDEE，由A明确处置',
            '苍龙两条original_producer_proposal_record为标准映射，原对象在p_anchor_record和原proposal；字段逐项相符',
            '底本126983物理行与生成126984记录分开',
            '169/289/298旧派生清单差异保史，不新增3patch'],
        'counts':{k:verification[k] for k in ['changed_paragraphs','changed_source_units','scope_count','unchanged_governed_scopes','neighbor_only_scopes','scope_input_changes','changed_batch_subjects','unchanged_batch_subjects','changed_manifests','approved_scopes','unresolvable_scopes','old_unresolved_relations']},
        'limited_QA':{'source_and_batch_report':'build/independent-verification.json','receipt_report':'build/counter-receipt-validation.json',
            'final_byte_check':'build/final-byte-check.json','accepted_chains_in_candidate_PC':0,'dr_consumed':False,
            'full_successor_acceptance_validation_run':False,'pipeline_sha256':verification['pipeline_sha256']},
        'candidate_patches_sha256':sha(PJOB/'data/editorial/patches.json'),'candidate_critical_sha256':verification['critical_candidate'],
        'archive_paths':['data/alignment/batches/<batch>.m3-thirty-20261011.counter-review.json',BASE+'（本C文件，仅未来归档路径）'],
        'input_locks':inputs,'output_locks':outputs,
        'excluded_validation_mirror':{'path':'build/receipt-validation-root','purpose':'已存在P/C字节的收据验证镜像，不归档为新候选；全部有效输出另有准确锁'},
        'next_step':'交与本轮P/C均不同的适格真实A，读完整有效锁P/C及逐批范围，明确继承及670表示处置；正式合并仍仅主任务。',
        'stop_boundary':'已冻结即停止；无A/accepted/PROJECT，无M2/M3新接受，无M4/试译/全文翻译/外发',
        'handoff_self_lock':'本文件自身SHA由最终工具输出给出，不进行循环自锁'}
    writej('handoff-locks.json',h)
    print(json.dumps({'task_id':TASK,'handoff_sha256':sha(JOB/'handoff-locks.json'),'review_sha256':sha(review),
        'input_locks':len(inputs),'output_locks':len(outputs),'counter_receipts':182,'status':'本C已冻结，待适格A'},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
