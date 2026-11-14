from pathlib import Path
import sys,json,hashlib
R=Path('.')
want=[]
for a in sys.argv[1:]:
 u,ps=a.split(':');ns=[]
 for q in ps.split(','):
  if '-' in q:x,y=map(int,q.split('-'));ns+=range(x,y+1)
  else:ns.append(int(q))
 for n in ns:want.append((int(u),n))
ids={f'SU-{u:06d}-P{n:04d}' for u,n in want};zh={}
with (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open()as f:
 for l in f:
  # Narrow extraction only; no full corpus semantic scan.
  if any(('"'+i+'"')in l for i in ids):
   x=json.loads(l)
   if x['paragraph_id']in ids:zh[x['paragraph_id']]=x
cache={}
for u,n in want:
 if u not in cache:
  b=(R/f'translation/en/units/SU-{u:06d}.json').read_bytes();cache[u]=json.loads(b);print('\nUNIT',u,cache[u]['chapter_title_en'],len(b),hashlib.sha256(b).hexdigest().upper())
 s=cache[u]['segments'][n-1];p=f'SU-{u:06d}-P{n:04d}';assert s['source_paragraph_ids']==[p]
 print('\n'+p,zh[p]['critical_sha256'],'PATCH',zh[p]['patch_ids']);print('ZH',zh[p]['zh_critical']);print('EN',s['en']);print('NOTE',s.get('notes','<ABSENT>'))
