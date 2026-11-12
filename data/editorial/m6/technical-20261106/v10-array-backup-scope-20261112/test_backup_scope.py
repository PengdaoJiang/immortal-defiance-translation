"""Independent bounded commit-scope tests; never invoke build, QA, source or upload."""
import ast, copy, hashlib, json, pathlib, runpy, subprocess
HERE=pathlib.Path(__file__).resolve().parent
REPO=HERE.parents[4]
CANDIDATE=HERE/'candidate.py'
ns=runpy.run_path(str(CANDIDATE))
tree=ast.parse(CANDIDATE.read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='build')
start=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='commits' for t in n.targets))
end=next(i for i,n in enumerate(fn.body[start:],start) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ids' for t in n.targets))
code=compile(ast.Module(body=fn.body[start:end],type_ignores=[]),'<candidate exact per-commit scope block>','exec')
core=ns['CORE']; before=b'synthetic before'; after=b'synthetic after'
H=lambda b:hashlib.sha256(b).hexdigest()
results=[]
def synthetic(name,entries,blobs,accept):
 local=dict(ns,repo='synthetic',head=entries[-1][0],BASE='base',CORE_BEFORE=H(before),CORE_AFTER=H(after))
 def git(repo,*args,**kw):
  if args[0]=='rev-list':return ('\n'.join(c for c,p,changes in reversed(entries))+'\n').encode()
  if args[:3]==('show','-s','--format=%P'):
   return next(p.encode() for c,p,changes in entries if c==args[3])
  if args[0]=='show':
   rev,path=args[1].split(':',1);return blobs[rev,path]
  if args[0]=='ls-tree':return b'100644 blob 11111111\tfile\n'
  raise AssertionError(args)
 def changes(repo,parent,commit):return next(rows for c,p,rows in entries if c==commit and p==parent)
 local.update(git=git,changes=changes)
 try:exec(code,local)
 except ValueError as e:
  assert not accept,(name,str(e));results.append({'case':name,'result':'expected rejection','reason':str(e)});return
 assert accept,name+' accepted unexpectedly'
 results.append({'case':name,'result':'pass'})
standard=[('c1','base',[('M',core)])]
blobs={('base',core):before,('c1',core):after}
synthetic('exact reviewed transition',standard,blobs,True)
synthetic('unknown script rejected',[('c1','base',[('M','scripts/other.py')])],{},False)
synthetic('wrong before hash',standard,{**blobs,('base',core):b'wrong'},False)
synthetic('wrong after hash',standard,{**blobs,('c1',core):b'wrong'},False)
synthetic('core add rejected',[('c1','base',[('A',core)])],blobs,False)
synthetic('core delete rejected',[('c1','base',[('D',core)])],blobs,False)
synthetic('revert after reviewed transition rejected',standard+[('c2','c1',[('M',core)])],{**blobs,('c2',core):before},False)
synthetic('unreviewed intermediate then exact final rejected',[('c1','base',[('M',core)]),('c2','c1',[('M',core)])],{('base',core):before,('c1',core):b'other',('c2',core):after},False)
synthetic('unchanged later core at wrong final rejected',standard+[('c2','c1',[('M','docs/workflow/continuation-20260919.md')])],{**blobs,('c2',core):b'wrong'},False)
synthetic('merge rejected',[('c1','base second',[('M',core)])],blobs,False)
assert not ns['allowed']('scripts/other.py') and not ns['allowed']('scripts/optimized_translation/../combined_adjudication.py')
# Real current increment: only commit metadata, explicit changed paths and the two small core blobs.
head=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()
real=dict(ns,repo=REPO,head=head)
exec(code,real)
results.append({'case':'real bounded current increment per-commit guard','result':'pass','head':head,'base':ns['BASE'],'commits':len(real['commits']),'touched_paths':len(real['touched']),'core_in_touched':core in real['touched']})
print(json.dumps({'candidate_sha256':H(CANDIDATE.read_bytes()),'tests':results,'count':len(results),'scope':'only extracted per-commit scope block; no build/bundle, source, QA, prepare, upload, commit or integration'},indent=2))
