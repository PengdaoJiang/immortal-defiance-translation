"""Freeze completed local C after integrity checks; never writes upstream."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, csv, sys

ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02'
assert not (JOB/'handoff-locks.json').exists(), 'Frozen: stop'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def obj(p):return json.loads(p.read_text(encoding='utf-8'))
def filelock(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}
inputs=obj(JOB/'input-locks.json');qa=obj(JOB/'qa-report.json');d=obj(JOB/'delta-dispositions.json');rs=obj(JOB/'reading-scope.json')
assert qa['passed'] and not qa['failures']
for x in inputs['inputs']:assert sha((ROOT/x['path']).read_bytes())==x['sha256'],x['path']
assert sha((P/'handoff-locks.json').read_bytes())==inputs['producer_handoff_sha256']=='4FA66BADF9CF4283B42ECF680EECFFBF8ABE8D2649E3F3C8CE49A1356886358D'
assert inputs['counter_reviewer_task_id']==json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id']
assert inputs['counter_reviewer_task_id']!=inputs['producer_task_id']
assert [x['producer_operation_index_0_based'] for x in d['operations']]==list(range(182))
assert [x['producer_operation_index_0_based'] for x in d['operations'] if not x['current_adoption_supported']]==[5]
with (JOB/'use-review.tsv').open(encoding='utf-8',newline='') as f:uses=list(csv.DictReader(f,delimiter='\t'))
assert [int(x['use_index_0_based']) for x in uses]==list(range(175))
assert len(rs['actual_read_anchors'])==518 and sum(x['count'] for x in rs['continuous_ranges'])==516
reserved={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
names=['counter-review.md','delta-dispositions.json','use-review.tsv','review-source-context.jsonl','reading-scope.md','reading-scope.json','sources-review.md','input-locks.json','initial-input-observations.json','identity-evidence.json','qa-report.json','prepare-context.py','assemble-review.py','validate-review.py','freeze-review.py']
assert not (set(names)&reserved)
assert all((JOB/n).is_file() and (JOB/n).stat().st_size>0 for n in names)
for n in names:
    if n.endswith('.json'):obj(JOB/n)
print(json.dumps({'pre_freeze_integrity':'pass','inputs':len(inputs['inputs']),'outputs':len(names),'operations':182,'uses':175,'current_blocked_operations':[5],'qa_checks':qa['checks']},ensure_ascii=False))
if '--check-only' in sys.argv:raise SystemExit(0)
h={
 'counter_reviewer_task_id':inputs['counter_reviewer_task_id'],
 'identity_source':'Own job stdout.jsonl first thread.started only; host log is mutable and not included in frozen outputs.',
 'identity_event':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline()),
 'producer_task_id':inputs['producer_task_id'],
 'role':'counter-reviewer','stage':'M3','context_policy':'isolated-context',
 'status':'completed; frozen independent bilingual C; awaiting qualified distinct A; not accepted',
 'frozen_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
 'binding':inputs['binding'],
 'scope':'R1 1389/1390 common name and exactly 175 bindings; R2 SU-001518-P0010 and SU-001537-P0030 only.',
 'reviewed_producer_handoff':filelock(P/'handoff-locks.json'),
 'reviewed_producer_payloads':[filelock(P/n) for n in ['producer.md','precise-delta.json','use-bindings.json','source-context.jsonl','reading-scope.md','sources.md']],
 'input_manifest':filelock(JOB/'input-locks.json'),
 'inputs':inputs['inputs'],
 'outputs':[filelock(JOB/n) for n in names],
 'review_dossier':filelock(JOB/'counter-review.md'),
 'C_disposition':'Support current R1 and 1537 proposals for A. Support 1518 naming function and explicit conditional design only; block current Inner Realm installation.',
 'remaining_work':d['remaining_work'],
 'not_certified':'No whole 369 package or title package acceptance; no 1945 source correction; no future Chinese/English bytes; no formal PROJECT subject or receipt.',
 'qa':{'passed':True,'checks':qa['checks'],'scope':qa['scope']},
 'write_boundary':str(JOB),'source_formal_tables_receipts_old_locks_written':False,
 'Chinese_patch_produced':False,'A_signed':False,'accepted':False,'M3_passed':False,'stop_after_freeze':True}
out=JOB/'handoff-locks.json'
out.write_text(json.dumps(h,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'frozen_handoff':str(out),'sha256':sha(out.read_bytes()),'counter_review_sha256':sha((JOB/'counter-review.md').read_bytes()),'stop':True},ensure_ascii=False))
