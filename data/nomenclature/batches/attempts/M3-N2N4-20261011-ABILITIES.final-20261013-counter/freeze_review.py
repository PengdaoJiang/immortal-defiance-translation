"""Freeze completed local C artifacts. Never changes upstream or host files."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
assert not (JOB/'output-locks.json').exists(),'Already frozen'
review=json.loads((JOB/'counter-review.json').read_text('utf-8'))
qa=json.loads((JOB/'qa.json').read_text('utf-8'))
assert qa['result']=='pass-scoped-C-contract' and not qa['errors']
assert len(review['item_reviews'])==171
for x in json.loads((JOB/'input-locks.json').read_text('utf-8'))['inputs']:
    assert sha(ROOT/x['path'])==x['sha256'],x['path']
files=['counter-review.json','review.md','item-assessment.md','item-reasons.tsv',
       'reading-scope.md','reading-log.jsonl','input-locks.json','identity-witness.json',
       'qa.json','source-windows.jsonl','source-version-delta.json',
       'producer-lossless-view.jsonl','producer-delta-reading.txt',
       'producer-compact-reading.txt','producer-reading-view.txt',
       'read_review_inputs.py','review_inspect.py','assemble_review.py','freeze_review.py']
out={'schema_version':1,'task_id':review['counter_reviewer_task_id'],'role':'counter-reviewer',
     'batch_id':review['batch_id'],'frozen':True,'frozen_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
     'producer_output_sha256':review['producer_output_sha256'],'subject_sha256':review['subject_sha256'],
     'candidate_receipt_id':'RCP-20261013-6011','status':'completed-not-adjudicated',
     'outputs':[{'path':f,'sha256':sha(JOB/f),'bytes':(JOB/f).stat().st_size} for f in files],
     'limits':'No registry row, A disposition, accepted M3 status, or future-byte approval. This lock excludes host-owned files and itself.'}
(JOB/'output-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for r in out['outputs']:assert sha(JOB/r['path'])==r['sha256']
print(json.dumps({'frozen':True,'output_files':len(files),'counter_review_sha256':sha(JOB/'counter-review.json'),'review_md_sha256':sha(JOB/'review.md'),'output_locks_sha256':sha(JOB/'output-locks.json'),'recommendations':review['counts']},ensure_ascii=False))
