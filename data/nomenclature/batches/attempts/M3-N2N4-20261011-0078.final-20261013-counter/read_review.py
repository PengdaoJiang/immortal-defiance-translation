import json, pathlib, hashlib, sys
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).parent
P=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-20261013.producer.json'
PF=ROOT/'build/native-construction/m3-p-places-materials-20261013/final-standard-0078-v14-20261013'
D=json.loads(P.read_text(encoding='utf-8-sig'))
B=[json.loads(x) for x in (PF/'archive-bindings.jsonl').read_text().splitlines()]
A={pathlib.Path(x['formal_target_path']).name: x for x in D['attachments']}
def asset(n):return ROOT/A[n]['candidate_local_path']
def dump(v):print(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def readbind(i):return (ROOT/B[i]['candidate_local_path']).read_text(encoding='utf-8-sig')
def groups(a,b):
 for s in (PF/'current-use-reading-groups.jsonl').read_text().splitlines()[a-1:b]:
  x=json.loads(s);print('GROUP',x['group'],'mapped_rows',len(x['aggregate_lines_1_based']));dump(x['exact_current_semantic_fields'])
def items(a,b):
 for i,x in enumerate(D['item_records'][a-1:b],a):
  print('ITEM',i)
  y={k:v for k,v in x.items() if k!='actual_uses'}
  dump(y)
def bind(a,b):
 for i in range(a,b+1):print('BIND',i,B[i]['original_path']);print(readbind(i))
def difference(old,new,path=''):
 if type(old) is type(new) and old==new:return []
 if isinstance(old,dict) and isinstance(new,dict):
  out=[]
  for k in old.keys()-new.keys():out.append(['remove',path+'/'+k])
  for k,v in new.items():
   out.extend(difference(old[k],v,path+'/'+k) if k in old else [['add',path+'/'+k,v]])
  return out
 if isinstance(old,list) and isinstance(new,list) and len(old)==len(new):
  return [c for i,(o,n) in enumerate(zip(old,new)) for c in difference(o,n,path+'/'+str(i))]
 return [['replace',path,new]]
def groupdiff(a,b):
 rows=[json.loads(s) for s in (PF/'current-use-reading-groups.jsonl').read_text().splitlines()]
 seen={}
 for x in rows:
  v=x['exact_current_semantic_fields'];key=v.get('item_id');prior=seen.get(key)
  if a<=x['group']<=b:
   print('GROUP',x['group'],'BASE',prior[0] if prior else 'none','ROWS',len(x['aggregate_lines_1_based']))
   dump(difference(prior[1],v) if prior else v)
  seen[key]=(x['group'],v)
def itemdiff(a,b):
 prev={}
 for i,x in enumerate(D['item_records'],1):
  y={k:v for k,v in x.items() if k!='actual_uses'}
  if a<=i<=b:
   print('ITEM',i,'BASE',i-1)
   # All differences; metadata retained in the original, not replaced.
   for c in difference(prev,y):
    if any(t in c[1] for t in ['sha256','selection_locator','selection_source','effective_A_path','/basis/','historical_predecessor']):continue
    dump(c)
  prev=y
if __name__=='__main__':
 action=sys.argv[1]
 if action in ('items','groups','bind','groupdiff','itemdiff'):globals()[action](*map(int,sys.argv[2:]))
 elif action=='asset':print(asset(sys.argv[2]).read_text(encoding='utf-8-sig'))
