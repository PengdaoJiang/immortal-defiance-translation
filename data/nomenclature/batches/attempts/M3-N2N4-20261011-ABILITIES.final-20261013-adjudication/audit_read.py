"""Local, read-only evidence display with exact byte/range witness."""
import sys,json,hashlib,re
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-counter'
P=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def log(p,scope):
 with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'scope':scope},ensure_ascii=False)+'\n')
def resolve(s):
 if s.isdigit():
  v=json.loads((C/'input-locks.json').read_text('utf-8-sig'))['inputs'][int(s)]; p=ROOT/v['path']; assert sha(p)==v['sha256']; return p
 return ROOT/s
def leaves(x,k=''):
 if isinstance(x,dict):
  for a,b in x.items(): yield from leaves(b,k+'/'+a)
 elif isinstance(x,list):
  for a,b in enumerate(x): yield from leaves(b,k+'/'+str(a))
 else: yield k,x
m=sys.argv[1]
if m=='read':
 p=resolve(sys.argv[2]);ls=p.read_text('utf-8-sig').splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
 print('FILE',p,'LINES',a,min(b,len(ls)),'TOTAL',len(ls))
 for n,l in enumerate(ls[a-1:b],a):print(str(n)+': '+l)
 log(p,{'lines':[a,min(b,len(ls))]})
elif m=='p':
 p=C/'producer-delta-reading.txt';a,b=map(int,sys.argv[2:4]);ls=p.read_text('utf-8').split('\n\n'); print('\n\n'.join(ls[a-1:b]));log(p,{'items':[a,b]})
elif m=='json':
 p=resolve(sys.argv[2]);x=json.loads(p.read_text('utf-8-sig'));sc=sys.argv[3:];seen=set()
 for k,v in leaves(x):
  if sc and not any(t in k for t in sc):continue
  if isinstance(v,str) and v in seen:continue
  if isinstance(v,str):seen.add(v)
  print(k,json.dumps(v,ensure_ascii=False))
 log(p,{'leaf_path_filters':sc,'exact_duplicate_strings_displayed_once':True})
elif m=='asset':
 p=resolve(sys.argv[2]);ls=[json.loads(l) for l in p.read_text('utf-8-sig').splitlines()];a,b=map(int,sys.argv[3:5]);seen=set()
 for i,x in enumerate(ls[a:b],a):
  print('RECORD',i)
  for k,v in leaves(x):
   if isinstance(v,str) and v in seen:continue
   if isinstance(v,str):seen.add(v)
   if k.endswith(('sha256','path')):continue
   print(k,json.dumps(v,ensure_ascii=False))
 log(p,{'records_zero_based':[a,b],'exact_duplicate_strings_displayed_once':True})
elif m=='short':
 x=json.loads(P.read_text('utf-8-sig'));a,b=map(int,sys.argv[2:4]);seen=set()
 for i in x['item_records'][:b]:
  vs=[]
  for k,v in leaves(i):
   if not isinstance(v,str) or len(v)>90 or v in seen or not v:continue
   seen.add(v)
   if re.fullmatch(r'[A-F0-9]{64}',v) or k.endswith(('sha256','path','receipt_id','task_id')):continue
   if v.startswith(('build/','data/','RCP-')):continue
   vs.append((k.split('/')[-1],v))
  if x['item_records'].index(i)>=a-1:print(i['item_id'],json.dumps(vs,ensure_ascii=False))
 log(P,{'unique_short_leaves_items':[a,b]})
elif m=='source':
 p=C/'source-windows.jsonl';a,b=map(int,sys.argv[2:4]);ls=[json.loads(l) for l in p.read_text('utf-8').splitlines()]
 for x in ls[a:b]:print(x['paragraph_id'],x['zh_critical'])
 log(p,{'source_rows_zero_based':[a,b]})
elif m=='match':
 p=resolve(sys.argv[2]);pat=sys.argv[3];ls=p.read_text('utf-8-sig').splitlines();hits=[]
 for i,l in enumerate(ls,1):
  if re.search(pat,l):print(str(i)+': '+l);hits.append(i)
 log(p,{'matching_complete_lines':hits,'pattern':pat})
