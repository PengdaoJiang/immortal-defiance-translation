"""Preserve initial frozen supplement and lock the same-P explanatory addendum."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p): return p.relative_to(ROOT).as_posix()
def encoded(o): return (json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
def save(name,data):
    p=OUT/name
    if p.exists(): assert p.read_bytes()==data, str(p)
    else: p.write_bytes(data)
prior=OUT/'output-locks.json'
assert sha(prior)=='C987C9752FB633DFE7006DC0F1D39CB7C32EEC421AB6692ECED9685800FC9B73'
for row in json.loads(prior.read_text(encoding='utf-8'))['files']:
    assert sha(ROOT/row['path'])==row['sha256'],row['path']
ids={f'SU-{unit:06d}-P{n:04d}' for unit,start,end in [(119,19,25),(141,27,33),(658,55,60),(1719,54,57)] for n in range(start,end+1)}
manifest=ROOT/'build/manifests/paragraphs.jsonl'
records=[]
with manifest.open(encoding='utf-8') as f:
    for line_no,line in enumerate(f,1):
        rec=json.loads(line)
        if rec['paragraph_id'] in ids:
            records.append({'paragraph_id':rec['paragraph_id'],'source_path':rel(manifest),'line_1_based':line_no,'zh_critical':rec['zh_critical'],'critical_sha256':rec['critical_sha256']})
assert {r['paragraph_id'] for r in records}==ids and len(records)==24
save('five-elements-current-source-excerpts.jsonl',''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in records).encode('utf-8'))
paths=[prior,OUT/'five-elements-proposal-addendum.md',OUT/'five-elements-current-source-excerpts.jsonl',Path(__file__).resolve()]
sources=[manifest,ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/adjudication.md',ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv',ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md']
lock={'producer_task_id':'/root/m3_p_culture_techniques','status':'same-P supplement frozen; no intermediate review or acceptance; final exact combination not yet confirmed','interpretation':'consume initial supplement plus five-elements-proposal-addendum; the four techniques are current P local proposals, not already-adopted old A English','components':[{'path':rel(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in paths],'addendum_sources':[{'path':rel(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sources]}
save('supplement-bundle-lock.json',encoded(lock))
print('SUPPLEMENT_BUNDLE_LOCK_SHA256',sha(OUT/'supplement-bundle-lock.json'))
