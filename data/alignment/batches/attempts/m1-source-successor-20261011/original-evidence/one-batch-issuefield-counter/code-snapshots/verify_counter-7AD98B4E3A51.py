"""Read-only upstream audit; all reports stay in this C job. No P writer is run."""
from pathlib import Path
import csv, hashlib, json, sys
from datetime import datetime, timezone
sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
REPO = Path('.')
PJOB = REPO/'build/cli-construction/m1-one-batch-issuefield-successor-20261011-eh/job-01'
DX = REPO/'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
BASE = 'data/alignment/carryover/m3-thirty-issuefield-20261011'
OLD = 'data/alignment/carryover/m3-thirty-20261011'
BID = 'M1-V08-20'
PNEW = f'data/alignment/batches/{BID}.m3-thirty-issuefield-20261011.production.json'
POLD = f'data/alignment/batches/{BID}.m3-thirty-20261011.production.json'
TASK = '01a129ea-43a3-7b31-b685-e912d494e109'
def j(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rows(p):
    with p.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
def write(rel, obj):
    p=(JOB/rel).resolve()
    assert p.is_relative_to(JOB) and not (JOB/'handoff-locks.json').exists()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
def first(p):
    with p.open(encoding='utf-8') as f: return json.loads(f.readline())

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
    identities={'C':first(JOB/'stdout.jsonl'),'P':first(PJOB/'stdout.jsonl')}
    assert identities['C']=={'type':'thread.started','thread_id':TASK}
    assert identities['P']=={'type':'thread.started','thread_id':'01a129e0-09df-7372-bcd4-245b735bda10'}
    checked={}
    def check(path, expected=None, purpose='机械核锁，不等于全文阅读'):
        actual=sha(path)
        if expected: assert actual==expected,(str(path),actual,expected)
        checked[str(path)]={'path':path.relative_to(REPO).as_posix(),'sha256':actual,'bytes':path.stat().st_size,'purpose':purpose}
        return actual
    ph=j(PJOB/'handoff-locks.json')
    check(PJOB/'handoff-locks.json',(PJOB/'handoff-locks.sha256').read_text().split()[0])
    check(PJOB/'handoff-locks.sha256')
    for x in ph['output_locks']: check(PJOB/x['path'],x['sha256'],'新P完整输出锁；文学阅读范围另记')
    il=j(PJOB/f'{BASE}/input-locks.json')
    for x in il['inputs']: check(REPO/x['path'],x['sha256'],'P声明依赖独立核锁；不继承其阅读声明')
    old=j(REPO/POLD); new=j(PJOB/PNEW); diff=j(PJOB/f'{BASE}/exact-old-new.json')
    inheritance=j(PJOB/f'{BASE}/inheritance.json')
    for stem,key in [('m1-approved-thirty-successor-20261011-dx','DX'),('m1-thirty-successor-counter-20261011-eb','EB'),('m3-rolling-source-title-org-closures-20261011-ee','EE')]:
        root=REPO/f'build/cli-construction/{stem}/job-01'
        identities[key]=first(root/'stdout.jsonl')
        receipt=inheritance['inherited_chain_original_records'][['DX','EB','EE'].index(key)]
        assert identities[key]['thread_id']==receipt['task_id']
        check(root/receipt['output_path'],receipt['output_sha256'])
        check(REPO/receipt['output_path'],receipt['output_sha256'])
    chain=inheritance['inherited_chain_original_records']
    actual_chain=[]
    for kind in ['producer','counter-review','adjudication']:
        actual_chain += [x for x in rows(REPO/f'{OLD}/{kind}-receipts.candidate.tsv') if x['scope_id']==BID]
    assert actual_chain==chain
    assert chain[1]['input_sha256']==chain[0]['output_sha256'] and chain[2]['input_sha256']==chain[1]['output_sha256']
    assert chain[1]['review_of_receipt_id']==chain[0]['receipt_id'] and chain[2]['review_of_receipt_id']==chain[1]['receipt_id']
    assert len({x['thread_id'] for x in identities.values()})==5
    mapping=j(REPO/f'{OLD}/batches/{BID}.json')
    for x in mapping['prior_accepted_chain']: check(REPO/x['output_path'],x['output_sha256'])
    assert old['scope_records'][1:]==new['scope_records'][1:]
    assert [k for k in old['scope_records'][0] if old['scope_records'][0][k]!=new['scope_records'][0][k]]==['scope_subject_sha256','issue_ids']
    def rawtail(p):
        s=p.read_bytes(); return s[s.index(b'    {\n      "scope_id": "SU-001104"'):s.index(b'\n  ],\n  "producer_task_id"')]
    assert rawtail(REPO/POLD)==rawtail(PJOB/PNEW)
    assert [k for k in diff['old_governed_row'] if diff['old_governed_row'][k]!=diff['new_governed_row'][k]]==['issue_ids']
    assert new['input_manifest_sha256']==old['input_manifest_sha256']==ph['standard_input_manifest']['sha256']
    rel=j(PJOB/f'{BASE}/preserved-relations.json')
    ids=[x['issue_id'] for x in rel['issues']]
    assert rel['issues']==[x for x in rows(DX/'data/editorial/issues.tsv') if x['issue_id'] in ids]
    assert rel['issue_scopes']==[x for x in rows(DX/'data/editorial/issue-scopes.tsv') if x['scope_id']=='SU-001103']
    assert [(x['status']) for x in rel['issues']]==['detected','approved','approved']
    assert [x['relation'] for x in rel['issue_scopes']]==['unresolved-source-condition','repair-applied','repair-applied']
    assert rel['candidate_patches']==[x for x in j(DX/'data/editorial/patches.json')['patches'] if x['issue_id'] in ids]
    assert rel['source_patch_lineage']==[x for x in j(REPO/f'{OLD}/source-patch-lineage.inherited.json')['patches'] if x['issue_id'] in ids]
    for x in rel['source_patch_lineage']:
        for a,b in [('proposal_path','proposal_sha256'),('anchor_path','anchor_sha256'),('counter_review_path','counter_review_sha256'),('adjudication_path','adjudication_sha256')]: check(REPO/x[a],x[b])
        z=x['candidate_patch_record']; o=z['expected']; n=z['replacement'][0]
        delta=[(i,a,b) for i,(a,b) in enumerate(zip(o,n)) if a!=b]
        assert len(o)==len(n)
        assert delta==([(11,'霖','霜')] if x['patch_id'].endswith('06') else [(14,'霜','霖')])
    # Preserve all old unresolved relations by exact matching, not a new literary audit.
    unresolved=[x for x in rows(REPO/'data/editorial/issue-scopes.tsv') if x['relation']=='unresolved-source-condition']
    assert len(unresolved)==59
    assert unresolved==[x for x in rows(DX/'data/editorial/issue-scopes.tsv') if x['relation']=='unresolved-source-condition']
    # Manifest protection only; no reading/review of the other 181 batches.
    indexpath=DX/f'{OLD}/batch-index.json'
    dxh=j(DX/'handoff-locks.json')
    indexlock=next(x for x in dxh['output_locks'] if x['path']==f'{OLD}/batch-index.json')
    check(indexpath,indexlock['sha256']); check(REPO/f'{OLD}/batch-index.json',indexlock['sha256'])
    index=j(indexpath)
    assert len(index['batches'])==182
    for x in index['batches']:
        check(REPO/x['manifest_path'],x['manifest_sha256'],'182份原候选manifest仅核锁，非跨批文学反审')
        assert sha(DX/x['manifest_path'])==x['manifest_sha256']
    source_manifest_locks=[]
    for x in dxh['output_locks']:
        if x['path'].startswith('build/manifests/'):
            check(DX/x['path'],x['sha256']); source_manifest_locks.append(x)
    sys.path.insert(0,str(REPO/'scripts'))
    import novel_pipeline as p
    config=p.load_config(); p.validate_baseline_manifest(config)
    _,_,lines,_=p.read_and_validate_baseline(config)
    p.ROOT=DX
    records,_=p.apply_patches(lines,config); corpus=p.segment_corpus(records,lines,config)
    critical_hash=p.sha256_bytes(('\r\n'.join(x.text for x in records)+'\r\n').encode('utf-8'))
    assert critical_hash==sha(DX/'build/zh-critical.txt')
    batch=next(x for x in p.chinese_alignment_batches(corpus) if x['batch_id']==BID)
    manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
    assert manifest==j(REPO/new['input_manifest_path'])
    assert p.canonical_payload_sha256(manifest)==new['input_manifest_sha256']
    scopes={x['scope_id']:x for x in p.chinese_alignment_scopes(corpus)}
    before={}; after={}; findings=[]
    for a,b in zip(old['scope_records'],new['scope_records']):
        sid=a['scope_id']; assert sid==b['scope_id']
        for rec,target in [(a,before),(b,after)]:
            target[sid]={**scopes[sid],'review_status':rec['review_status'],'issue_ids':';'.join(rec['issue_ids']),'notes':rec['notes']}
            assert target[sid]['source_critical_sha256']==rec['source_critical_sha256']
            assert p.governed_subject_sha256(target[sid],exclude_status=False)==rec['scope_subject_sha256']
        findings.append({'scope_id':sid,'old_scope_subject_sha256':a['scope_subject_sha256'],'new_scope_subject_sha256':b['scope_subject_sha256'],'source_critical_sha256':b['source_critical_sha256'],'source_hash_unchanged':a['source_critical_sha256']==b['source_critical_sha256'],'notes_unchanged':a['notes']==b['notes'],'status_unchanged':a['review_status']==b['review_status'],'governed_changed_fields':[k for k in before[sid] if before[sid][k]!=after[sid][k]]})
    assert p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],before)==old['subject_sha256']
    assert p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],after)==new['subject_sha256']
    assert before['SU-001103']==diff['old_governed_row'] and after['SU-001103']==diff['new_governed_row']
    assert new['subject_sha256']==sha(PJOB/new['subject_payload_path'])
    # Use the already-frozen two-file read-only mirror. Never invoke its writer.
    p.ROOT=PJOB/'validation/root'
    p.TASK_RECEIPTS_PATH=PJOB/f'{BASE}/producer-receipts.candidate.tsv'
    p.ISSUE_SCOPES_PATH=DX/'data/editorial/issue-scopes.tsv'
    reports={}
    for name in ['before','after']:
        result=p.validate_chinese_alignment(corpus,status_path=PJOB/f'validation/SU-001103.{name}.tsv')
        assert result==j(PJOB/f'validation/validator-{name}.json'),name
        reports[name]={k:v for k,v in result.items() if k in ['valid','complete_for_translation','row_count','final_batch_count','errors','warnings']}
    assert len(reports['before']['errors'])==5 and len(reports['after']['errors'])==1
    assert reports['before']['errors'][-1]==reports['after']['errors'][0]
    initial=j(PJOB/'validation/initial-attempt.json')
    assert initial['before_error_count']==3789 and initial['after_error_count']==3785
    for x in checked.values(): assert sha(REPO/x['path'])==x['sha256'],('drift',x['path'])
    write(f'{BASE}/input-locks.counter.json',{'task_id':TASK,'path_base':str(REPO),'inputs':list(checked.values()),'identity_records':identities,'identity_note':'stdout仅读取首thread.started，不锁仍在追加的整日志；阅读范围见reading-scope.counter.md'})
    write(f'{BASE}/verification.counter.json',{'task_id':TASK,'checked_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'kind':'本C独立只读机械核验；不替代文学意见或A','producer_output_lock_count':len(ph['output_locks']),'producer_input_lock_count':len(il['inputs']),'pipeline_sha256':sha(REPO/'scripts/novel_pipeline.py'),'batch_id':BID,'scope_count':12,'scopes':findings,'scope_records_other_11_byte_identical':True,'manifest_sha256':new['input_manifest_sha256'],'old_batch_subject_sha256':old['subject_sha256'],'new_batch_subject_sha256':new['subject_sha256'],'candidate_critical_sha256':critical_hash,'candidate_patch_sha256':sha(DX/'data/editorial/patches.json'),'candidate_manifests_protected':182,'source_manifest_locks':source_manifest_locks,'original_unresolved_relations_unchanged':59,'source_patch_and_lineage_records_equal':2,'validator_reports_reproduced_exactly':True,'validator_reports':reports,'initial_attempt_preserved':initial,'formal_files_written':0,'m1_assemble_run':False,'complete_acceptance_QA_run':False,'accepted':False,'input_recheck_passed':True})
    print(json.dumps({'checked_inputs':len(checked),'P_outputs':len(ph['output_locks']),'scope_count':12,'old_new_fields':findings[0]['governed_changed_fields'],'remaining_errors':reports['after']['errors'],'subject':new['subject_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
