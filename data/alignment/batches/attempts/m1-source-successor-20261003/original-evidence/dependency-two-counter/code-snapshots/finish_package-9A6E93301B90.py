"""Produce concise batch navigation and exact finite merge/recovery requirements."""
import copy
from pathlib import Path
from unittest import mock
import produce_carryover as h

JOB=Path(__file__).resolve().parent
OUT=JOB/'package'


def main():
    assert not (JOB/'frozen-files.json').exists()
    index=h.load(OUT/'batch-index.json')
    lines=['# 182批机械承接逐批说明','',
        '每行对应一个实际P载荷；全部完整scope数组、原P/C/A的13列收据及字节锁、旧subject和输入摘要、两份完整manifest、逐scope治理差分均在链接的JSON。全局输入均变；“未变”只指本行明示的治理载荷，不称本任务新通读。全部等待真实C/A，尚未accepted。','',
        '| 批次／映射 | 原治理载荷未变scope数 | 治理载荷实变scope | scope输入差分 | 有界链／背景引用 |',
        '| --- | ---: | --- | --- | --- |']
    changes=[]
    for e in index:
        m=h.load(OUT/'delivery'/e['mapping_path'])
        changed=[x['scope_id'] for x in m['scope_payload_changes']]
        inputdiff=[f"{x['scope_id']}({','.join(x['changed_fields'])})" for x in m['scope_input_differences']]
        groups=m['bounded_authority_groups']
        lines.append(f"| [{e['batch_id']}](package/delivery/{e['mapping_path']}) | {len(m['inherited_scope_ids_with_identical_governed_payload'])} | {'、'.join(changed) or '无'} | {'；'.join(inputdiff) or '仅四全局台账锁中的三份改变'} | {'、'.join(groups) or '原文学链继承'} |")
        if changed or inputdiff or groups:changes.append({'batch_id':e['batch_id'],'payload_changed_scopes':changed,'scope_input_differences':m['scope_input_differences'],'authority_groups':groups})
    h.put(JOB/'batch-map.md',('\n'.join(lines)+'\n').encode('utf-8'))
    root=h.ROOT;stage=h.STAGE
    before=h.load(root/'build/reports/nomenclature-qa.json')
    after=h.load(stage/'build/reports/nomenclature-qa.json')
    source=h.load(stage/'build/reports/source-audit.json')
    assert source['critical']['sha256']==h.EXPECTED['build/zh-critical.txt']
    errorhash=lambda d:h.sha('\n'.join(sorted(d['errors'])).encode('utf-8'))
    assert errorhash(before)=='078F30C44144B60849FA1030AAC8B50E2C8738169737D4A5E4B12E1984926D74'
    boundary={'purpose':'只给现有固定恢复后继分支所需的确切本轮边界；不实现新的通用恢复或协调系统',
        'old_incident_continuation_successor_unchanged':True,
        'original_diagnostic':{'critical_sha256':h.OLD_CRITICAL,'valid':before['valid'],'item_count':before['item_count'],
            'chinese_projection_sha256':before['chinese_projection_sha256'],'error_count':len(before['errors']),
            'sorted_errors_sha256':errorhash(before),'report_lock':h.lock(root/'build/reports/nomenclature-qa.json','build/reports/nomenclature-qa.json')},
        'shared_29_build_diagnostic':{'report_source':'主任务共享候选已有标准build；本job未重跑build或重新裁M2',
            'critical_sha256':h.EXPECTED['build/zh-critical.txt'],'valid':after['valid'],'item_count':after['item_count'],
            'chinese_projection_sha256':after['chinese_projection_sha256'],'error_count':len(after['errors']),
            'sorted_errors_sha256':errorhash(after),
            'report_lock':h.lock(stage/'build/reports/nomenclature-qa.json','build/staging/m1-source-merge-20261003-a/build/reports/nomenclature-qa.json'),
            'source_audit_lock':h.lock(stage/'build/reports/source-audit.json','build/staging/m1-source-merge-20261003-a/build/reports/source-audit.json')},
        'added_diagnostics':sorted(set(after['errors'])-set(before['errors'])),
        'removed_diagnostics':sorted(set(before['errors'])-set(after['errors'])),
        'exact_new_source_input_locks':{path:hash for path,hash in h.EXPECTED.items()},
        'registry_before':{'rows':1737,'length':(OUT/'prestate/registry.tsv').stat().st_size,'sha256':h.REGISTRY_SHA},
        'P_only_unbound_candidate':{'rows':1919,'sha256':h.sha((OUT/'registry-with-P.unbound.tsv').read_bytes()),
            'not_a_formal_recovery_boundary':True},
        'required_after_CA':[
            '固定路径和raw SHA的新后继说明，列真实182P+182C+182A追加尾段及546个明示status/notes变动；如有其他真实append同样逐行列明。',
            '逆回1737行原前态的839933字节/SHA，再调用不改的原三行恢复验证原1734行边界；不复活42个历史M1 stale或其他原stale。',
            '继承已经独立核过的M0固定四文件兼容，不改其版本常量或承接本人输出作新的M0文学批准。',
            '原2190诊断和原Chinese projection作为旧事故前态保存；新源的2224诊断、34个新增及0个消失单列，不拿旧原2190冒称新源恢复已通过。',
            '实际更改zh-review、收据及真实M2后继后重新锁相应报告；这里的2224/摘要仅适用于当前共享29版、未迁移M1/M2的确切输入。',
            '孙善998进度须待正式patch及相应链落实后才使用六问A的实施后文字；本包候选不写正式M2。'],
        'active_source_questions_1024_1029':'未并入本29段，不据此宣称新M1发现均解决',
        'M2_accepted':False}
    h.put(OUT/'recovery-boundary.requirements.json',h.jb(boundary))
    p=h.import_pipeline(OUT/'isolated')
    _,_,_,_,corpus,_=p._current_corpus_for_assembly()
    scopes=p.chinese_alignment_scopes(corpus);evidence=p.chinese_alignment_scope_evidence(corpus)
    rr=p.validate_task_receipts()
    assert rr['valid']
    duplicate=copy.deepcopy(rr)
    old=next(r for r in duplicate['by_id'].values() if r['stage']=='M1' and r['scope_id']=='M1-PT' and r['role']=='adjudicator' and r['status']=='accepted')
    duplicate['by_id']['unit-test-only-duplicate-existing-adjudication']=copy.deepcopy(old)
    ledger=OUT/'isolated/data/alignment/zh-review.tsv'
    beforebytes=ledger.read_bytes()
    try:
        with mock.patch.object(p,'validate_task_receipts',return_value=duplicate),mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes),mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=evidence):
            p.assemble_m1_alignment_ledger(corpus,output_path=ledger)
    except p.PipelineError as e:
        assert 'M1-PT: expected exactly one accepted adjudication, found 2' in str(e)
        duplicate_error=str(e)
    else:raise AssertionError('duplicate accepted batch not rejected')
    assert ledger.read_bytes()==beforebytes
    _,rawlinks=h.table(OUT/'isolated/data/editorial/issue-scopes.tsv')
    _,rawissues=h.table(OUT/'isolated/data/editorial/issues.tsv')
    issues={r['issue_id']:r for r in rawissues}
    payloads={r['scope_id']:r for r in h.load(OUT/'scope-payload-projection.json')}
    newunresolved=['SU-000949','SU-000951','SU-001056','SU-001086','SU-001006','SU-001008']
    routing=[]
    for sid in newunresolved:
        r=payloads[sid]
        assert r['review_status']=='unresolvable'
        cited=r['issue_ids'].split(';')
        for iid in cited:
            assert issues[iid]['status']=='accepted'
            assert any(l['issue_id']==iid and l['scope_id']==sid and l['relation']=='unresolved-source-condition' for l in rawlinks)
        repairs=[l['issue_id'] for l in rawlinks if l['scope_id']==sid and l['relation']=='repair-applied' and l['issue_id'].startswith('ISSUE-M1-R1')]
        assert not set(repairs)&set(cited)
        routing.append({'scope_id':sid,'unresolved_issue_ids':cited,'repair_applied_issue_ids_preserved_separately':repairs})
    h.put(OUT/'supplementary-checks.json',h.jb({'old_receipt_registry_valid':True,'duplicate_accepted_batch_rejected':duplicate_error,
        'duplicate_check_used_only_in_memory_test_double':True,'failure_preserved_ledger':True,'combined_scope_issue_routing':routing,
        'protected_formal_and_shared_inputs_rechecked':True}))
    locks=h.load(OUT/'input-locks.json')
    for rel,v in locks['formal'].items():assert h.lock(root/rel,rel)==v
    for rel,v in locks['shared'].items():assert h.lock(stage/rel,rel)==v
    print('batch navigation, finite recovery data, uniqueness and combined issue routing verified')


if __name__=='__main__':main()
