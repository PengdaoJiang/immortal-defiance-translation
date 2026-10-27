"""Freeze only this job's explicit A output list after applicable QA passes."""
import datetime
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
assert not (JOB/'FREEZE.json').exists(), 'Already frozen: no rewrite'
assert not (JOB/'output-locks.json').exists(), 'Existing output lock must not be overwritten'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def load(name):
    return json.loads((JOB/name).read_text(encoding='utf-8'))

def write(name, value):
    with (JOB/name).open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(value, ensure_ascii=False, indent=2)+'\n')

A = load('adjudication.json')
qa = load('qa.json')
assert not qa['errors'] and not qa['failures']
assert not load('input-qa.json')['failures']
assert qa['adjudication_output_sha256'] == sha((JOB/'adjudication.json').read_bytes())
assert A['disposition'] == 'rework-required'
assert A['context_policy'] == 'full-context'
assert A['adjudicator_task_id'] == '01a13452-b981-7b53-bd74-7686caff5b54'
assert A['disposition_counts'] == {'accepted': 79, 'rework-required': 15}
for a in A['supporting_artifacts']:
    assert sha((JOB/a['path']).read_bytes()) == a['sha256'], a['path']

names = [
    'adjudication.json', 'adjudication.md', 'item-adjudications.md', 'item-decisions.tsv',
    'finding-dispositions.json', 'reading-scope.md', 'reading-notes.md', 'handoff.md',
    'identity.json', 'input-locks.json', 'source-reading-register.json',
    'input-qa.json', 'qa.json', 'receipt-candidate.tsv', 'observed-inputs.jsonl',
    'navigator.py', 'verify_inputs.py', 'build_adjudication.py', 'freeze_adjudication.py',
]
host_names = {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
assert not set(names) & host_names
assert len(set(names)) == len(names)
files = []
for name in names:
    data = (JOB/name).read_bytes()
    files.append({'path': name, 'sha256': sha(data), 'bytes': len(data)})
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
write('output-locks.json', {
    'schema_version': 1, 'batch_id': A['batch_id'], 'adjudicator_task_id': A['adjudicator_task_id'],
    'context_policy': 'full-context', 'disposition': 'rework-required', 'created_at': now,
    'files': files, 'exclusions': sorted(host_names) + ['output-locks.json', 'FREEZE.json'],
    'boundary': 'All listed bytes frozen. Host-maintained files excluded. No automatic acceptance, registration or approval of future repair bytes.'})
output_sha = sha((JOB/'output-locks.json').read_bytes())
write('FREEZE.json', {
    'schema_version': 1, 'batch_id': A['batch_id'], 'adjudicator_task_id': A['adjudicator_task_id'],
    'context_policy': 'full-context', 'status': 'frozen', 'adjudication_disposition': 'rework-required',
    'reserved_receipt_id': 'RCP-20261013-6006', 'created_at': now,
    'producer_output_sha256': A['producer_output_sha256'],
    'review_output_sha256': A['review_output_sha256'], 'subject_sha256': A['subject_sha256'],
    'adjudication_output_sha256': sha((JOB/'adjudication.json').read_bytes()),
    'output_lock_path': 'output-locks.json', 'output_lock_sha256': output_sha,
    'receipt_candidate_path': 'receipt-candidate.tsv', 'registered': False,
    'notice': 'Exact DC8/6FF attempt closed with rework required. Preserve frozen P/C/A, no in-place updates. Sole formal writer may archive/register exact bytes; future repairs require new effective chain.'})
print(json.dumps({'frozen_files': len(files), 'adjudication_sha256': sha((JOB/'adjudication.json').read_bytes()),
                  'output_lock_sha256': output_sha, 'FREEZE_sha256': sha((JOB/'FREEZE.json').read_bytes()),
                  'disposition': 'rework-required'}, ensure_ascii=False))
