import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'scripts'))
from judgment_references import read_judgment_view
root=Path.cwd();seen={}
def emit(v,p=''):
 if isinstance(v,dict):
  for k,x in v.items():
   if k.endswith('source_key_sha256s'): continue
   emit(x,p+'/'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):emit(x,p+'/'+str(i))
 elif isinstance(v,str) and v:
  if v in seen: return
  seen[v]=p;print(p,':',v)
 elif v not in ('',None):print(p,':',v)
for arg in sys.argv[1:]:
 stem,ids=arg.split(':');ids=list(map(int,ids.split(',')));view=f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json';h=json.load(open(view));o=h['original'];d=read_judgment_view(root,view,o['path'],o['sha256'],o['bytes']);print('\n===ORIGINAL===',o,'PIN',h['source_git_commit'])
 for i in ids:
  print('\n===ITEM===',i);emit(d['item_records'][i])
 p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}-adjudication/adjudication.json');b=p.read_bytes();a=json.loads(b);print('\n===A===',str(p),len(b),hashlib.sha256(b).hexdigest().upper());print('TASK',a.get('task_id'));print('SCOPE',json.dumps(a.get('adjudication_scope'),ensure_ascii=False));
 for i in ids:print('AITEM',i,json.dumps(a['item_adjudications'][i],ensure_ascii=False))
