import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return p.relative_to(ROOT).as_posix()
def save(n,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
missing=json.loads((OUT/'missing-effective-literary-attachments.json').read_text(encoding='utf-8'))
inputs=[ROOT/missing['archive_index_path'],ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/input-audit.json',ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/input-locks.json',ROOT/'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md']+[ROOT/r['required_original_path'] for r in missing['files']]
save('archive-requirement-input-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in inputs]})
outs=[OUT/n for n in ['archive-dependency-disposition.md','required-literary-archive-check.jsonl','missing-effective-literary-attachments.json','archive-requirement-input-locks.json','verify_required_archive.py','lock_archive_requirements.py']]
save('archive-requirement-output-locks.json',{'producer_task_id':'/root/m3_p_culture_techniques','status':'exact bounded inherited literary attachment requirements; no new literature or acceptance','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in outs]})
print(sha(OUT/'archive-requirement-output-locks.json'))
