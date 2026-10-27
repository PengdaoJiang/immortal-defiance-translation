"""One-time freeze of this A's own artifacts. Does not modify any input."""
import pathlib, json, hashlib, datetime, re
J=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):return json.loads(p.read_text('utf-8-sig'))
assert not (J/'output-locks.json').exists()
a=read(J/'adjudication.json');q=read(J/'qa.json');i=read(J/'identity.json')
assert a['adjudicator_task_id']==i['task_id']=='01a13477-c493-79e3-831f-ff05471fbc8c'
assert a['disposition']=='rework-required' and a['counts']=={'accepted':187,'rework-required':19}
assert q['errors']==[] and q['check_count']==q['passed_count']==945
for x in read(J/'input-locks.json')['files']:
    assert sha(R/x['path'])==x['sha256'], x['path']
for n in ['adjudication.md','handoff.md','reading-scope.md','use-adjudication.md','item-adjudication.md']:
    s=(J/n).read_text('utf-8')
    for target in re.findall(r'\]\(([^)]+)\)',s):
        if '://' not in target:assert (J/target.split('#')[0]).exists(), (n,target)
assert read(J/'findings-dispositions.json')['findings'][4]['Yellow_Springs_consumer']['exact_current_record']['precedent_id']=='ENPR-000158'
excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','output-locks.json'}
files=[]
for p in sorted(J.rglob('*')):
    if not p.is_file() or p.name in excluded or p.name.startswith('request.json.') or p.name.startswith('prompt.txt.'):continue
    assert p.resolve().is_relative_to(J)
    files.append({'path':p.relative_to(J).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
lock={'task_id':i['task_id'],'role':'adjudicator','frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'batch_id':a['batch_id'],'producer_output_sha256':a['producer_output_sha256'],
      'review_output_sha256':a['review_output_sha256'],'subject_sha256':a['subject_sha256'],
      'status':'frozen real A; exact attempt closed rework-required; no approval of repaired/future bytes',
      'files':files,'excluded':sorted(excluded),'formal_registration':'not performed; reserved RCP-20261013-6021 belongs to main writer'}
(J/'output-locks.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for x in files:assert sha(J/x['path'])==x['sha256']
print(json.dumps({'frozen_files':len(files),'adjudication_sha256':sha(J/'adjudication.json'),'output_lock_sha256':sha(J/'output-locks.json'),'counts':a['counts'],'input_stability':'179 locked inputs unchanged'},ensure_ascii=False))
