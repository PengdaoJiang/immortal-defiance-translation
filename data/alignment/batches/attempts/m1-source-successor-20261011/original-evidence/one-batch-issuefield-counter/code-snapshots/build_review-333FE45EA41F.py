"""Materialize this task's authored C opinions and receipt; never signs P or A."""
from pathlib import Path
import csv, io, json, sys
from datetime import datetime, timezone
sys.dont_write_bytecode = True
from verify_counter import JOB, REPO, PJOB, BASE, OLD, BID, PNEW, TASK, j, sha, rows, first
CNEW=f'data/alignment/batches/{BID}.m3-thirty-issuefield-20261011.counter-review.json'
NOTES={
'SU-001103':'同意只将BT-06/07从本unresolvable行issue_ids移出，保留TITLE。TITLE仍detected及unresolved-source-condition；两项修补仍approved及repair-applied，完整patch、lineage、notes及原P/C/A均保留。第1117章无题未解。P0001仅霖→霜；P0026仅首个发令名霜→霖，受令者青霜不变。原源hash、notes和状态不变，原校字判断按确切DX→EB→EE链继承，不作新校字。',
'SU-001104':'完整scope记录及源hash逐字节不变，保PATCH-GLOBAL-0001说明与原approved。DX阶段已裁的邻接输入变化照确切链继承；本次完整manifest也未变，没有新增正文变动或全文阅读。',
'SU-001105':'完整scope记录、源hash、空issue_ids和PATCH-GLOBAL-0001说明均不变；沿原批P/C/A继承approved及原阅读责任。',
'SU-001106':'完整scope记录、源hash、空issue_ids和PATCH-GLOBAL-0101说明均不变；沿原批P/C/A继承approved及原阅读责任。',
'SU-001107':'完整scope记录不变，原无活动未决问题及approved判断按原链继承。notes中的全文阅读由原任务承担，不改署为本C的新全文审读。',
'SU-001108':'完整scope记录、源hash、空issue_ids和PATCH-GLOBAL-0100说明均不变；沿原批P/C/A继承approved及原阅读责任。',
'SU-001109':'完整scope记录、源hash、notes及空issue_ids不变；原无活动未决问题的approved判断和旧阅读责任按准确原链继承。',
'SU-001110':'完整scope记录、源hash、notes及空issue_ids不变；原无活动未决问题的approved判断和旧阅读责任按准确原链继承。',
'SU-001111':'完整scope记录不变；PATCH-GLOBAL-0001与Preserved variants TYPO-CAND-0005说明两者均保，未把保留异文变成新增校字。approved及原阅读责任按原链继承。',
'SU-001112':'完整scope记录、源hash、notes及空issue_ids不变；原无活动未决问题的approved判断和旧阅读责任按准确原链继承。',
'SU-001113':'完整scope记录、源hash、notes及空issue_ids不变；原无活动未决问题的approved判断和旧阅读责任按准确原链继承。',
'SU-001114':'完整scope记录、源hash、空issue_ids和PATCH-NUM-0006说明均不变；沿原批P/C/A继承approved及原阅读责任，本次不新增题号修改。'
}
def target(rel):
    p=(JOB/rel).resolve()
    assert p.is_relative_to(JOB) and p.name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    assert not (JOB/'handoff-locks.json').exists(),'Frozen'
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
def wj(rel,x): target(rel).write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
def wt(rel,fields,records):
    s=io.StringIO(newline=''); w=csv.DictWriter(s,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(records)
    target(rel).write_bytes(s.getvalue().encode('utf-8'))
def loc(root,rel): return {'path':rel,'sha256':sha(root/rel),'bytes':(root/rel).stat().st_size}
def recheck():
    assert first(JOB/'stdout.jsonl')=={'type':'thread.started','thread_id':TASK}
    for x in j(JOB/f'{BASE}/input-locks.counter.json')['inputs']: assert sha(REPO/x['path'])==x['sha256'],('input drift',x['path'])
def main():
    recheck()
    new=j(PJOB/PNEW); inherited=j(PJOB/f'{BASE}/inheritance.json')
    verify=j(JOB/f'{BASE}/verification.counter.json')
    assert new['producer_task_id']!=TASK
    assert list(NOTES)==[x['scope_id'] for x in new['scope_records']]
    sr=[]
    for rec in new['scope_records']:
        sid=rec['scope_id']
        sr.append({'scope_id':sid,'scope_subject_sha256':rec['scope_subject_sha256'],'recommendation':'unresolvable' if sid=='SU-001103' else 'approved','source_critical_sha256':rec['source_critical_sha256'],'review_basis':'issue_ids表示差分及准确原链继承' if sid=='SU-001103' else '完整未变scope记录及准确原链继承','notes':NOTES[sid],'inherited_producer_receipt_id':'RCP-20261011-1098','inherited_review_receipt_id':'RCP-20261011-2098','inherited_adjudication_receipt_id':'RCP-20261011-3098','governed_changed_fields':['issue_ids'] if sid=='SU-001103' else []})
    wj(f'{BASE}/inheritance.counter.json',{'task_id':TASK,'batch_id':BID,'reviewed_new_producer':loc(PJOB,PNEW),'reviewed_producer_inheritance':loc(PJOB,f'{BASE}/inheritance.json'),'original_chain_records_verbatim':inherited['inherited_chain_original_records'],'common_adjudication':loc(REPO,f'{OLD}/adjudication.md'),'original_batch_mapping':loc(REPO,f'{OLD}/batches/{BID}.json'),'scope_reviews':sr,'old_chain_lifecycle':'本C不改原1098/2098/3098；旧C2098只接原P1098，不接新P4001；正式生命周期交根。','new_chain':'P4001→本C4002；未生成A4003或任何未来身份。','earlier_chain':'2026-10-06本批1098/2098/3098及更早全文责任按原映射继承，不重署。','other_181_batches':'不重签、不作新文学反审；原manifest仅核锁。','original_reading_responsibility_unchanged':True})
    wj(CNEW,{'schema_version':1,'dossier_type':'m1-alignment-batch-counter-review','stage':'M1','batch_id':BID,'producer_receipt_id':'RCP-20261011-4001','producer_output_sha256':sha(PJOB/PNEW),'subject_sha256':new['subject_sha256'],'scope_reviews':sr,'counter_reviewer_task_id':TASK,'producer_task_id':new['producer_task_id'],'context_policy':'full-context','reviewed_producer_path':PNEW,'reviewed_input_manifest':{'path':new['input_manifest_path'],'sha256':new['input_manifest_sha256']},'reviewed_producer_freeze':loc(PJOB,f'{BASE}/freeze-confirmation.md'),'readable_review':loc(JOB,f'{BASE}/counter-review.md'),'reading_scope':loc(JOB,f'{BASE}/reading-scope.counter.md'),'inheritance':loc(JOB,f'{BASE}/inheritance.counter.json'),'verification':loc(JOB,f'{BASE}/verification.counter.json'),'input_locks':loc(JOB,f'{BASE}/input-locks.counter.json'),'path_resolution':{'new_producer_root':str(PJOB),'original_chain_and_manifest_root':str(REPO),'counter_outputs_root':str(JOB),'archive_rule':'仅归档本C清单内的data文件；引用P与旧链按各自确切根读取，不改任何已有锁。'},'blocking_findings':[],'review_scope':'完整本批12scope；只判断SU-001103 issue_ids表示及其余未变文学责任的准确继承，不重开30处校字或2093范围。','status':'completed','accepted':False,'formal_installation':False,'candidate_status':'本真实独立C完成，支持准确新表示；须新适格A裁定及根正式合并，单行探针不是整批接受QA。'})
    p_receipt=rows(PJOB/f'{BASE}/producer-receipts.candidate.tsv')[0]
    fields=list(p_receipt)
    stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    c_receipt=dict(zip(fields,['RCP-20261011-4002',TASK,'counter-reviewer','M1',BID,sha(PJOB/PNEW),CNEW,sha(JOB/CNEW),'RCP-20261011-4001','full-context','completed',stamp,'真实独立中文C；完整12scope表示及继承，保TITLE未决；仅候选未登记，待适格A。']))
    wt(f'{BASE}/counter-review-receipts.candidate.tsv',fields,[c_receipt])
    # Exact P/C byte mirrors only for the unmodified standard receipt validator.
    for root,rel in [(PJOB,PNEW),(JOB,CNEW)]: target('validation/root/'+rel).write_bytes((root/rel).read_bytes())
    wt('validation/pc-receipts.input.tsv',fields,[p_receipt,c_receipt])
    sys.path.insert(0,str(REPO/'scripts'))
    import novel_pipeline as p
    p.ROOT=JOB/'validation/root'
    report=p.validate_task_receipts(JOB/'validation/pc-receipts.input.tsv')
    assert report['valid'] and report['accepted_chains']==0,report['errors']
    review=j(JOB/CNEW); errors=[]
    errors+=p._required_object_keys(review,p.M1_ALIGNMENT_REVIEW_REQUIRED_KEYS,label='C')
    records=p._records_by_declared_scope_set(review['scope_reviews'],list(NOTES),label='scope_reviews',errors=errors)
    for rec in new['scope_records']:
        i,v=records[rec['scope_id']]
        errors+=p._required_object_keys(v,p.M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS,label=str(i))
        assert v['scope_subject_sha256']==rec['scope_subject_sha256']
        assert v['recommendation'] in p.CHINESE_REVIEW_STATUSES
    assert not errors,errors
    wj('validation/pc-receipt-validation.json',{k:v for k,v in report.items() if k not in ['by_id','rows']})
    wj('validation/counter-artifact-validation.json',{'task_id':TASK,'checked_at':stamp,'valid':True,'scope_count':len(records),'required_keys_checked_with_standard_helpers':True,'producer_output_sha256':sha(PJOB/PNEW),'counter_output_sha256':sha(JOB/CNEW),'subject_sha256':review['subject_sha256'],'manifest_sha256':new['input_manifest_sha256'],'pc_receipt_chain_valid':True,'accepted_chains':0,'adjudicator_created':False,'complete_M1_acceptance_QA':False})
    recheck()
    print(json.dumps({'C':sha(JOB/CNEW),'receipt':c_receipt,'PC_validation':{k:v for k,v in report.items() if k not in ['by_id','rows']}},ensure_ascii=False,indent=2))

def freeze():
    recheck()
    c=j(JOB/CNEW); v=j(JOB/'validation/counter-artifact-validation.json')
    assert v['counter_output_sha256']==sha(JOB/CNEW)
    assert j(JOB/'validation/pc-receipt-validation.json')['valid']
    for key in ['readable_review','reading_scope','inheritance','verification','input_locks']:
        x=c[key]; assert sha(JOB/x['path'])==x['sha256']
    receipt=rows(JOB/f'{BASE}/counter-review-receipts.candidate.tsv')
    assert len(receipt)==1 and receipt[0]['task_id']==TASK and receipt[0]['status']=='completed'
    assert receipt[0]['output_sha256']==sha(JOB/CNEW) and receipt[0]['input_sha256']==sha(PJOB/PNEW)
    stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    confirmation=f'''# 本 C 准确稿确认与冻结

本人实际任务 `{TASK}`，身份来源是本job首thread.started，确认本批12项反审及可读理由为本人判断，已经完成并冻结。

- 标准C：`{CNEW}`
- C SHA-256：`{sha(JOB/CNEW)}`
- 受审P SHA-256：`{sha(PJOB/PNEW)}`
- subject：`{c['subject_sha256']}`
- 标准manifest：`{c['reviewed_input_manifest']['sha256']}`
- 本人唯一候选收据：RCP-20261011-4002，review_of4001，counter-reviewer/completed。

支持SU-001103.issue_ids只保TITLE，维持unresolvable；两处修补、完整来源、12个源hash、其余11项及所有未变责任继承。未发现返修项。P/C收据标准检查valid、accepted_chains=0；单行before/after仍不完整，未运行整批M1接受。本人不承担A、不生成4003、不改旧C2098链，不正式合并。输入锁冻结前复核相符，正式B571／7A44／D82B保持。

冻结时间：{stamp}。下游按handoff准确锁消费；此后不得改本稿。冻结即停。
'''
    target(f'{BASE}/freeze-confirmation.counter.md').write_bytes(confirmation.encode('utf-8'))
    rels=[p.relative_to(JOB).as_posix() for folder in ['data','validation'] for p in (JOB/folder).rglob('*') if p.is_file()]
    rels += ['verify_counter.py','build_review.py']
    locks=[loc(JOB,rel) for rel in sorted(rels)]
    ol=f'{BASE}/output-locks.counter.json'
    wj(ol,{'task_id':TASK,'path_base':str(JOB),'frozen_at':stamp,'outputs':locks,'self_lock':'handoff-locks.json绑定本文件'})
    locks.append(loc(JOB,ol))
    handoff={'schema_version':1,'task_id':TASK,'identity_source':'本job stdout.jsonl首thread.started.thread_id','role':'counter-reviewer','stage':'M1','scope_id':BID,'context_policy':'full-context','status':'completed and frozen; independent adjudication required','accepted':False,'formal_installation':False,'formal_receipt_registered':False,'frozen_at':stamp,'input_path_base':str(REPO),'producer_path_base':str(PJOB),'output_path_base':str(JOB),'reviewed_producer':loc(PJOB,PNEW),'counter_review':loc(JOB,CNEW),'subject_sha256':c['subject_sha256'],'scope_subject_sha256':c['scope_reviews'][0]['scope_subject_sha256'],'standard_input_manifest':c['reviewed_input_manifest'],'readable_review':loc(JOB,f'{BASE}/counter-review.md'),'reading_scope':loc(JOB,f'{BASE}/reading-scope.counter.md'),'input_locks':loc(JOB,f'{BASE}/input-locks.counter.json'),'output_manifest':loc(JOB,ol),'receipt':receipt[0],'future_A':'RCP-20261011-4003仅预留；本job未生成A身份、工件或收据。','recommendation':'支持准确表示；SU-001103仍unresolvable，其余11项按确切原链继承approved。','blocking_findings':[],'scope_count':12,'limitations':'不是全书新读或30项新校字；单行validator仍batch不完整，PC accepted_chains=0；标准正式接受QA交根。','inheritance':'DX→EB→EE原判断、源修及全部未决保留；C2098不分叉，其余181批不重签。','archive_files':[x for x in locks if x['path'].startswith('data/')],'output_locks':locks,'validation_mirrors':'validation/root下P/C为原字节寻址副本，不是重新发行或新的权威版本。','main_task_retains_sole_formal_merge':True,'stop_boundary':'冻结即停；待新适格A；无M4/TP5、试译、全文翻译或外发。','handoff_self_lock':'handoff-locks.sha256'}
    # Final mutating operations; no further work or rewrite after the freeze.
    raw=(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    target('handoff-locks.sha256').write_bytes((__import__('hashlib').sha256(raw).hexdigest().upper()+'  handoff-locks.json\n').encode('ascii'))
    target('handoff-locks.json').write_bytes(raw)
    print(json.dumps({'frozen':True,'C_sha256':sha(JOB/CNEW),'handoff_sha256':sha(JOB/'handoff-locks.json'),'output_count':len(locks)},ensure_ascii=False))
if __name__=='__main__':
    if sys.argv[1:]==['--freeze']: freeze()
    else: main()
