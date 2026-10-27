"""Freeze only this job's authored A artifacts; host files are excluded."""
from pathlib import Path
import hashlib,json,datetime
JOB=Path(__file__).resolve().parent
lock=JOB/'output-locks.json'
if lock.exists():raise SystemExit('Already frozen')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
assert sha(JOB/'adjudication.json')=='AA91C93F9463E6C49342DBA103964B58C09604C4EADBD29EF552B72015F8E498'
assert sha(JOB/'adjudication.md')=='4AEB92C74700E45A637CA654A9FAFE671593144DBA672EBC3FB47F1413E20745'
assert json.loads((JOB/'qa.json').read_text('utf-8'))['status']=='passed'
names=[
 'adjudication.json','adjudication.md','item-adjudications.tsv','use-adjudications.tsv',
 'findings-disposition.json','reading-scope.md','reading-ledger.json','identity.json',
 'input-locks.json','qa.json','binding-qa-A.json','binding-input-locks-A.json',
 'override-residuals-A.json','title-residuals-A.json','handoff.md','adjudicator-confirmation.md','operational-note.md',
 'read_view.py','supplemental_read.py','scope_check.py','assemble_adjudication.py',
 'validate_adjudication.py','freeze_adjudication.py']
payload={
 'task_id':'01a13484-7f91-7643-9320-a4a51e09b05f','batch_id':'M3-N2N4-20261011-0080',
 'role':'adjudicator','context_policy':'full-context','status':'frozen completed A; rework-required attempt closed',
 'frozen_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
 'files':[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size,
 'role':'reproduction/scoped-reading source' if n.endswith('.py') else 'A deliverable or scoped QA evidence'} for n in names],
 'excluded':'Host prompt.txt/request.json and .tmp/stdout.jsonl/stderr.log/result.md; output-locks.json excludes itself to avoid circular hashes.',
 'authority_limit':'No receipt registry or installation; no successor acceptance, M3 gate acceptance, M4/pilot/full translation or publication.'}
lock.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert all(sha(JOB/f['path'])==f['sha256'] and (JOB/f['path']).stat().st_size==f['bytes'] for f in payload['files'])
print(json.dumps({'files':len(names),'output_lock_sha256':sha(lock),'adjudication_sha256':sha(JOB/'adjudication.json'),'status':payload['status']},ensure_ascii=False))
