"""Materialize this C's reviewed decisions in the existing M1 JSON/receipt format."""
import csv
import io
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_candidate import REPO, JOB, PROD, BASE, SANDBOX, p, readj, rows, out, sha, writej

TASK = '01a110b5-7d60-78e0-b98b-b51109b6b92c'
TAG = 'm3-local-three-20261006'
COMMON = f'{BASE}/counter-review.md'
NEIGHBORS = {'SU-000168','SU-000170','SU-000288','SU-000290','SU-000297','SU-000299'}
LOCAL = {
    'SU-000169': '本C支持P0097身改神：气息达到后期、距婴变一步及下一段这等修为相承，境阶读法成立；六欲的观察与惊疑保持，P0099立即否定服婴变丹猜测，不能把P0098转为确证。不新裁妖魔身份。其余全文载荷沿原接受链继承，旧Read不归本C。',
    'SU-000289': '本C支持P0026身改神：同段成功化神后与他的修为降至元婴共同限定境阶，主体沿邻文为孙雷。保失珠条件及第二元神的日后用途；不因后接自爆就把原条件句改为修为已下降的报告。其余全文载荷沿原接受链继承，旧Read不归本C。',
    'SU-000298': '本C支持P0025便改变：同段婴变期修士与每一个修士为同类量化，前段婴变中期也同向。中年男子自信且未见此人的认知落差保持，不认证全知名单或老者身份。其余全文载荷沿原接受链继承，旧Read不归本C。',
}

def writetsv(rel, records):
    buff=io.StringIO(newline='')
    writer=csv.DictWriter(buff,fieldnames=p.TASK_RECEIPT_HEADER,delimiter='\t',lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    out(rel).write_bytes(buff.getvalue().encode('utf-8'))

def identity():
    e=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert e['type']=='thread.started' and e['thread_id']==TASK
    prod=json.loads((PROD/'stdout.jsonl').open(encoding='utf-8').readline())
    assert prod['type']=='thread.started' and prod['thread_id']=='01a1109f-db65-7b52-b0f2-79b38596b972'
    assert prod['thread_id']!=TASK
    return e,prod

def prepare():
    assert not (JOB/'handoff-locks.json').exists()
    assert not (JOB/BASE/'counter-review-receipts.candidate.tsv').exists(),'already prepared'
    mine,producer_event=identity()
    report=readj(JOB/'build/independent-verification.json')
    assert report['valid_bounded_checks'] and report['errors']==[]
    indexes=readj(PROD/BASE/'batch-index.json')['batches']
    p_receipts=rows(PROD/BASE/'producer-receipts.candidate.tsv')
    original_rows={r['scope_id']:r for r in rows(REPO/'data/alignment/zh-review.tsv')}
    payloads={r['scope_id']:r for r in [json.loads(s) for s in (PROD/BASE/'governed-scope-payloads.jsonl').read_text(encoding='utf-8').splitlines()]}
    registry=rows(REPO/'data/governance/task-receipts.tsv')
    current_A=Counter(r['scope_id'] for r in registry if r['stage']=='M1' and r['role']=='adjudicator' and r['status']=='accepted')
    assert all(current_A[e['batch_id']]==1 for e in indexes)
    minimal=readj(PROD/BASE/'minimal-additions.json')
    assert readj(PROD/'data/editorial/patches.json')['patches'][-3:]==minimal['patches']
    assert rows(PROD/'data/editorial/issues.tsv')[-3:]==minimal['issues']
    assert rows(PROD/'data/editorial/issue-scopes.tsv')[-3:]==minimal['issue_scopes']
    stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    common={'path':COMMON,'sha256':sha(JOB/COMMON)}
    receipts=[]
    delivery=[]
    all_recommendations=[]
    for entry,pr in zip(indexes,p_receipts):
        bid=entry['batch_id']
        prod=readj(PROD/entry['producer_path'])
        sids=[r['scope_id'] for r in prod['scope_records']]
        assert sha(PROD/entry['producer_path'])==entry['producer_sha256']==pr['output_sha256']
        scope_reviews=[]
        for sid in sids:
            row=payloads[sid]
            old=original_rows[sid]
            if sid in LOCAL:
                basis='本C实际局部中文审读及旧全文责任继承'
                note=LOCAL[sid]
                recommendation='approved'
            else:
                assert p.governed_subject_payload(old,exclude_status=False)==row
                recommendation='unresolvable' if old['review_status']=='unresolvable' else 'approved'
                assert old['review_status']==recommendation
                basis='原接受链及完整未变治理载荷继承；非本C新全文阅读'
                note='本C核原接受链有效，治理载荷逐字段未变，同意按原状态及限制继承；原读者和审裁归属不改，旧Read不归本C。'
                if sid in NEIGHBORS:
                    note+='本范围只受邻接源hash变化，已核相邻manifest表示；自身文本及subject不变。'
                if recommendation=='unresolvable':
                    note+='保持已裁保源及原未决关系，不把本轮三字修订当成解决本范围疑点。'
            scope_reviews.append({
                'scope_id':sid,'scope_subject_sha256':p.governed_subject_sha256(row,exclude_status=False),
                'recommendation':recommendation,'review_basis':basis,'notes':note,
                'inherited_producer_receipt_id':old['producer_receipt_id'],
                'inherited_review_receipt_id':old['review_receipt_id'],
                'inherited_adjudication_receipt_id':old['adjudication_receipt_id'],
            })
            all_recommendations.append(recommendation)
        rel=f'data/alignment/batches/{bid}.{TAG}.counter-review.json'
        doc={
            'schema_version':1,'dossier_type':'m1-alignment-batch-counter-review','stage':'M1','batch_id':bid,
            'producer_receipt_id':entry['producer_receipt_id'],'producer_output_sha256':entry['producer_sha256'],
            'subject_sha256':entry['subject_sha256'],'scope_reviews':scope_reviews,
            'counter_reviewer_task_id':TASK,'producer_task_id':prod['producer_task_id'],
            'context_policy':'full-context','readable_review':common,
            'reviewed_producer_path':entry['producer_path'],
            'reviewed_input_manifest':{'path':entry['manifest_path'],'sha256':entry['manifest_sha256']},
            'reviewed_inheritance':{'path':entry['inheritance_path'],'sha256':entry['inheritance_sha256']},
            'review_scope':'三字局部校改与182批现行版本/责任继承；不重新通读全书',
            'candidate_status':'独立C已完成，建议交根A；未正式接受或安装',
        }
        assert not p._required_object_keys(doc,p.M1_ALIGNMENT_REVIEW_REQUIRED_KEYS,label=bid)
        errors=[]
        indexed=p._records_by_declared_scope_set(doc['scope_reviews'],sids,label=bid,errors=errors)
        assert not errors
        assert doc['subject_sha256']==p.chinese_alignment_batch_subject_sha256(sids,payloads)
        assert doc['producer_receipt_id']==pr['receipt_id'] and doc['producer_output_sha256']==pr['output_sha256']
        for sid,(_,r) in indexed.items():
            assert not p._required_object_keys(r,p.M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS,label=sid)
            assert r['scope_subject_sha256']==p.governed_subject_sha256(payloads[sid],exclude_status=False)
            assert r['recommendation'] in p.CHINESE_REVIEW_STATUSES
        writej(rel,doc)
        mirror=out('build/validation-root/'+rel)
        mirror.write_bytes((JOB/rel).read_bytes())
        rid=f"RCP-20261006-{2000+entry['ordinal']:04d}"
        receipts.append(dict(receipt_id=rid,task_id=TASK,role='counter-reviewer',stage='M1',scope_id=bid,input_sha256=entry['producer_sha256'],output_path=rel,output_sha256=sha(JOB/rel),review_of_receipt_id=entry['producer_receipt_id'],context_policy='full-context',status='completed',created_at=stamp,notes='真实独立M1反审C；三字局部结论及未变责任继承；未登记，待根A。'))
        delivery.append({'ordinal':entry['ordinal'],'batch_id':bid,'scope_count':len(sids),'changed_scope_ids':entry['changed_scope_ids'],'producer_receipt_id':entry['producer_receipt_id'],'producer_output_sha256':entry['producer_sha256'],'subject_sha256':entry['subject_sha256'],'counter_receipt_id':rid,'counter_path':rel,'counter_sha256':sha(JOB/rel)})
    assert Counter(all_recommendations)=={'approved':2036,'unresolvable':57}
    receipt_rel=f'{BASE}/counter-review-receipts.candidate.tsv'
    writetsv(receipt_rel,receipts)
    combined_rel='build/validation-root/pc-receipts.candidate.tsv'
    writetsv(combined_rel,p_receipts+receipts)
    p.ROOT=SANDBOX
    checked=p.validate_task_receipts(JOB/combined_rel)
    assert checked['valid'],checked['errors']
    assert checked['receipt_count']==364 and checked['accepted_chains']==0
    writej(f'{BASE}/counter-review-index.json',{'ordering':'P batch-index原标准顺序','counter_task_id':TASK,'common_review':common,'batches':delivery})
    writej('build/counter-receipt-validation.json',{
        'counter_task_id':TASK,'producer_event':producer_event,'counter_event':mine,
        'new_c_json_count':182,'new_c_receipt_count':182,'scope_recommendation_counts':dict(Counter(all_recommendations)),
        'standard_function':'validate_task_receipts; original ROOT relocated only',
        'standard_receipt_count':checked['receipt_count'],'standard_valid':checked['valid'],'standard_errors':checked['errors'],
        'candidate_accepted_chains':checked['accepted_chains'],
        'standard_c_schema_helpers':['M1_ALIGNMENT_REVIEW_REQUIRED_KEYS','M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS','_required_object_keys','_records_by_declared_scope_set','governed_subject_sha256'],
        'exact_producer_edges_and_scopes_verified':True,'existing_accepted_A_per_batch':1,
        'minimal_additions_match_actual_candidate_tables':True,
        'A_generated':False,'formal_transaction':False,'complete_new_m1_acceptance_QA':False,
    })
    out('counter-review.md').write_bytes((JOB/COMMON).read_bytes())
    writej('build/delivery-state.json',{'created_at':stamp,'counter_receipt_path':receipt_rel,'prepared':True,'frozen':False})
    print(json.dumps({'C_JSON':182,'C_receipts':182,'scope_recommendations':dict(Counter(all_recommendations)),'P_C_standard_valid':True,'accepted_chains':0},ensure_ascii=False))

def freeze():
    assert not (JOB/'handoff-locks.json').exists(),'already frozen'
    identity()
    state=readj(JOB/'build/delivery-state.json')
    assert state['prepared']
    check=readj(JOB/'build/counter-receipt-validation.json')
    assert check['standard_valid'] and check['standard_errors']==[]
    incoming=readj(JOB/'build/review-input-locks.json')['files']
    for rec in incoming:
        assert sha(REPO/rec['path'])==rec['sha256'],rec['path']
    d=readj(JOB/BASE/'counter-review-index.json')
    assert sha(JOB/COMMON)==d['common_review']['sha256']
    assert (JOB/'counter-review.md').read_bytes()==(JOB/COMMON).read_bytes()
    for r in d['batches']:
        assert sha(JOB/r['counter_path'])==r['counter_sha256']
        assert sha(SANDBOX/r['counter_path'])==r['counter_sha256']
    for rec in readj(JOB/'build/copied-input-locks.json')['copies']:
        assert sha(JOB/rec['path'])==rec['sha256']==sha(REPO/rec['source_path'])
    writej('build/final-protection-check.json',{'locked_external_files_checked':len(incoming),'all_unchanged':True,'root_and_P_mutation_performed':False,'new_C_outputs_and_validation_copies_match':True})
    state['frozen']=True
    writej('build/delivery-state.json',state)
    # Output locks include every job-owned file, including byte-identical copies.
    # Host-maintained mutable logs, prompt and request are deliberately excluded.
    host={'prompt.txt','request.json','request.json.tmp','prompt.txt.tmp','stdout.jsonl','stderr.log','result.md'}
    outputs=[]
    for f in sorted(JOB.rglob('*')):
        if not f.is_file() or f.relative_to(JOB).as_posix() in host: continue
        rel=f.relative_to(JOB).as_posix()
        assert rel!='handoff-locks.json'
        outputs.append({'path':rel,'sha256':sha(f),'bytes':f.stat().st_size,'kind':'validation_copy_or_workfile' if rel.startswith('build/validation-root/') else 'C_artifact_or_verification'})
    handoff={
        'artifact_type':'m1-local-three-counter-handoff','schema_version':1,
        'status':'冻结独立C；支持三字及有界继承，待根A，未接受未安装',
        'counter_task_id':TASK,'producer_task_id':'01a1109f-db65-7b52-b0f2-79b38596b972',
        'identity_source':'本job stdout.jsonl首条thread.started.thread_id，摘录build/identity.json',
        'input_path_base':str(REPO),'output_path_base':str(JOB),
        'input_locks':incoming,'output_locks':outputs,
        'readable_review_path':COMMON,'readable_review_sha256':sha(JOB/COMMON),
        'counter_index_path':f'{BASE}/counter-review-index.json',
        'receipt_candidate_path':state['counter_receipt_path'],'receipt_role':'counter-reviewer','receipt_status':'completed','receipt_count':182,
        'receipt_range':['RCP-20261006-2001','RCP-20261006-2182'],'review_of_range':['RCP-20261006-1001','RCP-20261006-1182'],
        'batch_count':182,'scope_count':2093,'new_literary_paragraphs_read':35,
        'unchanged_scope_count':2090,'local_changed_scope_count':3,
        'scope_recommendations':{'approved':2036,'unresolvable':57},
        'candidate_critical_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'candidate_accepted_chains':0,'A_generated':False,'formal_transaction':False,
        'reading_limit':'仅35段新文学核读及实差/共同理由；182批结构和锁链全量校验，未重读全书或全部锁定文档',
        'stopping_boundary':'M1前件独立反审；M2版本衔接和一切正式状态留根另处置；冻结即停',
        'self_exclusion':'handoff本身不自锁；宿主维护文件不作固定输出锁',
    }
    writej('handoff-locks.json',handoff)
    print(json.dumps({'handoff_sha256':sha(JOB/'handoff-locks.json'),'counter_review_sha256':sha(JOB/COMMON),'inputs':len(incoming),'outputs':len(outputs),'frozen':True},ensure_ascii=False))

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1] in {'prepare','freeze'}
    (prepare if sys.argv[1]=='prepare' else freeze)()
