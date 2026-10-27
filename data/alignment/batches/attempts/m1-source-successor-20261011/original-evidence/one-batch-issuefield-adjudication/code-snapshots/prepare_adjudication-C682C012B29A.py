"""This job's finite audit and A artifacts; never executes an upstream writer."""
from pathlib import Path
import csv, hashlib, io, json, sys
from datetime import datetime, timezone
sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
REPO = Path('.')
PJOB = REPO/'build/cli-construction/m1-one-batch-issuefield-successor-20261011-eh/job-01'
CJOB = REPO/'build/cli-construction/m1-one-batch-issuefield-counter-20261011-ej/job-01'
DX = REPO/'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
BASE = 'data/alignment/carryover/m3-thirty-issuefield-20261011'
OLD = 'data/alignment/carryover/m3-thirty-20261011'
BID = 'M1-V08-20'
STEM = f'data/alignment/batches/{BID}.m3-thirty-issuefield-20261011'
PN, CN, AN = (STEM+'.'+s+'.json' for s in ('production','counter-review','adjudication'))
TASK = '01a129f3-0a20-7d60-b685-b0ad11f51e97'
RATIONALES = [
    '接受P的唯一issue_ids收窄及C意见，TITLE仍detected／unresolved-source-condition，本地第1117章无题仍未解，裁unresolvable。BT-06/07仅移出未决字段，approved／repair-applied、完整patch、lineage、notes及源hash保留。P0001仅霖→霜且不添记忆机制，P0026仅首名霜→霖、受令青霜不变；原源修按DX→EB→EE及直接源修链继承，本A不重新校字。',
    '接受C的未变继承意见，完整记录与源hash、空issue_ids、PATCH-GLOBAL-0001说明保留，裁approved。DX阶段是邻接输入变化，本轮整个manifest也不变；没有新增正文变动或全文审读。',
    '接受完整未变记录及C意见，保空issue_ids、源hash和PATCH-GLOBAL-0001说明，继承approved及原阅读责任。',
    '接受完整未变记录及C意见，保空issue_ids、源hash和PATCH-GLOBAL-0101说明，继承approved及原阅读责任。',
    '接受未变载荷及C的继承意见，裁approved；原无活动未决问题判断及Full alignment reading归原链，不改署为本A的新全文阅读。',
    '接受完整未变记录及C意见，保空issue_ids、源hash和PATCH-GLOBAL-0100说明，继承approved及原阅读责任。',
    '接受完整未变记录、空issue_ids与C意见，裁approved；原无活动未决问题结论、notes及全文阅读责任按确切旧链继承。',
    '接受完整未变记录、空issue_ids与C意见，裁approved；原无活动未决问题结论、notes及全文阅读责任按确切旧链继承。',
    '接受C保留异文的明确意见，裁approved；PATCH-GLOBAL-0001及Preserved variants TYPO-CAND-0005说明两者原样保留，未把异文改作校字，原阅读责任不改署。',
    '接受完整未变记录、空issue_ids与C意见，裁approved；原无活动未决问题结论、notes及全文阅读责任按确切旧链继承。',
    '接受完整未变记录、空issue_ids与C意见，裁approved；原无活动未决问题结论、notes及全文阅读责任按确切旧链继承。',
    '接受完整未变记录及C意见，保空issue_ids、源hash与PATCH-NUM-0006说明，继承approved及原阅读责任；本轮不另改题号。',
]

def j(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def now(): return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def rows(p):
    with p.open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def first(p):
    with p.open(encoding='utf-8') as f: return json.loads(f.readline())
def target(rel):
    p=(JOB/rel).resolve()
    assert p.is_relative_to(JOB) and p.name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
    p.parent.mkdir(parents=True,exist_ok=True)
    return p
def wj(rel,x): target(rel).write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
def wt(rel,fields,rs):
    s=io.StringIO(newline=''); w=csv.DictWriter(s,fieldnames=fields,delimiter='\t',lineterminator='\n'); w.writeheader();w.writerows(rs)
    target(rel).write_bytes(s.getvalue().encode('utf-8'))
def loc(root,rel): return {'path':rel,'sha256':sha(root/rel),'bytes':(root/rel).stat().st_size}
def recheck():
    assert first(JOB/'stdout.jsonl')=={'type':'thread.started','thread_id':TASK}
    for x in j(JOB/f'{BASE}/input-locks.adjudication.json')['inputs']:
        assert sha(REPO/x['path'])==x['sha256'],('input drift',x['path'])

def main():
    assert not (JOB/'handoff-locks.json').exists()
    checked={}
    def check(path,expected=None,purpose='机械核锁；实际阅读范围另记'):
        actual=sha(path)
        if expected: assert actual==expected,(str(path),actual,expected)
        checked[str(path)]={**loc(REPO,path.relative_to(REPO).as_posix()),'purpose':purpose}
        return actual
    ph,ch=j(PJOB/'handoff-locks.json'),j(CJOB/'handoff-locks.json')
    check(PJOB/'handoff-locks.json','289A3E3D41EA2E41AC8D3B7C2A307E844B0627A4C8E28AEFD064EC517E8A0ECB')
    check(CJOB/'handoff-locks.json','25628B96F264B86458D390AF0F765E9FF936E80B4759E79DFA91EF1CB968684E')
    for root,h in [(PJOB,ph),(CJOB,ch)]:
        for x in h['output_locks']: check(root/x['path'],x['sha256'])
        for x in j(root/h['input_locks']['path'])['inputs']: check(REPO/x['path'],x['sha256'],'锁定依赖核同，不转署上游阅读')
    ident={'A':first(JOB/'stdout.jsonl'),'P':first(PJOB/'stdout.jsonl'),'C':first(CJOB/'stdout.jsonl')}
    assert ident['A']=={'type':'thread.started','thread_id':TASK}
    assert ident['P']['thread_id']==ph['task_id'] and ident['C']['thread_id']==ch['task_id']
    new,review=j(PJOB/PN),j(CJOB/CN)
    old=j(REPO/f'data/alignment/batches/{BID}.m3-thirty-20261011.production.json')
    diff=j(PJOB/f'{BASE}/exact-old-new.json'); inherited=j(PJOB/f'{BASE}/inheritance.json')
    original=inherited['inherited_chain_original_records']
    oldjobs=[DX,REPO/'build/cli-construction/m1-thirty-successor-counter-20261011-eb/job-01',REPO/'build/cli-construction/m3-rolling-source-title-org-closures-20261011-ee/job-01']
    for label,root,r,kind in zip(['DX','EB','EE'],oldjobs,original,['producer','counter-review','adjudication']):
        ident[label]=first(root/'stdout.jsonl'); assert ident[label]['thread_id']==r['task_id']
        check(root/r['output_path'],r['output_sha256']); check(REPO/r['output_path'],r['output_sha256'])
        assert [x for x in rows(REPO/f'{OLD}/{kind}-receipts.candidate.tsv') if x['scope_id']==BID]==[r]
    assert len({v['thread_id'] for v in ident.values()})==6
    assert original[1]['review_of_receipt_id']==original[0]['receipt_id'] and original[2]['review_of_receipt_id']==original[1]['receipt_id']
    mapping=j(REPO/f'{OLD}/batches/{BID}.json')
    for x in mapping['prior_accepted_chain']: check(REPO/x['output_path'],x['output_sha256'])
    prior=mapping['prior_producer_inheritance_reference']
    check(REPO/prior['mapping_path'],prior['mapping_sha256'])
    check(REPO/prior['common_reasoning']['path'],prior['common_reasoning']['sha256'])
    assert old['scope_records'][1:]==new['scope_records'][1:]
    def tail(p):
        b=p.read_bytes(); return b[b.index(b'    {\n      "scope_id": "SU-001104"'):b.index(b'\n  ],\n  "producer_task_id"')]
    assert tail(REPO/original[0]['output_path'])==tail(PJOB/PN)
    assert [k for k in old['scope_records'][0] if old['scope_records'][0][k]!=new['scope_records'][0][k]]==['scope_subject_sha256','issue_ids']
    assert [k for k in diff['old_governed_row'] if diff['old_governed_row'][k]!=diff['new_governed_row'][k]]==['issue_ids']
    rel=j(PJOB/f'{BASE}/preserved-relations.json'); ids=[x['issue_id'] for x in rel['issues']]
    assert rel['issues']==[x for x in rows(DX/'data/editorial/issues.tsv') if x['issue_id'] in ids]
    assert rel['issue_scopes']==[x for x in rows(DX/'data/editorial/issue-scopes.tsv') if x['scope_id']=='SU-001103']
    assert [x['status'] for x in rel['issues']]==['detected','approved','approved']
    assert [x['relation'] for x in rel['issue_scopes']]==['unresolved-source-condition','repair-applied','repair-applied']
    assert rel['candidate_patches']==[x for x in j(DX/'data/editorial/patches.json')['patches'] if x['issue_id'] in ids]
    assert rel['source_patch_lineage']==[x for x in j(REPO/f'{OLD}/source-patch-lineage.inherited.json')['patches'] if x['issue_id'] in ids]
    for x in rel['source_patch_lineage']:
        for a,b in [('proposal_path','proposal_sha256'),('anchor_path','anchor_sha256'),('counter_review_path','counter_review_sha256'),('adjudication_path','adjudication_sha256')]: check(REPO/x[a],x[b])
        o=x['candidate_patch_record']['expected']; n=x['candidate_patch_record']['replacement'][0]
        assert len(o)==len(n)
        assert [(i,a,b) for i,(a,b) in enumerate(zip(o,n)) if a!=b]==([(11,'霖','霜')] if x['patch_id'].endswith('06') else [(14,'霜','霖')])
    unresolved=[x for x in rows(REPO/'data/editorial/issue-scopes.tsv') if x['relation']=='unresolved-source-condition']
    assert len(unresolved)==59 and unresolved==[x for x in rows(DX/'data/editorial/issue-scopes.tsv') if x['relation']=='unresolved-source-condition']
    pv=j(PJOB/f'{BASE}/verification.json'); cv=j(CJOB/f'{BASE}/verification.counter.json')
    for name in ('before','after'):
        r=j(PJOB/f'validation/validator-{name}.json')
        assert {k:r[k] for k in cv['validator_reports'][name]}==cv['validator_reports'][name]
    assert len(cv['validator_reports']['before']['errors'])==5 and len(cv['validator_reports']['after']['errors'])==1
    assert j(PJOB/'validation/initial-attempt.json')==cv['initial_attempt_preserved']
    # Original pipeline only. Whole-source bytes are processed mechanically, not read as literary review.
    sys.path.insert(0,str(REPO/'scripts'))
    import novel_pipeline as p
    config=p.load_config();p.validate_baseline_manifest(config)
    _,_,lines,_=p.read_and_validate_baseline(config)
    p.ROOT=DX;records,_=p.apply_patches(lines,config);corpus=p.segment_corpus(records,lines,config)
    critical=p.sha256_bytes(('\r\n'.join(x.text for x in records)+'\r\n').encode('utf-8'))
    assert critical==sha(DX/'build/zh-critical.txt')
    batch=next(x for x in p.chinese_alignment_batches(corpus) if x['batch_id']==BID)
    manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
    assert manifest==j(REPO/new['input_manifest_path'])
    assert p.canonical_payload_sha256(manifest)==new['input_manifest_sha256']==old['input_manifest_sha256']
    scopes={x['scope_id']:x for x in p.chinese_alignment_scopes(corpus)}
    payloads=[]
    for production in (old,new):
        data={}
        for x in production['scope_records']:
            sid=x['scope_id'];data[sid]={**scopes[sid],'review_status':x['review_status'],'issue_ids':';'.join(x['issue_ids']),'notes':x['notes']}
            assert data[sid]['source_critical_sha256']==x['source_critical_sha256']
            assert p.governed_subject_sha256(data[sid],exclude_status=False)==x['scope_subject_sha256']
        assert p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],data)==production['subject_sha256']
        payloads.append(data)
    before,after=payloads
    assert before['SU-001103']==diff['old_governed_row'] and after['SU-001103']==diff['new_governed_row']
    assert new['subject_sha256']==sha(PJOB/new['subject_payload_path'])
    assert review['subject_sha256']==new['subject_sha256'] and len(review['scope_reviews'])==12
    for x,y in zip(new['scope_records'],review['scope_reviews']):
        assert x['scope_id']==y['scope_id'] and x['scope_subject_sha256']==y['scope_subject_sha256'] and x['review_status']==y['recommendation']
    wj(f'{BASE}/input-locks.adjudication.json',{'task_id':TASK,'path_base':str(REPO),'inputs':list(checked.values()),'identity_records':ident,'identity_note':'只读取各job首thread.started；持续追加的stdout不作整文件锁；实际阅读另记。'})
    sr=[]
    for x,reason in zip(new['scope_records'],RATIONALES):
        sr.append({'scope_id':x['scope_id'],'scope_subject_sha256':x['scope_subject_sha256'],'source_critical_sha256':x['source_critical_sha256'],'disposition':x['review_status'],'rationale':reason,'inherited_producer_receipt_id':'RCP-20261011-1098','inherited_review_receipt_id':'RCP-20261011-2098','inherited_adjudication_receipt_id':'RCP-20261011-3098','governed_changed_fields':['issue_ids'] if x['scope_id']=='SU-001103' else []})
    wj(f'{BASE}/inheritance.adjudication.json',{'task_id':TASK,'batch_id':BID,'original_chain_records_verbatim':original,'original_batch_mapping':loc(REPO,f'{OLD}/batches/{BID}.json'),'common_adjudication':loc(REPO,f'{OLD}/adjudication.md'),'scope_adjudications':sr,'old_lifecycle':'1098/2098/3098生命周期交根；不将旧C2098接到新P4001，原身份与责任不改。','new_chain':'P4001→C4002→A4003，三真实独立任务，仅本A收据在本job新发行。','other_181_batches':'按原准确链继承，不重签。','original_reading_responsibility_unchanged':True})
    a={'schema_version':1,'dossier_type':'m1-alignment-batch-adjudication','stage':'M1','batch_id':BID,'producer_receipt_id':'RCP-20261011-4001','review_receipt_id':'RCP-20261011-4002','review_output_sha256':sha(CJOB/CN),'subject_sha256':new['subject_sha256'],'disposition':'accepted','scope_adjudications':sr,'adjudicator_task_id':TASK,'producer_task_id':ph['task_id'],'counter_reviewer_task_id':ch['task_id'],'context_policy':'full-context','reviewed_producer':loc(PJOB,PN),'reviewed_counter':loc(CJOB,CN),'reviewed_input_manifest':loc(REPO,new['input_manifest_path']),'readable_adjudication':loc(JOB,f'{BASE}/adjudication.md'),'reading_scope':loc(JOB,f'{BASE}/reading-scope.adjudication.md'),'inheritance':loc(JOB,f'{BASE}/inheritance.adjudication.json'),'input_locks':loc(JOB,f'{BASE}/input-locks.adjudication.json'),'verification_path':f'{BASE}/verification.adjudication.json','blocking_findings':[],'formal_installation':False,'formal_receipt_registered':False,'acceptance_boundary':'本A采用准确新表示及十二scope继承；全M1标准接受验证、安装和旧链生命周期由主任务办理，不签未来M2/M3。','path_resolution':{'producer_root':str(PJOB),'counter_root':str(CJOB),'old_chain_manifest_root':str(REPO),'adjudicator_root':str(JOB)}}
    wj(AN,a)
    pr=rows(PJOB/f'{BASE}/producer-receipts.candidate.tsv'); cr=rows(CJOB/f'{BASE}/counter-review-receipts.candidate.tsv')
    assert pr==[ph['receipt']] and cr==[ch['receipt']]
    ar={'receipt_id':'RCP-20261011-4003','task_id':TASK,'role':'adjudicator','stage':'M1','scope_id':BID,'input_sha256':sha(CJOB/CN),'output_path':AN,'output_sha256':sha(JOB/AN),'review_of_receipt_id':'RCP-20261011-4002','context_policy':'full-context','status':'accepted','created_at':now(),'notes':'实际独立中文A；采用单一字段后继及十二scope继承，TITLE仍未决；仅候选未登记，正式QA与安装交根。'}
    wt(f'{BASE}/adjudication-receipts.candidate.tsv',list(ar),[ar])
    # Original P/C artifacts and receipt records are mirrored only as validation inputs.
    mirror=JOB/'validation/root'
    for root,relpath in [(PJOB,PN),(CJOB,CN),(JOB,AN)]+[(DX,x) for x in p.M1_ALIGNMENT_INPUT_PATHS]:
        target('validation/root/'+relpath).write_bytes((root/relpath).read_bytes())
    wt('validation/pca-receipts.input.tsv',list(ar),pr+cr+[ar])
    p.ROOT=mirror
    rv=p.validate_task_receipts(JOB/'validation/pca-receipts.input.tsv')
    receipt_report={k:v for k,v in rv.items() if k not in ['rows','by_id']}
    wj('validation/pca-receipt-validation.json',receipt_report)
    errors=p.validate_m1_alignment_batch_artifacts(corpus,batch=batch,rows_by_scope=after,receipts=rv,producer_receipt_id=pr[0]['receipt_id'],review_receipt_id=cr[0]['receipt_id'],adjudication_receipt_id=ar['receipt_id'],dossier_path=PN,subject_sha256=new['subject_sha256'])
    wj('validation/batch-artifact-validation.json',{'valid':not errors,'errors':errors,'scope_count':12,'batch_id':BID,'function':'validate_m1_alignment_batch_artifacts','subject_sha256':new['subject_sha256'],'manifest_sha256':new['input_manifest_sha256'],'complete_M1_acceptance_QA_run':False})
    assert rv['valid'] and rv['accepted_chains']==1 and not errors,(receipt_report,errors)
    wj(f'{BASE}/verification.adjudication.json',{'task_id':TASK,'checked_at':now(),'scope':'本A有限自检，非另一个机械核验者','input_lock_count':len(checked),'P_output_lock_count':len(ph['output_locks']),'C_output_lock_count':len(ch['output_locks']),'pipeline_sha256':sha(REPO/'scripts/novel_pipeline.py'),'scope_count':12,'old_batch_subject_sha256':old['subject_sha256'],'new_batch_subject_sha256':new['subject_sha256'],'new_1103_subject_sha256':new['scope_records'][0]['scope_subject_sha256'],'manifest_sha256':new['input_manifest_sha256'],'manifest_recomputed_equal':True,'eleven_scope_records_byte_identical':True,'source_hashes_notes_statuses_unchanged':True,'only_governed_delta':{'scope_id':'SU-001103','field':'issue_ids','before':diff['old_governed_row']['issue_ids'],'after':diff['new_governed_row']['issue_ids']},'preserved_patches_lineage':2,'original_unresolved_relations_equal':59,'original_unresolved_terminal_dispositions_inherited':57,'candidate_patch_sha256':sha(DX/'data/editorial/patches.json'),'candidate_critical_sha256':critical,'upstream_single_row_reports':cv['validator_reports'],'upstream_single_row_reexecution_by_this_A':False,'upstream_C_exact_reproduction_inherited':True,'initial_attempt_history':cv['initial_attempt_preserved'],'receipt_validation':receipt_report,'batch_artifact_validation':loc(JOB,'validation/batch-artifact-validation.json'),'formal_files_written':0,'m1_assemble_run':False,'complete_M1_acceptance_QA_run':False,'future_M2_M3_signed':False})
    recheck()
    print(json.dumps({'A_sha256':sha(JOB/AN),'checked_inputs':len(checked),'receipt_validation':receipt_report,'batch_artifact_errors':errors},ensure_ascii=False,indent=2))

def freeze():
    recheck();a=j(JOB/AN);ar=rows(JOB/f'{BASE}/adjudication-receipts.candidate.tsv')
    assert len(ar)==1 and ar[0]['task_id']==TASK and ar[0]['status']=='accepted' and ar[0]['output_sha256']==sha(JOB/AN)
    assert ar[0]['input_sha256']==sha(CJOB/CN) and ar[0]['review_of_receipt_id']=='RCP-20261011-4002'
    for key in ['readable_adjudication','reading_scope','inheritance','input_locks']:
        x=a[key];assert sha(JOB/x['path'])==x['sha256']
    assert sha(JOB/AN)==sha(JOB/'validation/root'/AN)
    rv=j(JOB/'validation/pca-receipt-validation.json'); av=j(JOB/'validation/batch-artifact-validation.json')
    assert rv['valid'] and rv['accepted_chains']==1 and av['valid']
    stamp=now()
    confirm=f'''# 本A准确稿确认与冻结

实际任务 `{TASK}`，取本job首thread.started。本人确认完整本批有效P/C及必要旧链已依阅读说明审读，对十二scope明确处分，采用准确单一表示后继，未新增校字或未来M2/M3接受。

标准A：`{AN}`

A SHA-256：`{sha(JOB/AN)}`

subject：`{a['subject_sha256']}`

新C输入：`{sha(CJOB/CN)}`

本人候选收据RCP-20261011-4003，review_of4002，adjudicator/accepted。隔离标准收据核验valid、accepted_chains=1，本批十二scope工件检查零错。上游单行探针仍有batch不完整，不替代根全M1标准验收和正式安装。TITLE仍未解；其余十一项、两处已裁校字与原责任保留。

冻结时刻：{stamp}。正式文件、旧链生命周期均未改。此后仅消费确切锁定字节，冻结即停。
'''
    target(f'{BASE}/freeze-confirmation.adjudication.md').write_bytes(confirm.encode('utf-8'))
    rels=sorted([x.relative_to(JOB).as_posix() for directory in ['data','validation'] for x in (JOB/directory).rglob('*') if x.is_file()]+['prepare_adjudication.py'])
    locks=[loc(JOB,x) for x in rels]
    ol=f'{BASE}/output-locks.adjudication.json'
    wj(ol,{'task_id':TASK,'path_base':str(JOB),'frozen_at':stamp,'outputs':locks,'self_lock':'handoff-locks.json绑定本文件'})
    locks.append(loc(JOB,ol))
    handoff={'schema_version':1,'task_id':TASK,'identity_source':'本job stdout.jsonl 首thread.started.thread_id','role':'adjudicator','stage':'M1','scope_id':BID,'context_policy':'full-context','status':'accepted adjudication, frozen; formal QA and installation remain with main task','disposition':'accepted','formal_installation':False,'formal_receipt_registered':False,'frozen_at':stamp,'input_path_base':str(REPO),'producer_path_base':str(PJOB),'counter_path_base':str(CJOB),'output_path_base':str(JOB),'reviewed_producer':loc(PJOB,PN),'reviewed_counter':loc(CJOB,CN),'adjudication':loc(JOB,AN),'subject_sha256':a['subject_sha256'],'scope_subject_sha256':a['scope_adjudications'][0]['scope_subject_sha256'],'standard_input_manifest':a['reviewed_input_manifest'],'readable_adjudication':a['readable_adjudication'],'reading_scope':a['reading_scope'],'input_locks':a['input_locks'],'output_manifest':loc(JOB,ol),'receipt':ar[0],'receipt_candidate':loc(JOB,f'{BASE}/adjudication-receipts.candidate.tsv'),'scope_count':12,'scope_dispositions':{'unresolvable':['SU-001103'],'approved':[x['scope_id'] for x in a['scope_adjudications'][1:]]},'blocking_findings':[],'QA':{'receipt_valid':rv['valid'],'accepted_chains':rv['accepted_chains'],'batch_artifact_valid':av['valid'],'complete_M1_acceptance_QA_run':False,'m1_assemble_run':False,'upstream_single_row_still_incomplete':True},'inheritance':'DX→EB→EE及更早责任保原；旧1098/2098/3098生命周期交根，C2098不分叉，其余181批不重签。','archive_files':[x for x in locks if x['path'].startswith('data/')],'output_locks':locks,'validation_mirrors':'P/C与四表只为原标准函数寻址作准确字节副本，P/C收据仅验证输入复用，不重新发行。','main_task_retains_sole_formal_merge':True,'stop_boundary':'冻结即停；不M4/TP5、试译、全文翻译、外发或预签未来M2/M3。','handoff_self_lock':'handoff-locks.sha256'}
    raw=(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    target('handoff-locks.sha256').write_bytes((hashlib.sha256(raw).hexdigest().upper()+'  handoff-locks.json\n').encode('ascii'))
    target('handoff-locks.json').write_bytes(raw)
    print(json.dumps({'frozen':True,'A_sha256':sha(JOB/AN),'handoff_sha256':sha(JOB/'handoff-locks.json'),'output_count':len(locks)},ensure_ascii=False))

if __name__=='__main__':
    if sys.argv[1:]==['--freeze']: freeze()
    else: main()
