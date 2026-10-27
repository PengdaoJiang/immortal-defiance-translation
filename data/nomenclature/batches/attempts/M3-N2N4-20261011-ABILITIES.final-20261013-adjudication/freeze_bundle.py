"""One-time freeze after actual adjudication and bounded checks; no official writes."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
J=Path(__file__).resolve().parent;R=Path('.')
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
assert not (J/'output-locks.json').exists(),'Already frozen'
a=read(J/'adjudication.json');q=read(J/'qa.json');rc=read(J/'receipt-candidate.json')
assert a['disposition']=='rework-required' and a['counts']=={'items':171,'accepted':168,'rework-required':3,'unresolved':0}
assert q['counts']==a['counts'] and not q['acceptance_gate_eligible']
assert rc['output_sha256']==sha(J/'adjudication.json') and rc['status']=='rework-required'
for x in read(J/'input-locks.json')['inputs']:assert sha(R/x['path'])==x['sha256'],x['path']
names=['adjudication.json','adjudication.md','item-adjudications.md','item-decisions.tsv','reading-scope.md','reading-log.jsonl','identity-witness.json','input-locks.json','input-qa.json','qa.json','receipt-candidate.json','source-2695-current.jsonl','c-evidence-ref-index.json','audit_read.py','verify_inputs.py','assemble_adjudication.py','read_2695_source.py','verify_frozen.py','freeze_bundle.py']
out={'schema_version':1,'task_id':a['adjudicator_task_id'],'role':'adjudicator','batch_id':a['batch_id'],'frozen':True,'frozen_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'disposition':'rework-required','counts':a['counts'],'producer_output_sha256':a['producer_output_sha256'],'review_output_sha256':a['review_output_sha256'],'subject_sha256':a['subject_sha256'],'reserved_receipt_id':'RCP-20261013-6012','outputs':[{'path':n,'sha256':sha(J/n),'bytes':(J/n).stat().st_size} for n in names],'limits':'Exact A attempt closed with three current-carrier repairs. Unchanged accepted item judgments retain their stated scope. No formal installation, registry row, full-delivery pass or M3 acceptance.'}
(J/'output-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'adjudication_sha256':sha(J/'adjudication.json'),'output_locks_sha256':sha(J/'output-locks.json'),'outputs':len(names),'disposition':out['disposition'],'counts':a['counts']},ensure_ascii=False))
