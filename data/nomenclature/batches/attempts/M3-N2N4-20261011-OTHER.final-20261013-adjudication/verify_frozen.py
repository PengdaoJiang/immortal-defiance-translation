"""Read-only verification of this job's frozen adjudication and exact inputs."""
import sys
sys.dont_write_bytecode = True
import hashlib, json, pathlib

J = pathlib.Path(__file__).resolve().parent
R = pathlib.Path('.')
def read(p):
    return json.loads(p.read_text('utf-8-sig'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

errors = []
locked = read(J/'output-locks.json')
for row in locked['files']:
    p = (J/row['path']).resolve()
    if p.parent != J or not p.is_file():
        errors.append('Missing or nonlocal output: '+row['path'])
    elif digest(p) != row['sha256'] or p.stat().st_size != row['bytes']:
        errors.append('Output drift: '+row['path'])
inputs = read(J/'input-locks.json')
for row in inputs['files']:
    p = R/row['path']
    if not p.is_file() or digest(p) != row['sha256']:
        errors.append('Input drift: '+row['path'])
doc = read(J/'adjudication.json')
counts = {k:sum(x['disposition']==k for x in doc['item_adjudications']) for k in ('accepted','rework-required','unresolved')}
if counts != {'accepted':127,'rework-required':2,'unresolved':0} or doc['disposition'] != 'rework-required':
    errors.append('Disposition drift')
if {x['item_id'] for x in doc['item_adjudications'] if x['disposition']=='rework-required'} != {'NOM-001352','NOM-001526'}:
    errors.append('Rework member drift')
qa = read(J/'applicable-qa.json')
if not qa['valid'] or qa['errors']:
    errors.append('Applicable QA failed')
identity = read(J/'identity.json')
first = json.loads((J/'stdout.jsonl').read_text('utf-8-sig').splitlines()[0])
if identity['task_id'] != first['thread_id'] or first['type'] != 'thread.started':
    errors.append('Host identity mismatch')
handoff = read(J/'handoff-locks.json')
if handoff['output_lock_sha256'] != digest(J/'output-locks.json') or handoff['adjudication_sha256'] != digest(J/'adjudication.json'):
    errors.append('Handoff digest mismatch')
print(json.dumps({'valid':not errors,'errors':errors,'output_files':len(locked['files']),'input_files':len(inputs['files']),
                  'dispositions':counts,'adjudication_sha256':digest(J/'adjudication.json'),
                  'output_lock_sha256':digest(J/'output-locks.json')},ensure_ascii=False))
sys.exit(bool(errors))
