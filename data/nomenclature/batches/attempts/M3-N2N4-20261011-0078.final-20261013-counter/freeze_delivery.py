"""One-time local output lock; host-maintained files are excluded."""
import json,hashlib,pathlib
JOB=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path(r'.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
target=JOB/'output-locks.json'
assert not target.exists(), 'already frozen; never rewrite'
qa=json.loads((JOB/'qa.json').read_text());review=json.loads((JOB/'counter-review.json').read_text())
assert qa['passed'] and qa['counter_review_sha256']==sha(JOB/'counter-review.json')
assert review['producer_output_sha256']==sha(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-20261013.producer.json')
for f in json.loads((JOB/'input-locks.json').read_text())['files']:assert sha(ROOT/f['path'])==f['sha256'],f['path']
names=['counter-review.json','review.md','item-review.md','form-review.md','form-reviews.json','reviewed-use-groups.jsonl','additional-scope-reviews.json','reading-scope.json','source-reading.json','input-locks.json','qa.json','read_review.py','verify_review.py','author_review.py','scope_reports.py','validate_delivery.py','freeze_delivery.py']
doc={'schema_version':1,'artifact_role':'independent-M3-C-output-lock','reviewer_task_id':review['reviewer_task_id'],'date':'2026-10-13','state':'frozen for independent adjudication; not accepted','producer_output_sha256':review['producer_output_sha256'],'subject_sha256':review['subject_sha256'],'input_manifest_sha256':review['input_manifest_sha256'],'counter_review_sha256':sha(JOB/'counter-review.json'),'files':[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in names],'exclusions':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','__pycache__'],'freeze_rule':'Do not rewrite any locked artifact. Changed bytes require a separately identified successor and applicable independent review. This file does not hash itself; its digest is reported by the host-facing response.'}
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
assert all(sha(JOB/f['path'])==f['sha256'] for f in doc['files'])
print(json.dumps({'frozen':True,'files':len(names),'reviewer_task_id':review['reviewer_task_id'],'counter_review_sha256':doc['counter_review_sha256'],'output_locks_sha256':sha(target),'qa_checks':qa['number_of_checks']},ensure_ascii=False,indent=2))
