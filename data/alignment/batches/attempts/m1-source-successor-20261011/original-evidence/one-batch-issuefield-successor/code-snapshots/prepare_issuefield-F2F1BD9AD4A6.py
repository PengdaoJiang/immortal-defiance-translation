"""Finite M1 producer preparation; writes only this job, refuses a frozen job."""
from pathlib import Path
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
REPO = Path('.')
DX = REPO / 'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
BASE = 'data/alignment/carryover/m3-thirty-issuefield-20261011'
OLD = 'data/alignment/carryover/m3-thirty-20261011'
BID = 'M1-V08-20'
POLD = f'data/alignment/batches/{BID}.m3-thirty-20261011.production.json'
PNEW = f'data/alignment/batches/{BID}.m3-thirty-issuefield-20261011.production.json'
TASK = '01a129e0-09df-7372-bcd4-245b735bda10'
IDS = ['ISSUE-TITLE-0001', 'ISSUE-M3-PERSONS-ZH-20261007-BT-06', 'ISSUE-M3-PERSONS-ZH-20261007-BT-07']
STAMP = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding='utf-8'))

def target(rel):
    p = (JOB / rel).resolve()
    assert p.is_relative_to(JOB) and p.name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    p.parent.mkdir(parents=True, exist_ok=True)
    return p

def writej(rel, obj, canonical=False):
    text = json.dumps(obj, ensure_ascii=False, sort_keys=canonical, **({'separators': (',', ':')} if canonical else {'indent': 2}))
    target(rel).write_bytes((text + ('' if canonical else '\n')).encode('utf-8'))

def writetsv(rel, fields, rows):
    s = io.StringIO(newline='')
    w = csv.DictWriter(s, fieldnames=fields, delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    target(rel).write_bytes(s.getvalue().encode('utf-8'))

def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def lock(path, purpose, expected=None):
    actual = sha(path)
    if expected is not None:
        assert actual == expected, (path, actual, expected)
    return {'path': path.relative_to(REPO).as_posix(), 'sha256': actual, 'bytes': path.stat().st_size, 'purpose': purpose}

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: no regeneration'
    identity_line = (JOB/'stdout.jsonl').open(encoding='utf-8').readline()
    identity = json.loads(identity_line)
    assert identity == {'type': 'thread.started', 'thread_id': TASK}
    inputs = []
    def add(rel, purpose, expected=None):
        x=lock(REPO/rel,purpose,expected); inputs.append(x); return x
    add('scripts/novel_pipeline.py','读取标准字段、manifest、subject、装配与validator契约；只调用原函数','B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A')
    add(POLD,'完整本批旧P','BABCAE1ECE39493477815326DBFE6243A64010A94553FAA4E0D99CAA87F99C85')
    for kind,expected in [('counter-review','9C0BA93EA8FA3C53D8FA4EAC9B53FA123C2CA79F53A9D0D20985B83D9A124DCF'),('adjudication','982F6E2E6D50A663D1FEBBA5A3C56231C63E18D717A52AFF3D75599981F71B7C')]:
        add(f'data/alignment/batches/{BID}.m3-thirty-20261011.{kind}.json','完整本批旧审裁链',expected)
    add(f'{OLD}/adjudication.md','完整共同A，继承其本批结论和限度','F0EDEA9AF128656B7980A9217FF680BDCFA6B6B24671DBFDAA964AEDDEE08C7B')
    for stem,expected in [('m1-approved-thirty-successor-20261011-dx','5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786'),('m1-thirty-successor-counter-20261011-eb','D658AF0C8E900BCFDCC31574B63819F80C764AEBAFFFDC007A180981F7B495F4'),('m3-rolling-source-title-org-closures-20261011-ee','2DA1F11B0A59516BE27353CB4E49BF16F86FB35900A6CE94B5A4709243E76C21')]:
        add(f'build/cli-construction/{stem}/job-01/handoff-locks.json','直接P/C/A交接锁；仅本批及相关共同项消费',expected)
    for rel,purpose in [
        ('AGENTS.md','全文规则'),('data/governance/schema.md','全文收据契约'),
        ('build/cli-construction/root-m1-thirty-install-20261011/dry-run-failure.md','完整实际报错'),
        (f'{OLD}/producer.md','完整共同P'),(f'{OLD}/inheritance.md','继承与1103相关部分'),
        (f'{OLD}/counter-review.md','继承、未决与1103相关部分'),
        (f'{OLD}/batches/{BID}.json','本批责任、scope继承与有限输入差分核对'),
        (f'{OLD}/subjects/{BID}.json','本批旧subject全部字节'),
        (f'{OLD}/manifests/{BID}.candidate.json','标准本批输入manifest全部机械复算，未新读所有段落'),
        (f'{OLD}/source-patch-lineage.inherited.json','仅BT-06/07完整记录及其锁'),
        (f'{OLD}/exact-diff.json','仅1103P1/P26记录'),
        (f'{OLD}/local-dispositions.counter.json','仅1103P1/P26'),
        (f'{OLD}/local-dispositions.adjudication.json','仅1103P1/P26'),
        ('data/nomenclature/batches/attempts/M3-persons-20261007-chinese-local-final/adjudication.md','直接源修A之06/07条及局部限度'),
        ('project.json','标准配置机械读取'),('data/source/baseline.json','标准底本断言'),
        ('仙逆.txt','标准底本只读机械施用，非全文文学阅读'),
        ('build/zh-critical.txt','正式B571只读保护锁'),
        ('data/editorial/m2-chinese-nomenclature-snapshot.json','正式D82B只读保护锁'),
        ('data/alignment/zh-review.tsv','正式治理表只读保护锁'),
        ('data/governance/task-receipts.tsv','正式registry保护锁及本批历史记录；未改生命周期'),
        ('scripts/pipeline_governance.py','标准import依赖只读锁')]:
        add(rel,purpose)
    manifest=readj(REPO/f'{OLD}/manifests/{BID}.candidate.json')
    for x in manifest['locked_inputs']:
        add((DX/ x['path']).relative_to(REPO).as_posix(),'完整DX候选表只读核验；内容仅检查本批相关项',x['sha256'])
        add(x['path'],'正式四表只读保护锁')
    add((DX/'build/zh-critical.txt').relative_to(REPO).as_posix(),'完整候选D9A4只读hash','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
    inherited=[]
    for kind in ['producer','counter-review','adjudication']:
        rel=f'{OLD}/{kind}-receipts.candidate.tsv'
        add(rel,'仅本批旧候选收据原记录；不重签不分叉')
        inherited.extend(x for x in rows(REPO/rel) if x['scope_id']==BID)
    assert [x['receipt_id'] for x in inherited] == ['RCP-20261011-1098','RCP-20261011-2098','RCP-20261011-3098']
    for x in inherited: assert sha(REPO/x['output_path'])==x['output_sha256']
    assert inherited[1]['input_sha256']==inherited[0]['output_sha256'] and inherited[2]['input_sha256']==inherited[1]['output_sha256']
    assert len({x['task_id'] for x in inherited} | {TASK})==4
    # No source file writes. Candidate ROOT is a read-only input location for these calls.
    sys.path.insert(0,str(REPO/'scripts'))
    import novel_pipeline as p
    config=p.load_config()
    p.validate_baseline_manifest(config)
    _,_,lines,_=p.read_and_validate_baseline(config)
    p.ROOT=DX
    records,_=p.apply_patches(lines,config)
    corpus=p.segment_corpus(records,lines,config)
    critical_hash=p.sha256_bytes(('\r\n'.join(x.text for x in records)+'\r\n').encode('utf-8'))
    assert critical_hash==sha(DX/'build/zh-critical.txt')
    batch=next(x for x in p.chinese_alignment_batches(corpus) if x['batch_id']==BID)
    actual_manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
    assert actual_manifest==manifest
    manifest_hash=p.canonical_payload_sha256(actual_manifest)
    assert manifest_hash==sha(REPO/f'{OLD}/manifests/{BID}.candidate.json')
    old=readj(REPO/POLD)
    assert old['input_manifest_sha256']==manifest_hash
    scopes={x['scope_id']:x for x in p.chinese_alignment_scopes(corpus)}
    before={}
    for rec in old['scope_records']:
        sid=rec['scope_id']
        before[sid]={**scopes[sid], 'review_status':rec['review_status'], 'issue_ids':';'.join(rec['issue_ids']), 'notes':rec['notes']}
        assert p.governed_subject_sha256(before[sid],exclude_status=False)==rec['scope_subject_sha256']
    assert p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],before)==old['subject_sha256']
    after=copy.deepcopy(before)
    assert after['SU-001103']['issue_ids']==';'.join(IDS)
    after['SU-001103']['issue_ids']=IDS[0]
    new_scope=p.governed_subject_sha256(after['SU-001103'],exclude_status=False)
    new_subject=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],after)
    payload=[{'scope_id':sid,'scope_subject_sha256':p.governed_subject_sha256(after[sid],exclude_status=False)} for sid in batch['scope_ids']]
    writej(f'{BASE}/subjects/{BID}.json',payload,canonical=True)
    assert sha(JOB/f'{BASE}/subjects/{BID}.json')==new_subject
    issue_rows=[x for x in rows(DX/'data/editorial/issues.tsv') if x['issue_id'] in IDS]
    link_rows=[x for x in rows(DX/'data/editorial/issue-scopes.tsv') if x['scope_id']=='SU-001103']
    assert {(x['issue_id'],x['relation']) for x in link_rows if x['issue_id'] in IDS}=={(IDS[0],'unresolved-source-condition'),(IDS[1],'repair-applied'),(IDS[2],'repair-applied')}
    assert {x['issue_id']:x['status'] for x in issue_rows}=={IDS[0]:'detected',IDS[1]:'approved',IDS[2]:'approved'}
    patches=readj(DX/'data/editorial/patches.json')
    local_patches=[x for x in patches['patches'] if x['issue_id'] in IDS]
    lineage=readj(REPO/f'{OLD}/source-patch-lineage.inherited.json')
    local_lineage=[x for x in lineage['patches'] if x['issue_id'] in IDS]
    assert len(local_patches)==len(local_lineage)==2
    for x in local_lineage:
        assert x['candidate_patch_record'] in local_patches
        for pathkey,hashkey in [('proposal_path','proposal_sha256'),('anchor_path','anchor_sha256'),('counter_review_path','counter_review_sha256'),('adjudication_path','adjudication_sha256')]:
            add(x[pathkey],'BT-06/07上游原件hash核实；文学阅读不扩大为整件',x[hashkey])
    writej(f'{BASE}/preserved-relations.json',{'scope_id':'SU-001103','issues':issue_rows,'issue_scopes':link_rows,'candidate_patches':local_patches,'source_patch_lineage':local_lineage,'note': '仅有限摘录，原完整四表、30patch及追溯文件继续按输入锁继承，零修改。'})
    diff={'batch_id':BID,'scope_id':'SU-001103','old_subject_sha256':old['subject_sha256'],'new_subject_sha256':new_subject,'old_scope_subject_sha256':old['scope_records'][0]['scope_subject_sha256'],'new_scope_subject_sha256':new_scope,'unchanged_manifest_sha256':manifest_hash,'old_governed_row':before['SU-001103'],'new_governed_row':after['SU-001103'],'changed_governed_fields':['issue_ids'],'unchanged_scope_ids':batch['scope_ids'][1:]}
    writej(f'{BASE}/exact-old-new.json',diff)
    writej(f'{BASE}/inheritance.json',{'batch_id':BID,'inherited_chain_original_records':inherited,'inherited_mapping':{'path':f'{OLD}/batches/{BID}.json','sha256':sha(REPO/f'{OLD}/batches/{BID}.json')},'unchanged_scope_ids':batch['scope_ids'][1:],'all_source_hashes_manifest_notes_statuses_unchanged':True,'new_work':'仅SU-001103的issue_ids从TITLE+BT-06/07收窄为TITLE，新的精确subject交新C/A；原源修及全文文学责任保持。','old_chain_lifecycle':'本job不改旧1098/2098/3098；根按生命周期办理，C2098仍且仅反审原P1098。','other_181_batches':'保持旧链，不重签不生成。'})
    writej(f'{BASE}/identity.json',{'task_id':TASK,'identity_source':'本job stdout.jsonl 第一行 thread.started.thread_id','first_record':identity})
    # Readable reasoning is authored separately by this real producer, then locked here.
    assert (JOB/f'{BASE}/producer.md').exists()
    new=copy.deepcopy(old)
    new['subject_sha256']=new_subject
    new['scope_records'][0]['issue_ids']=[IDS[0]]
    new['scope_records'][0]['scope_subject_sha256']=new_scope
    new['producer_task_id']=TASK
    new['subject_payload_path']=f'{BASE}/subjects/{BID}.json'
    new['inheritance']={'mapping_path':f'{BASE}/inheritance.json','mapping_sha256':sha(JOB/f'{BASE}/inheritance.json'),'common_reasoning':{'path':f'{BASE}/producer.md','sha256':sha(JOB/f'{BASE}/producer.md')},'original_responsibility_unchanged':True,'new_work':'本批SU-001103 issue_ids字段语义收窄；仅新表示由本P负责，已裁源修及未变判断按准确DX→EB→EE链继承。'}
    new['candidate_status']='仅本次真实P完成；新subject待新独立C/A，未接受、登记或安装。'
    assert new['scope_records'][1:]==old['scope_records'][1:]
    assert {k:v for k,v in new['scope_records'][0].items() if k not in {'issue_ids','scope_subject_sha256'}}=={k:v for k,v in old['scope_records'][0].items() if k not in {'issue_ids','scope_subject_sha256'}}
    writej(PNEW,new)
    # Preserve exact unchanged scope-record blocks, including original whitespace.
    oldtext=(REPO/POLD).read_text(encoding='utf-8'); newtext=(JOB/PNEW).read_text(encoding='utf-8')
    def tail(text): return text[text.index('    {\n      "scope_id": "SU-001104"'):text.index('\n  ],\n  "producer_task_id"')]
    assert tail(oldtext).encode('utf-8')==tail(newtext).encode('utf-8')
    target(f'{BASE}/production.diff').write_bytes(''.join(difflib.unified_diff(oldtext.splitlines(keepends=True),newtext.splitlines(keepends=True),fromfile=POLD,tofile=PNEW)).encode('utf-8'))
    fields=list(inherited[0])
    receipt=dict(zip(fields,['RCP-20261011-4001',TASK,'producer','M1',BID,manifest_hash,PNEW,sha(JOB/PNEW),'','full-context','completed',STAMP,'仅SU-001103 issue_ids治理表示后继P；源修与未决保留，待新独立C/A，未登记。']))
    writetsv(f'{BASE}/producer-receipts.candidate.tsv',fields,[receipt])
    # Limited final-validator probe: one real row, no invented C/A or accepted receipt.
    # Only two byte-identical files are mirrored for read-only path resolution.
    mirror=target('validation/root/data/editorial/issues.tsv').parents[2]
    target('validation/root/data/editorial/issues.tsv').write_bytes((DX/'data/editorial/issues.tsv').read_bytes())
    target(f'validation/root/{PNEW}').write_bytes((JOB/PNEW).read_bytes())
    p.ROOT=mirror
    p.TASK_RECEIPTS_PATH=JOB/f'{BASE}/producer-receipts.candidate.tsv'
    registry_report=p.validate_task_receipts()
    assert registry_report['valid'],registry_report['errors']
    writej('validation/producer-receipt-validation.json',{k:v for k,v in registry_report.items() if k not in {'by_id','rows'}})
    p.ISSUE_SCOPES_PATH=DX/'data/editorial/issue-scopes.tsv'
    probes={}
    for name,row in [('before',before['SU-001103']),('after',after['SU-001103'])]:
        temp={k:'' for k in p.CHINESE_REVIEW_HEADER}
        temp.update(row)
        temp.update({'producer_receipt_id':'RCP-20261011-4001','dossier_path':PNEW,'updated_at':STAMP})
        rel=f'validation/SU-001103.{name}.tsv'
        writetsv(rel,p.CHINESE_REVIEW_HEADER,[temp])
        report=p.validate_chinese_alignment(corpus,status_path=JOB/rel)
        probes[name]=report
        writej(f'validation/validator-{name}.json',report)
    relevant=lambda r:[x for x in r['errors'] if any(i in x for i in IDS[1:])]
    assert len(relevant(probes['before']))==4 and not relevant(probes['after'])
    assert not probes['after']['valid'] and not probes['after']['complete_for_translation']
    for x in inputs: assert sha(REPO/x['path'])==x['sha256'], ('input drift',x['path'])
    writej(f'{BASE}/input-locks.json',{'task_id':TASK,'path_base':str(REPO),'standard_producer_input_manifest':{'path':new['input_manifest_path'],'sha256':manifest_hash},'inputs':list({x['path']:x for x in inputs}.values()),'reading_scope_path':f'{BASE}/reading-scope.md'})
    writej(f'{BASE}/verification.json',{'task_id':TASK,'verification_kind':'producer self-check, not independent C/A','pipeline_sha256':sha(REPO/'scripts/novel_pipeline.py'),'standard_functions':['validate_baseline_manifest','read_and_validate_baseline','apply_patches','segment_corpus','chinese_alignment_scopes','chinese_alignment_batches','chinese_alignment_batch_input_manifest','governed_subject_sha256','chinese_alignment_batch_subject_sha256','validate_chinese_alignment'],'batch_scope_count':len(batch['scope_ids']),'old_subject_sha256':old['subject_sha256'],'new_subject_sha256':new_subject,'old_scope_subject_sha256':old['scope_records'][0]['scope_subject_sha256'],'new_scope_subject_sha256':new_scope,'manifest_sha256':manifest_hash,'candidate_critical_sha256':critical_hash,'other_11_scope_record_bytes_equal':True,'all_notes_status_sourcehash_unchanged':True,'only_governed_change':'SU-001103.issue_ids','source_patches_changed':0,'formal_files_written':0,'inherited_inputs_unchanged':True,'validator_before_field_errors':relevant(probes['before']),'validator_after_field_errors':relevant(probes['after']),'validator_after_valid':probes['after']['valid'],'validator_after_complete_for_translation':probes['after']['complete_for_translation'],'validator_after_remaining_errors':probes['after']['errors'],'limitation':'仅一行字段核对，批剩余11scope未放入该临时表，完整batch与M1接受QA尚未运行；无新C/A。','m1_assemble_run':False,'new_counter_or_adjudication_artifacts_created':False})
    print(json.dumps({'producer_sha256':sha(JOB/PNEW),'subject_sha256':new_subject,'scope_subject_sha256':new_scope,'input_manifest_sha256':manifest_hash,'validator_after_errors':probes['after']['errors']},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
