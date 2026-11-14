from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import ast,hashlib,importlib.util,json,re,shutil,subprocess,sys
sys.dont_write_bytecode=True
R=Path('.');C=R.parent/'v10-package-current-layout-20261101';A=R.parent/'v10-final-independent-tool-audit-20261101/r2-audit'
def ident(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()}
meta=json.loads((C/'R2-code-artifact-identities.json').read_bytes());n=0
for group,rows in meta.items():
 if isinstance(rows,list):
  for row in rows:assert ident(Path(row['path']))=={k:row[k] for k in ('bytes','sha256')},row['path'];n+=1
oldmeta=json.loads((C/'FINAL-code-artifact-identities.json').read_text())
for group in ('inherited_primitive_dependencies','native_pipeline_dependencies'):
 for row in oldmeta[group]:assert ident(Path(row['path']))=={k:row[k] for k in ('bytes','sha256')}
snapshot={str(p):ident(p) for p in C.iterdir() if p.is_file()};protected={str(R/p):ident(R/p) for p in ['data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest.json','data/governance/task-receipts.tsv','data/editorial/translation-work-packages.json']}
# Independent unified diff replay into memory only.
lines=(C/'R2-narrow-code.diff').read_text().splitlines(keepends=True);i=0;rebuilt=[]
while i<len(lines):
 assert lines[i].startswith('--- ');old=Path(lines[i][4:].strip());i+=1;assert lines[i].startswith('+++ ');new=Path(lines[i][4:].strip());i+=1;src=old.read_text().splitlines(keepends=True);out=[];pos=0
 while i<len(lines) and not lines[i].startswith('--- '):
  m=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?',lines[i]);assert m;i+=1;start=int(m[1])-1;out+=src[pos:start];pos=start;oldn=newn=0
  while i<len(lines) and not lines[i].startswith(('--- ','@@ ')):
   x=lines[i];i+=1
   if x.startswith('\\ No newline'):continue
   if x[0] in ' -':assert src[pos]==x[1:];pos+=1;oldn+=1
   if x[0] in ' +':out.append(x[1:]);newn+=1
  assert oldn==int(m[2] or 1) and newn==int(m[4] or 1)
 out+=src[pos:];assert ''.join(out).encode()==new.read_bytes();rebuilt.append(str(new))
(A/'R2-AUDIT-input-locks.json').write_text(json.dumps({'candidate_metadata':meta,'candidate_snapshot':snapshot,'formal_protected':protected,'diff_replayed':rebuilt},indent=2)+'\n')
T=A/'candidate-copy';shutil.copytree(C,T,dirs_exist_ok=True)
result=subprocess.run([sys.executable,'-B',str(T/'verify_v10_metadata_r2.py'),'--repo',str(R)],capture_output=True,text=True);(A/'R2-reproduction.stdout').write_text(result.stdout);(A/'R2-reproduction.stderr').write_text(result.stderr);assert result.returncode==0,result.stderr
shutil.copyfile(T/'R2-narrow-tests.json',A/'R2-reproduced-narrow-results.json')
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=load('independent_r2_install',C/'install_v10_m5_producer_r2.py');q=m.q;raw=(R/q.R1_MANIFEST).read_bytes();base=json.loads(raw);expected=deepcopy(base);expected.update(prepared_by='/root',mechanical_preparer_task_id='/root',technical_tool_author_task_id='/root/prepare_v10_package_layout',proposed_domain_path='data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest-r2.json')
class Memory:
 def __init__(self,r1=raw,r2=None):self.r1,self.r2=r1,r2
 def read(self,path):
  if path==q.R1_MANIFEST:return self.r1
  if path==q.DOMAIN and self.r2 is not None:return self.r2
  raise RuntimeError('unexpected memory input')
checks=[]
def reject(name,call):
 try:call()
 except (RuntimeError,ValueError,KeyError):checks.append({'case':name,'rejected':True});return
 raise AssertionError('Unexpected acceptance '+name)
assert q.validate_r2_manifest(Memory(),expected)==expected
assert expected['prepared_at_utc']=='2026-11-01T06:20:05.299889+00:00' and expected['m5_subject_sha256']==base['m5_subject_sha256']
assert {k for k in set(base)|set(expected) if base.get(k)!=expected.get(k)}=={'prepared_by','mechanical_preparer_task_id','technical_tool_author_task_id','proposed_domain_path'}
checks.append({'case':'independent four-field exact successor oracle/time/subject','passed':True})
for key in base:
 bad=deepcopy(expected);bad[key]={'UNLISTED_MUTATION':key};reject('changed original field '+key,lambda bad=bad:q.validate_r2_manifest(Memory(),bad))
for key in list(expected):
 bad=deepcopy(expected);del bad[key];reject('missing field '+key,lambda bad=bad:q.validate_r2_manifest(Memory(),bad))
for path,value in [('schema_version',True),('summary.expected_units',136.0),('summary.covered_paragraphs',8010.0)]:
 bad=deepcopy(expected)
 if '.' in path:k,j=path.split('.');bad[k][j]=value
 else:bad[path]=value
 reject('parsed type mutation '+path,lambda bad=bad:q.validate_r2_manifest(Memory(),bad))
reject('changed exact r1 whitespace',lambda:q.validate_r2_manifest(Memory(raw+b' '),expected))
current=deepcopy(expected);current['prepared_at_utc']='2026-11-01T06:27:00Z';assert q.r2_manifest_for_current(Memory(),current,q.DOMAIN)==expected
# Static derived-summary oracle, no installer main/preflight or manifest generation.
tree=ast.parse((C/'install_v10_m5_producer_r2.py').read_bytes());main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='main');summary=next(x.value for x in ast.walk(main) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='summary' for t in x.targets));values={k.value:v for k,v in zip(summary.keys,summary.values)};node=values['tooling_author_task_id'];actual=getattr(q,node.attr) if isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name) and node.value.id=='q' else 'UNRESOLVED';blockers=[]
if actual!='/root/prepare_v10_package_layout':blockers.append({'location':'install_v10_m5_producer_r2.py:410','field':'summary.tooling_author_task_id','current_expression':ast.unparse(node),'actual_value':actual,'required_value':'/root/prepare_v10_package_layout','minimal_fix':'q.TECHNICAL_TOOL_AUTHOR_TASK_ID instead of q.MECHANICAL_PREPARER; retain actual_executor_task_id_declared'})
checks.append({'case':'installer derived tooling author separated from root preparer','passed':not blockers,'actual_value':actual})
# Independent AST check of all inherited native behavior, apart from declared additions.
def funcs(path):return {x.name:x for x in ast.parse(path.read_bytes()).body if isinstance(x,ast.FunctionDef)}
old,new=funcs(C/'preview_v10_m5_inputs_final.py'),funcs(C/'preview_v10_m5_inputs_r2.py')
for name in set(old)-{'content_candidate'}:assert ast.dump(old[name])==ast.dump(new[name])
f=deepcopy(new['content_candidate']);matches=[x for x in f.body if isinstance(x,ast.Assign) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Name) and x.value.func.id=='r2_manifest_for_current'];assert len(matches)==1;f.body.remove(matches[0]);assert ast.dump(f)==ast.dump(old['content_candidate'])
old,new=funcs(C/'install_v10_m5_producer_final.py'),funcs(C/'install_v10_m5_producer_r2.py')
for name in set(old)-{'main','compare_frozen_manifest'}:assert ast.dump(old[name])==ast.dump(new[name])
f=deepcopy(new['compare_frozen_manifest']);matches=[x for x in f.body if isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Attribute) and x.value.func.attr=='validate_r2_manifest'];assert len(matches)==1;f.body.remove(matches[0]);assert ast.dump(f)==ast.dump(old['compare_frozen_manifest'])
f=deepcopy(new['main']);summ=next(x.value for x in ast.walk(f) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='summary' for t in x.targets));j=next(i for i,k in enumerate(summ.keys) if isinstance(k,ast.Constant) and k.value=='tooling_author_task_id');assert summ.values[j].attr=='TECHNICAL_TOOL_AUTHOR_TASK_ID';summ.values[j].attr='MECHANICAL_PREPARER';assert ast.dump(f)==ast.dump(old['main'])
checks.append({'case':'independent AST confirms all native QA/receipt/atomic behavior inherited except exact conversion/comparator guard/summary value','passed':True})
for path,want in snapshot.items():assert ident(Path(path))==want,path
for path,want in protected.items():assert ident(Path(path))==want,path
report={'status':'BLOCKED' if blockers else 'PASS','blockers':blockers,'advertised_locks_checked':n,'narrow_diff_exact':True,'maker_cases_reproduced':json.loads((A/'R2-reproduced-narrow-results.json').read_text())['passed_cases'],'independent_cases':len(checks),'checks':checks,'actual_r1_preserved':True,'all_candidate_files_preserved':True,'not_run':['actual prepare/r2 manifest generation','actual installer/default preflight','native QA/233 rerun','literary rereading','formal writes/install','receipt allocation/assembly/registration','Git writes']}
(A/'R2-independent-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
