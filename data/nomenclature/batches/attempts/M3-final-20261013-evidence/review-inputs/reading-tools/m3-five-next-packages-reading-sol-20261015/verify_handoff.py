"""Read-only exact five-package verification. --report is draft-only."""
import sys
sys.dont_write_bytecode=True
import json
from pathlib import Path
from prepare_reading import verify, JOB, ROOT, emit, file_ref
verify()
event=json.loads((JOB/'stdout.jsonl').open('rb').readline())
assert event['type']=='thread.started'
assert event['thread_id']==json.loads((JOB/'identity-evidence.json').read_bytes())['mechanical_task_id']
for scope in ['ARTIFACTS','SPECIES','ABILITIES','MATERIALS','OTHER']:
 paths=json.loads((JOB/scope/'direct-reading-paths.json').read_bytes())
 assert max([x['bytes'] for x in paths['field_context_segments']]+[0])<=40000
 assert all('/inputs/' not in x['original_path'] and Path(x['path']).name!='zh-critical.txt' for x in paths['sources'])
if '--report' in sys.argv:
 assert not (JOB/'output-locks.json').exists()
 emit('verification-report.json',{'mechanical_task_id':event['thread_id'],'passed':True,
  'scopes':json.loads((JOB/'limited-qa.json').read_bytes())['scopes'],
  'checks':['exact supplied two input locks and every indexed output byte','all selected complete source/embedded pointers and empty containers reconstruct exactly','all display spans cover complete values; only identical full values folded','bounded sequential read chunks and complete source/pointer context','item hash/full chain/actual use linkage and all empty new C decisions','exact prior full-record and current-use/condition/shared-asset equality','all three HAU P request labels and unchanged original date/publisher'],
  'limit':'Mechanical preparation only. No P/C/A literary reading/adoption, receipt, full guard or M3 acceptance.'})
print('Five-package exact reading and pending-format preparation verified; no formal state written.')
