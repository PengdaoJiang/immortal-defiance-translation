"""Reproducible, bounded current-source extraction for the specific 2695 carrier conflict."""
import json,hashlib
from pathlib import Path
R=Path('.');J=Path(__file__).resolve().parent
if (J/'output-locks.json').exists():raise SystemExit('Frozen: do not rewrite evidence.')
source=R/'build/manifests/paragraphs.jsonl'
rows=[]
for l in source.open(encoding='utf-8-sig'):
 x=json.loads(l);k=x.get('paragraph_id','')
 if (k.startswith('SU-000478-P') and 39<=int(k[-4:])<=60) or (k.startswith('SU-000484-P') and 38<=int(k[-4:])<=59):
  rows.append({'paragraph_id':k,'zh_critical':x['zh_critical']})
assert len(rows)==44
(J/'source-2695-current.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
for x in rows:print(x['paragraph_id'],x['zh_critical'])
print('SOURCE_SHA256',hashlib.sha256(source.read_bytes()).hexdigest().upper())
