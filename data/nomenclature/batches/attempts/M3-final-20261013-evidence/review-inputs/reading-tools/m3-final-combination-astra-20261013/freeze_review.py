"""Verify actual C files, then create their one-time byte lock inside this job."""
from review_tools import ROOT, JOB, P, read, sha
from datetime import datetime, timezone, timedelta
import hashlib, json, re

C='01a11607-50b7-7f92-8895-d5b36e00b858'
target=JOB/'handoff-locks.json'
assert not target.exists(), 'Already frozen; do not overwrite'
with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f: event=json.loads(f.readline())
assert event=={'type':'thread.started','thread_id':C}
manifest=read(JOB/'input-locks.json')
assert manifest['reviewer_task_id']==C
for r in manifest['inputs']:
    p=ROOT/r['path']
    assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path']

def ptr(v,path):
    for k in path.strip('/').split('/'):
        v=v[int(k)] if isinstance(v,list) else v[k]
    return v
def digest(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()

idx=read(JOB/'review-index.json'); findings=read(JOB/'findings.json'); qa=read(JOB/'qa-report.json')
assert idx['reviewer_task_id']==findings['reviewer_task_id']==qa['reviewer_task_id']==C
assert qa['counts']['failures']==0 and qa['counts']['checks']==1245
keys=['operations','form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes','title_inventory','heading_heads','dasi_uses','nie_uses']
actual_rows=0
payloads={r['producer_file']:read(P/r['producer_file']) for k in keys for r in idx[k]}
for key in keys:
    assert len(idx[key])==idx['counts'][key]
    for r in idx[key]:
        assert digest(ptr(payloads[r['producer_file']],r['producer_json_pointer']))==r['record_sha256_canonical_json']
        assert r['reason_ref'] in idx['rules']
        actual_rows+=1
assert actual_rows==425
fields=0
for f in findings['findings']:
    for r in f['corrections']:
        p=ROOT/r['reviewed_path']
        assert sha(p)==r['reviewed_file_sha256']
        assert ptr(read(p),r['json_pointer'])==r['reviewed_value']
        assert r['C_suggested_value']!=r['reviewed_value']
        fields+=1
assert fields==5 and [f['id'] for f in findings['findings']]==['F01','F02']
for name in ['counter-review.md','sources-review.md','reading-scope.md']:
    for href in re.findall(r'\]\(([^)]+)\)',(JOB/name).read_text(encoding='utf-8')):
        if not href.startswith(('https://','http://','#')):
            assert (JOB/href.split('#')[0]).is_file(),(name,href)

names=['counter-review.md','sources-review.md','reading-scope.md','findings.json','review-index.json',
       'reading-register.json','input-locks.json','qa-report.json','review_tools.py','finite_qa.py',
       'prepare_review.py','freeze_review.py']
outputs=[]
for name in names:
    p=JOB/name
    assert p.is_file() and p.stat().st_size>0
    outputs.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})

ph=read(P/'handoff-locks.json')
lock={
 'reviewer_task_id':C,'identity_source':'own host stdout.jsonl first thread.started; no owner or inherited environment identity',
 'identity_event':event,'role':'counter-reviewer','stage':'M3','context_policy':'isolated-context',
 'status':'completed and frozen local independent bilingual C; not accepted; no A signature',
 'frozen_at':datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
 'reviewed_producer':{'task_id':ph['producer_task_id'],
    'handoff_path':(P/'handoff-locks.json').relative_to(ROOT).as_posix(),'handoff_sha256':sha(P/'handoff-locks.json'),
    'producer_path':(P/'producer.md').relative_to(ROOT).as_posix(),'producer_sha256':sha(P/'producer.md'),
    'payload_path':(P/'precise-delta.json').relative_to(ROOT).as_posix(),'payload_sha256':sha(P/'precise-delta.json')},
 'current_binding':manifest['source_binding'],
 'input_manifest':{'path':(JOB/'input-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-locks.json'),'files':len(manifest['inputs'])},
 'outputs':outputs,
 'literary_disposition':'Support C01 Heavenly/Great/Lesser/Ascendant, C02 default Perfected Huanglong with exact 554 exceptions, C03 Grand Diviner, C04 three complete forms, under the full use and inherited limits in counter-review.md. F01/F02 require explicit disposition of five explanatory fields; no English main selection is rejected.',
 'findings':{'F01':'four geographic-reference reasons misstate same-paragraph preceding full name','F02':'one new Jigu line retains old ambiguous Grand shorthand'},
 'finite_verification':{'qa_checks':1245,'qa_failures':0,'review_index_rows':425,'exact_correction_fields':5,
     'scope':'Hashes, old fields, anchors, protected interfaces and bounded coverage only; not literary proof, full-project QA or future candidate verification.'},
 'reading_scope':'reading-scope.md distinguishes actual new reading from inherited and hash-only dependencies; sources-review.md records ten actual new visits and their limits.',
 'authority_limit':'Only this job written. No changes to P, old locks, source, formal tables, receipts or host files. No helpers. No M4/TP5, pilot or full translation, publication or push. No future projection or subject certified.',
 'next':'A qualified real third task must read the locked P and C, explicitly adjudicate the choices and F01/F02, and control any resulting changes. No user production or editorial review is required.'
}
with target.open('x',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':lock['status'],'reviewer_task_id':C,'handoff_sha256':sha(target),'outputs':len(outputs),
                  'producer_handoff_sha256':lock['reviewed_producer']['handoff_sha256'],
                  'findings':2,'exact_fields':fields,'qa_failures':0},ensure_ascii=False))
