"""Confirm exact authored bytes and freeze this producer's finite handoff once."""
from pathlib import Path
import csv
import hashlib
import json
from datetime import datetime, timezone

JOB=Path(__file__).resolve().parent
REPO=Path('.')
BASE='data/alignment/carryover/m3-thirty-issuefield-20261011'
PRODUCTION='data/alignment/batches/M1-V08-20.m3-thirty-issuefield-20261011.production.json'
TASK='01a129e0-09df-7372-bcd4-245b735bda10'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def readj(p): return json.loads(p.read_text(encoding='utf-8'))
def writej(rel,x):
    p=(JOB/rel).resolve()
    assert p.is_relative_to(JOB) and not p.exists()
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
def entry(p): return {'path':p.relative_to(JOB).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}

assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())=={'type':'thread.started','thread_id':TASK}
inputs=readj(JOB/f'{BASE}/input-locks.json')
for x in inputs['inputs']:
    assert sha(REPO/x['path'])==x['sha256'], ('Input drift',x['path'])
for rel,expected in {
    'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'data/editorial/patches.json':'7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA',
    'data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'scripts/novel_pipeline.py':'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A',
}.items(): assert sha(REPO/rel)==expected
prod=readj(JOB/PRODUCTION)
old=readj(REPO/'data/alignment/batches/M1-V08-20.m3-thirty-20261011.production.json')
assert sha(JOB/PRODUCTION)=='50ADB6AC2479FC15C3FDA7A98F806983476A0E6CB0AE84B12DF86CF9B34EB72E'
assert prod['producer_task_id']==TASK
assert prod['scope_records'][1:]==old['scope_records'][1:]
rec0=prod['scope_records'][0]
assert rec0['issue_ids']==['ISSUE-TITLE-0001'] and rec0['review_status']=='unresolvable'
assert prod['input_manifest_sha256']==old['input_manifest_sha256']==sha(REPO/prod['input_manifest_path'])
assert sha(JOB/prod['subject_payload_path'])==prod['subject_sha256']
assert sha(JOB/prod['inheritance']['common_reasoning']['path'])==prod['inheritance']['common_reasoning']['sha256']
assert sha(JOB/prod['inheritance']['mapping_path'])==prod['inheritance']['mapping_sha256']
assert sha(JOB/f'validation/root/{PRODUCTION}')==sha(JOB/PRODUCTION)
with (JOB/f'{BASE}/producer-receipts.candidate.tsv').open(encoding='utf-8',newline='') as f:
    receipts=list(csv.DictReader(f,delimiter='\t'))
assert len(receipts)==1
receipt=receipts[0]
assert receipt['receipt_id']=='RCP-20261011-4001' and receipt['status']=='completed' and receipt['role']=='producer'
assert receipt['task_id']==TASK and receipt['review_of_receipt_id']=='' and receipt['output_path']==PRODUCTION
assert receipt['output_sha256']==sha(JOB/PRODUCTION) and receipt['input_sha256']==prod['input_manifest_sha256']
rv=readj(JOB/'validation/producer-receipt-validation.json')
assert rv=={'valid':True,'receipt_count':1,'accepted_chains':0,'errors':[]}
v=readj(JOB/f'{BASE}/verification.json')
assert len(v['validator_before_field_errors'])==4 and v['validator_after_field_errors']==[]
assert v['validator_after_valid'] is False and v['validator_after_complete_for_translation'] is False
assert len(v['validator_after_remaining_errors'])==1 and 'batch-atomic' in v['validator_after_remaining_errors'][0]
assert len(list((JOB/'data/alignment/batches').glob('*.json')))==1
stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
confirmation=f'''# 准确成稿确认与冻结

本人实际任务 `{TASK}`，本job首条thread.started身份，2026-10-11，确认以下准确字节由本人承担此次治理表示生产责任。

- 标准单批P：`{PRODUCTION}`
- P输出SHA-256：`{sha(JOB/PRODUCTION)}`
- 本批subject：`{prod['subject_sha256']}`
- SU-001103 scope subject：`{rec0['scope_subject_sha256']}`
- 实际标准input manifest：`{prod['input_manifest_path']}`
- input SHA-256：`{prod['input_manifest_sha256']}`
- 新候选收据：RCP-20261011-4001，producer/completed，M1-V08-20。

已亲自阅读原P及新稿完整精确差分，核对旧新单行载荷、继承理由与标准有限自检。唯一治理变化为SU-001103.issue_ids只留TITLE；两处已裁校字、unresolvable、notes、题名章界、所有源hash/manifest及其余11scope保持。相关issues与repair-applied关系完整保留。原文学P/C/A责任及原1098/2098/3098记录不改署、不分叉。

本P确认并冻结上述准确文件；新subject未获新独立C/A，accepted chains为0；单行validator仍明确不完整，不能代表M1已通过。根接续独立C/A并唯一办理正式安装。其它181批及全部正式文件未改。本次产物只在本job。

冻结时刻：{stamp}。下游不得改写已冻结字节。冻结后本任务停止。
'''
(JOB/f'{BASE}/freeze-confirmation.md').write_bytes(confirmation.encode('utf-8'))
all_outputs=[p for p in JOB.rglob('*') if p.is_file() and (p.relative_to(JOB).parts[0] in {'data','validation'} or p.name in {'prepare_issuefield.py','freeze_issuefield.py'})]
output_locks=[entry(p) for p in sorted(all_outputs)]
writej(f'{BASE}/output-locks.json',{'task_id':TASK,'path_base':str(JOB),'frozen_at':stamp,'outputs':output_locks,'self_lock':'由本job handoff-locks.json绑定本文件，避免自引用hash。'})
output_locks.append(entry(JOB/f'{BASE}/output-locks.json'))
for x in output_locks: assert sha(JOB/x['path'])==x['sha256']
handoff={
    'schema_version':1,'task_id':TASK,'identity_source':'本job stdout.jsonl 首条thread.started.thread_id',
    'role':'producer','stage':'M1','scope_id':'M1-V08-20','context_policy':'full-context',
    'status':'completed and frozen; new independent C/A required','accepted':False,
    'formal_installation':False,'formal_receipt_registered':False,'frozen_at':stamp,
    'input_path_base':str(REPO),'output_path_base':str(JOB),
    'production':entry(JOB/PRODUCTION),'subject_sha256':prod['subject_sha256'],
    'scope_subject_sha256':rec0['scope_subject_sha256'],
    'standard_input_manifest':{'path':prod['input_manifest_path'],'sha256':prod['input_manifest_sha256'],'resolution':'仓库根已归档原字节；内含四表锁指向DX完整候选，尚未正式安装。'},
    'readable_producer':entry(JOB/f'{BASE}/producer.md'),
    'producer_confirmation':entry(JOB/f'{BASE}/freeze-confirmation.md'),
    'input_locks':entry(JOB/f'{BASE}/input-locks.json'),
    'output_manifest':entry(JOB/f'{BASE}/output-locks.json'),
    'receipt':receipt,
    'future_CA':'RCP-20261011-4002/4003仅预留，未生成工件、身份或收据；必须交新独立C/A。',
    'literary_delta':'仅SU-001103.issue_ids从TITLE+BT-06+BT-07收窄为TITLE；status仍unresolvable；零新校字。',
    'preserved':'完整DX四表、EDEE patch、D9A4 critical、两条repair-applied、notes、12scope源hash/manifest及其它11scope治理字节、原P/C/A和源修追溯。',
    'inheritance':'DX→EB→EE准确链及其全文责任保原署名；原1098/2098/3098生命周期交根，C2098不分叉；其余181批不重签。',
    'limited_QA':{'field_errors_before':4,'field_errors_after':0,'validator_valid':False,'complete_for_translation':False,'reason':'临时表仅一行，batch-atomic不完整；无新C/A。','producer_receipt_valid':True,'accepted_chains':0,'m1_assemble_run':False},
    'archive_files':[x for x in output_locks if x['path'].startswith('data/')],
    'output_locks':output_locks,
    'validation_mirror':'仅本job validation/root中的两个原字节文件用于函数寻址，不是新的P权威来源或完整候选根。',
    'main_task_retains_sole_formal_merge':True,
    'stop_boundary':'冻结即停；由根接新独立C/A；不M4/TP5、试译、全文翻译或外发。',
    'handoff_self_lock':'handoff-locks.sha256（准确文件hash，不参与自身hash）'
}
writej('handoff-locks.json',handoff)
handoff_hash=sha(JOB/'handoff-locks.json')
(JOB/'handoff-locks.sha256').write_bytes((handoff_hash+'  handoff-locks.json\n').encode('ascii'))
print(json.dumps({'frozen':True,'task_id':TASK,'producer_sha256':sha(JOB/PRODUCTION),'subject_sha256':prod['subject_sha256'],'handoff_sha256':handoff_hash,'output_files_locked':len(output_locks),'receipt_id':receipt['receipt_id'],'accepted':False},ensure_ascii=False,indent=2))
