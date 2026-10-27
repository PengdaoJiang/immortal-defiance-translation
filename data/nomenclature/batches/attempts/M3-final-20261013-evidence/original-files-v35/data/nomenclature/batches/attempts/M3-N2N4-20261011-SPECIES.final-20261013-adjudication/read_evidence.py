from pathlib import Path
import sys,json,hashlib,re
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013-counter'
P=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013.producer.json'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def read(p,purpose):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 b=p.read_bytes();key=p.relative_to(ROOT).as_posix()
 ledger=JOB/'read-access.json';d=json.loads(ledger.read_text('utf-8')) if ledger.exists() else {}
 h=sha(b);old=d.get(key,{})
 assert not old or old['sha256']==h
 d[key]={'path':key,'sha256':h,'bytes':len(b),'accesses':old.get('accesses',[])+[purpose]}
 ledger.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return b.decode('utf-8-sig')
def show(p,a=1,b=10**9):
 t=read(p,f'displayed lines {a}..{b}; actual final read scope separately recorded').splitlines()
 print('FILE',p,'TOTAL',len(t))
 for i in range(a-1,min(b,len(t))):print(f'{i+1}: {t[i]}')
def verify_views():
 p=json.loads(read(P,'mechanical exact P and reading view audit'));assert sha(P.read_bytes())=='F8D6D5831BB2A1246D1131946888472C5560C47960A7CFE09346B2614C88A97F'
 byid={r['item_id']:r for r in p['item_records']};values={};dec=json.JSONDecoder()
 for f in sorted((C/'read-views/projection-values').glob('*.txt')):
  for line in read(f,'mechanical reading view audit only').splitlines():
   m=re.match(r'^(\d+) (.*)',line)
   if m:values[int(m[1])]=dec.raw_decode(m[2])[0]
 mapping=json.loads(read(C/'projection-value-map.json','mechanical reversible value locations'))
 covered=set()
 for m in mapping:
  n=byid[m['item_id']]
  for s in m['path'].lstrip('/').split('/'):n=n[int(s)] if isinstance(n,list) else n[s]
  assert n==values[m['value_id']];covered.add((m['item_id'],m['path']))
 expected=set()
 def walk(item,n,path=''):
  if isinstance(n,dict):
   for k,v in n.items():walk(item,v,path+'/'+k)
  elif isinstance(n,list):
   for i,v in enumerate(n):walk(item,v,path+'/'+str(i))
  elif n is not None and n!='' and not(isinstance(n,str) and re.fullmatch('[a-fA-F0-9]{64}',n)):expected.add((item,path))
 for k,v in byid.items():walk(k,v)
 assert covered==expected
 for a in p['attachments']:
  f=ROOT/a['candidate_local_path'];read(f,'attachment mechanical integrity');assert sha(f.read_bytes())==a['sha256'] and f.stat().st_size==a['bytes']
 recs=[json.loads(l) for l in (ROOT/p['attachments'][0]['candidate_local_path']).read_text('utf-8').splitlines()]
 nav=json.loads(read(C/'navigation-map.json','mechanical navigation payload mapping'));byline={}
 for name,rows in nav.items():
  for r in rows:
   n=recs[r['line']-1];assert r['payload']==n['current_projection']['payload'] and r['links']==n['association']['linked_item_ids'];byline[r['line']]=r
 nv=json.loads(read(C/'navigation-value-map.json','mechanical navigation value locations'));displayed={}
 for f in sorted((C/'read-views/nav-prose').glob('*.txt')):
  for line in read(f,'mechanical navigation view audit only').splitlines():
   m=re.match(r'^(\d+) (.*)',line)
   if m:displayed[int(m[1])]=dec.raw_decode(m[2])[0]
 for r in nv:
  for loc in r['locations']:
   _,s=loc.split(':',1);no,_,ptr=s.partition('/');n=byline[int(no)]['payload']
   for part in ptr.split('/'):n=n[int(part)] if isinstance(n,list) else n[part]
   assert n==r['value']
  if isinstance(r['value'],str):assert displayed[r['id']]==r['value']
 q={'projection_items':len(byid),'projection_values':len(values),'projection_leaf_locations':len(covered),'navigation_records':len(byline),'navigation_prose_values':len(displayed),'errors':[],'scope':'mechanical fidelity; no literary reading or acceptance claim'}
 (JOB/'view-fidelity-qa.json').write_text(json.dumps(q,indent=2)+'\n','utf-8');print(json.dumps(q))
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='doc':show(sys.argv[2],*[int(x) for x in sys.argv[3:]])
 elif cmd=='view':show(C/'read-views'/sys.argv[2]/(sys.argv[3].zfill(3)+'.txt'))
 elif cmd=='verify':verify_views()
 elif cmd=='index':
  d=json.loads((C/'input-locks.json').read_text('utf-8'))
  for i,r in enumerate(d['inputs'] if 'inputs' in d else d['files']):
   if '/installation-root/' not in r['path']: print(i,r['path'],r['bytes'])
