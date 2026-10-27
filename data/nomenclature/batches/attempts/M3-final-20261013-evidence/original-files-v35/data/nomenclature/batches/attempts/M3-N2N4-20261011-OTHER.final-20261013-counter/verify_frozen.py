"""Read-only verification of this job's frozen output and declared input locks."""
import hashlib
import json
import pathlib

JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path('.')

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

errors = []
out = load(JOB/'output-locks.json')
for entry in out['files']:
    p = (JOB/entry['path']).resolve()
    if p.parent != JOB:
        errors.append('Output outside this job: '+entry['path'])
    elif not p.is_file() or sha(p) != entry['sha256'] or p.stat().st_size != entry['bytes']:
        errors.append('Frozen output mismatch: '+entry['path'])
inp = load(JOB/'input-locks.json')
for entry in inp['files']:
    p = ROOT/entry['path']
    if not p.is_file() or sha(p) != entry['sha256'] or p.stat().st_size != entry['bytes']:
        errors.append('Declared input mismatch: '+entry['path'])
c = load(JOB/'counter-review.json')
qa = load(JOB/'applicable-qa.json')
if qa['status'] != 'pass' or qa['errors']:
    errors.append('Applicable QA is not pass')
if c['counter_reviewer_task_id'] != out['task_id'] or c['producer_output_sha256'] != out['producer_output_sha256']:
    errors.append('Identity/producer mismatch')
print(json.dumps({'output_files':len(out['files']), 'input_files':len(inp['files']),
    'counter_review_sha256':sha(JOB/'counter-review.json'),
    'output_lock_sha256':sha(JOB/'output-locks.json'), 'errors':errors},ensure_ascii=False,indent=2))
raise SystemExit(1 if errors else 0)
