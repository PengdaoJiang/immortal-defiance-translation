"""Read-only verification of this bounded mechanical delivery and exact inputs."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')

def check(path):
    obj = json.loads(path.read_bytes())
    for ref in obj['files']:
        q = Path(ref['path'])
        if not q.is_absolute(): q = ROOT/q
        raw = q.read_bytes()
        assert hashlib.sha256(raw).hexdigest().upper() == ref['sha256'], q
        assert len(raw) == ref['bytes'], q
    return len(obj['files'])

event = json.loads((JOB/'stdout.jsonl').open('rb').readline())
identity = json.loads((JOB/'identity-evidence.json').read_bytes())
assert event['type'] == 'thread.started' and event['thread_id'] == identity['mechanical_task_id']
inputs = check(JOB/'input-locks.json')
qa = json.loads((JOB/'limited-qa.json').read_bytes())
assert qa['passed'] and qa['fixture_status'] == 'UNACCEPTED' and qa['successful_C_freezes'] == 0
reuse = json.loads((JOB/'artifacts-reuse.json').read_bytes())
assert reuse['unchanged_item_records'] and reuse['unchanged_attachment_content_and_formal_bindings']
assert reuse['unchanged_subject_and_manifest'] and reuse['existing_compare_passed']
outputs = check(JOB/'output-locks.json') if (JOB/'output-locks.json').exists() else None
print(json.dumps({'verified_inputs': inputs, 'verified_outputs': outputs, 'writes': 0, 'accepted': False}))
