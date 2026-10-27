"""Exact bounded owner-chain attachment handoff, no literary transformation."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[4];O=R/'build/native-construction/m3-p-places-materials-20261013/0078-owner-archive-gap-20261013';O.mkdir(exist_ok=True)
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n','utf-8')
assert not (O/'output-locks.json').exists()
idx=R/'build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v7/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v6.json';archive=json.loads(idx.read_text('utf-8'));have={x['sha256'] for x in archive['files']};rows=[]
for stem in ['m3-initial-owner-promotion-producer-20261007-be','m3-owner-and-0079-closeout-20261007-bj']:
 p=R/f'build/cli-construction/{stem}/job-01/handoff-locks.json';j=json.loads(p.read_text('utf-8'));rows.append(ref(p))
 for x in j['outputs']:
  a=ref(R/x['path']);assert a['sha256']==x['sha256'];rows.append(a)
p=R/'data/nomenclature/batches/attempts/M3-initial-owners-20261007/adjudication.md';rows.append(ref(p))
for x in rows:x['absent_by_exact_hash_from_current_archive']=x['sha256'] not in have
write(O/'missing-owner-chain.json',{'producer_task_id':'/root/m3_p_places_materials','scope':'0078 ten reused owners ENT-0744 through ENT-0753; full historical 171 payload retained as one immutable artifact; no new review of 0080','archive_checked':ref(idx),'files':rows,'priority':['producer.md','counter-review.md','adjudication.md','owner-promotion.json','owner-evidence.jsonl','identity-decisions.txt','item-review.tsv','counter-decisions.txt','handoff-locks.json','input-locks.json'],'limits':'Only exact literary/identity closure and its existing mechanical evidence. Earlier historical Chinese table hashes retain their provenance limits; do not replace them with current files. This handoff does not reopen the novel or pre-sign 0078.'})
write(O/'input-locks.json',{'files':[ref(idx),ref(Path(__file__))]+[{k:v for k,v in x.items() if k!='absent_by_exact_hash_from_current_archive'} for x in rows]})
write(O/'output-locks.json',{'producer_task_id':'/root/m3_p_places_materials','status':'frozen exact missing-attachment handoff; not final P','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps({'gap':ref(O/'missing-owner-chain.json'),'output':ref(O/'output-locks.json'),'files':len(rows),'missing':sum(x['absent_by_exact_hash_from_current_archive'] for x in rows)}))
