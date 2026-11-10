"""Only the corrected output-count/type boundary, using synthetic roots."""
import contextlib, hashlib, importlib.util, io, json, pathlib, sys, tempfile
from unittest.mock import patch
D=pathlib.Path(__file__).resolve().parent
source=D.with_name('role-contract-convergence-20261110-v2')/'scripts/optimized_translation/check_role_draft.py'
identity=hashlib.sha256(source.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('v2_draft',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
results=[]
with tempfile.TemporaryDirectory(prefix='v2-boundary-',dir=D) as tmp:
 repo=pathlib.Path(tmp);name='data/editorial/m6/probe/output-locks.json';root=repo/name;root.parent.mkdir(parents=True)
 rows=[{'path':f'data/editorial/m6/probe/child{i}.md','bytes':True if i==0 else 1,'sha256':'a'*64} for i in range(4)]
 for label,outputs,cli,expected in [('four_bad_row',rows,False,'not_applicable'),('four_bad_row_main',rows,True,'not_applicable'),('nonlist_four_keys',{str(i):rows[i] for i in range(4)},False,'issue'),('three_bad_row',rows[:3],False,'issue')]:
  root.write_text(json.dumps({'schema_version':1,'role':'producer','task_id':'/root/probe_v2','producer_task_id':'/root/probe_v2','status':'unfinished','outputs':outputs}))
  before=root.read_bytes();opens=[];sizes=[];original=pathlib.Path.open
  class Stream:
   def __init__(self,s):self.s=s
   def __enter__(self):self.s.__enter__();return self
   def __exit__(self,*a):return self.s.__exit__(*a)
   def read(self,*a):raw=self.s.read(*a);sizes.append(len(raw));return raw
  def audited(p,mode='r',*a,**kw):
   assert p==root and mode=='rb',(p,mode)
   opens.append(str(p.relative_to(repo)));return Stream(original(p,mode,*a,**kw))
  with patch.object(pathlib.Path,'open',audited):
   if cli:
    out=io.StringIO()
    with patch.object(sys,'argv',[str(source),'--repository',tmp,'--root',name,'--role','producer','--task-id','/root/probe_v2']),contextlib.redirect_stdout(out):code=m.main()
    r=json.loads(out.getvalue());assert code==2
   else:r=m.check(repo,name,'producer','/root/probe_v2',[]);code=None
  assert root.read_bytes()==before and len(opens)==1 and sum(sizes)==len(before)==r['read_bytes'] and r['read_files']==1
  assert not r['acceptance_checked'] and not r['author_statements_verified']
  assert ('not_applicable' if not r['applicable'] else 'issue' if r['issues'] else 'ok')==expected
  if expected=='not_applicable':assert r['issues']==[]
  else:assert r['issues']==['identity row list' if type(outputs)is dict else 'identity row types']
  results.append({'case':label,'read_files':1,'read_bytes':sum(sizes),'applicable':r['applicable'],'issues':r['issues'],'main_return':code})
assert identity==hashlib.sha256(source.read_bytes()).hexdigest()
result={'source_bytes':source.stat().st_size,'source_sha256':identity,'calls':results,'scope':'Four affected-boundary calls only; main invoked in-process. No children exist/read; no project reader, literary file, QA/native/cold or author suite. Synthetic roots unchanged.','pass':True}
(D/'result-v2.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
