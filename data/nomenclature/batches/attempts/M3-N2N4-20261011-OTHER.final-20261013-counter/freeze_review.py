"""Freeze only authored deliverables in this job; refuses an existing lock."""
import hashlib
import json
import pathlib

JOB = pathlib.Path(__file__).resolve().parent
target = JOB/'output-locks.json'
if target.exists():
    raise SystemExit('Already frozen; no rewrite.')
qa = json.loads((JOB/'applicable-qa.json').read_text(encoding='utf-8'))
assert qa['status']=='pass' and not qa['errors']
fixed = [
    'counter-review.json','review.md','item-opinions.tsv','use-review.md','n2-review.md',
    'reading-scope.md','identity.json','findings.json','input-locks.json','applicable-qa.json',
    'handoff.md','read-log.jsonl','audit_read.py','audit_scope.py','build_review.py',
    'verify_frozen.py','freeze_review.py','working-findings.md',
]
support = [p.name for pattern in ('view-map-*.json','unseen-view-*.json','source-window-*.jsonl') for p in JOB.glob(pattern)]
files=[]
for name in sorted(set(fixed+support)):
    p=JOB/name
    assert p.is_file() and p.parent==JOB
    raw=p.read_bytes()
    files.append({'path':name,'sha256':hashlib.sha256(raw).hexdigest().upper(),'bytes':len(raw)})
lock={'schema_version':1,'task_id':'01a13436-53f5-7a70-8230-a8267fe9de00',
      'role':'counter-reviewer','batch_id':'M3-N2N4-20261011-OTHER',
      'producer_output_sha256':'382EBA0395137F678E10BE9346EB96E9118AF8F4FBA4740E85BE285F77F744F2',
      'counter_review_sha256':next(x['sha256'] for x in files if x['path']=='counter-review.json'),
      'status':'frozen independent C; 127 recommended accepted, 2 rework-required; no A or M3 acceptance',
      'paths_relative_to':'this job directory','files':files,
      'exclusions':'Host-maintained prompt/request/stdout/stderr/result files, transient __pycache__, and this lock itself are not output artifacts.'}
with target.open('x',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'frozen_files':len(files),'output_lock_sha256':hashlib.sha256(target.read_bytes()).hexdigest().upper()},indent=2))
