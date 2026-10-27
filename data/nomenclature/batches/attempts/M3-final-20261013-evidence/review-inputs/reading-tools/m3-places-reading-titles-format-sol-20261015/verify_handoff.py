"""Read-only verification using the existing complete-source reader QA."""
import sys
sys.dont_write_bytecode=True
import json
from pathlib import Path
from prepare_places import verify,emit,JOB,ROOT,file_ref
verify()
for group in ['titles-input-locks.json','titles-output-locks.json']:
    for record in json.loads((JOB/group).read_bytes())['files']:
        assert file_ref(record['path'])==record,record['path']
paths=json.loads((JOB/'PLACES/direct-reading-paths.json').read_bytes())
assert max(x['bytes'] for x in paths['field_context_segments'])<=40000
view=json.loads((JOB/'PLACES/lossless-view-map.json').read_bytes())
assert all('/inputs/' not in x['original_path'] for x in view['sources'])
assert all(Path(x['path']).name not in {'zh-critical.txt','source-units.jsonl','paragraphs.jsonl'} for x in view['sources'])
event=json.loads((JOB/'stdout.jsonl').open('rb').readline())
assert event['type']=='thread.started'
assert event['thread_id']==json.loads((JOB/'identity-evidence.json').read_bytes())['mechanical_task_id']
if '--report' in sys.argv:
    assert not (JOB/'output-locks.json').exists()
    qa=json.loads((JOB/'limited-qa.json').read_bytes())
    emit('verification-report.json',{'mechanical_task_id':event['thread_id'],'passed':True,
        'scopes':qa['scopes'],'context_segments':len(paths['field_context_segments']),
        'checks':['exact selected original/same-hash archive input bytes',
            'complete original pointer coverage including empty containers',
            'every original and embedded leaf reconstructs exactly',
            'complete display span coverage and bounded reading/context segments',
            '369 item hashes/effective chains and full original A row links',
            'existing pipeline required keys/item set; all new C decisions and identity null',
            '77 owner locators/after values, two Bull heads, all 175 full current CR bindings',
            '253 original P groups match full raw current records',
            '1518 current raw record, Chinese hash, patch and exact consumed surface/span',
            'earlier frozen TITLES input/output locks unchanged',
            'no full-novel/archive input copies in literary reading scope'],
        'limit':'Mechanical preparation only; no independent literary reading, C/A, receipt, acceptance or formal-state guard.'})
print('Bounded PLACES and earlier TITLES locks verified; no formal state changed.')
