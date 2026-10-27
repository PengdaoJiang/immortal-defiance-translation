"""Read-only verification of this A bundle; no rewriting of frozen outputs."""
import json,hashlib,csv
from pathlib import Path
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
o=read(JOB/'output-locks.json');assert o['frozen'] is True
for x in o['outputs']:assert sha(JOB/x['path'])==x['sha256'],x['path']
locks=read(JOB/'input-locks.json')
for x in locks['inputs']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
a=read(JOB/'adjudication.json');p=read(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json')
c=read(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-counter/counter-review.json')
d=list(csv.DictReader((JOB/'item-decisions.tsv').open(encoding='utf-8'),delimiter='\t'))
assert len(a['item_adjudications'])==len(d)==len(p['item_records'])==len(c['item_reviews'])==171
for ai,pi,ci,di in zip(a['item_adjudications'],p['item_records'],c['item_reviews'],d):
 assert ai['item_id']==pi['item_id']==ci['item_id']==di['item_id']
 assert ai['item_subject_sha256']==pi['item_subject_sha256']==ci['item_subject_sha256']
 assert ai['selected_rendering_id']==pi['selected_rendering_id']
 assert ai['reason']==di['reason'] and ai['disposition']==di['disposition']
assert a['disposition']=='rework-required'
assert [i['item_id'] for i in a['item_adjudications'] if i['disposition']=='rework-required']==['NOM-000036','NOM-000066','NOM-002695']
with (JOB/'stdout.jsonl').open('rb') as f:line=f.readline()
assert json.loads(line)==read(JOB/'identity-witness.json')['event']
print(json.dumps({'frozen_outputs_verified':len(o['outputs']),'inputs_verified':len(locks['inputs']),'items':171,'accepted':168,'rework_required':3,'formal_acceptance':False,'adjudication_sha256':sha(JOB/'adjudication.json')},ensure_ascii=False))
