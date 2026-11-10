"""Independent synthetic-only probe. Imports only the proposed standalone checker."""
import copy, hashlib, importlib.util, json, pathlib, subprocess, sys, tempfile, time
from unittest.mock import patch
D=pathlib.Path(__file__).resolve().parent
CAND=D.with_name('role-contract-convergence-20261110')
spec=importlib.util.spec_from_file_location('standalone_draft', CAND/'scripts/optimized_translation/check_role_draft.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
P,C,A='/root/probe_p','/root/probe_c','/root/probe_a'
base='data/editorial/m6/probe/'
def ref(name):return {'path':base+name,'bytes':123,'sha256':'a'*64}
external={'path':'translation/en/units/SU-000001.json','bytes':123,'sha256':'b'*64}
def fixture(role):
 t={'producer':P,'counter-reviewer':C,'adjudicator':A}[role]
 root={'schema_version':1,'role':role,'task_id':t,m.ROLES[role]:t,'status':'unfinished','author_confirmation':{'actual_author':t}}
 inputs={'schema_version':1,'role':role,'task_id':t}
 own={'report.md':b'Synthetic judgment only.\n','input-locks.json':inputs}
 if role=='producer':
  inputs['target_bases']=[external]
  own['changes.json']={'schema_version':1,'role':role,'producer_task_id':P,'changes':[{'path':external['path'],'pointer':'/segments/0/notes','target_segment_id':'SU-000001-T0001','source_paragraph_ids':['SU-000001-P0001'],'op':'replace','before_present':True,'after_present':True,'before':'Full synthetic note.\nSecond line.','after':'Full changed synthetic note.\nSecond line.'}]}
 elif role=='counter-reviewer':
  root.update(producer_task_id=P,input_freeze_ref=ref('p/output-locks.json'))
  inputs.update(producer_task_id=P,producer_output_lock=ref('p/output-locks.json'),producer_children=[ref('p/input-locks.json'),ref('p/changes.json'),ref('p/report.md')])
 else:
  root.update(format='combined-final-adjudication/v1',author_confirmation={'confirmed_by':A,'complete_effective_assigned_P_C_chain_read':False,'actual_final_literary_adjudication':False},candidate={'new_mandatory_revisions':1,'new_local_holds':0,'extra_English_edits':0,'pending_requirements':['unfinished'],'unresolved_holds':[],'components':[{'component_id':'one','producer_task_id':P,'counter_reviewer_task_id':C,'producer_output_lock':ref('p/output-locks.json'),'counter_output_lock':ref('c/output-locks.json'),'change_file':ref('p/changes.json'),'accepted_change_pointers':['/changes/999999999'],'title_change_file':ref('p/title-change.json'),'accepted_title_change_pointers':['/changes/0']}]})
  inputs.update(format='combined-final-adjudication-inputs/v1',adjudicator_task_id=A,target_bases=[external],source_inputs=[ref('unread-source.jsonl')],interfaces=[],direct_P_C_inputs=[{'component_id':'one','producer_inputs':[external],'counter_inputs':[ref('p/output-locks.json')]}])
  own['selection.json']={'role':role,'task_id':t}
 return t,root,own
cases=[]
def run(name,role='producer',mutate=None,damage=None,expect='ok',limit=None):
 t,root,own=fixture(role)
 if mutate:mutate(root,own)
 with tempfile.TemporaryDirectory(prefix='independent-draft-',dir=D) as tmp:
  repo=pathlib.Path(tmp);parent=base+{'producer':'p','counter-reviewer':'c','adjudicator':'a'}[role]+'/'
  (repo/parent).mkdir(parents=True);root['outputs']=[]
  for name_,v in own.items():
   raw=v if type(v)is bytes else json.dumps(v).encode();f=repo/parent/name_;f.write_bytes(raw)
   root['outputs'].append({'path':parent+name_,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
  rp=parent+'output-locks.json';f=repo/rp;f.write_text(json.dumps(root))
  if damage:damage(repo,rp)
  before={str(p.relative_to(repo)):p.read_bytes() for p in (repo/parent).iterdir() if not p.is_symlink()}
  opened=[];actual=[0];original=pathlib.Path.open
  class Stream:
   def __init__(self,s):self.s=s
   def __enter__(self):self.s.__enter__();return self
   def __exit__(self,*a):return self.s.__exit__(*a)
   def read(self,*a):v=self.s.read(*a);actual[0]+=len(v);return v
  def audit(p,mode='r',*a,**kw):
   assert mode=='rb',('unexpected write or mode',str(p),mode)
   rel=str(p.relative_to(repo));assert pathlib.PurePosixPath(rel).parent==pathlib.PurePosixPath(parent)
   opened.append(rel);return Stream(original(p,mode,*a,**kw))
  old=m.LIMIT
  if limit is not None:m.LIMIT=limit
  try:
   with patch.object(pathlib.Path,'open',audit):r=m.check(repo,rp,role,t,[] if role=='producer' else [(P,C)])
  finally:m.LIMIT=old
  assert r['read_files']==len(opened)<=4 and r['read_bytes']==actual[0]
  assert before=={k:(repo/k).read_bytes() for k in before}
  assert not r['acceptance_checked'] and not r['author_statements_verified']
  state='not_applicable' if not r['applicable'] else 'issue' if r['issues'] else 'ok'
  assert state==expect,(name,state,r)
  cases.append({'case':name,'state':state,'read_files':len(opened),'read_bytes':actual[0],'seconds':r['seconds'],'issues':r['issues']})
  if name=='canonical_c':
   start=time.perf_counter();p=subprocess.run([sys.executable,'-B','-X','pycache_prefix=[historical staging path omitted]',str(CAND/'scripts/optimized_translation/check_role_draft.py'),'--repository',tmp,'--root',rp,'--role',role,'--task-id',t,'--pair',P,C],capture_output=True,text=True)
   cli=json.loads(p.stdout);cli['wall_seconds']=time.perf_counter()-start;cli['returncode']=p.returncode
   assert p.returncode==0 and not p.stderr and before=={k:(repo/k).read_bytes() for k in before}
   return cli

def alter_root(repo,rp,key,value):
 p=repo/rp;x=json.loads(p.read_bytes());x[key]=value;p.write_text(json.dumps(x))
def alter_first(repo,rp,key,value):
 p=repo/rp;x=json.loads(p.read_bytes());x['outputs'][0][key]=value;p.write_text(json.dumps(x))
run('canonical_p_complete_notes_replace')
cli=run('canonical_c','counter-reviewer')
run('canonical_a_unfinished_false_statements_external_unbounded_pointer','adjudicator')
run('wrong_dispatched_identity',mutate=lambda r,o:r.update(producer_task_id=C),expect='issue')
run('legacy_alias',mutate=lambda r,o:r.update(files=[]),expect='issue')
run('bad_pointer',mutate=lambda r,o:o['changes.json']['changes'][0].update(pointer='/segments/00/notes'),expect='issue')
run('boolean_row_bytes',damage=lambda p,n:alter_first(p,n,'bytes',True),expect='issue')
run('boolean_count',mutate=lambda r,o:o['changes.json'].update(change_count=True),expect='issue')
run('traversal_child',damage=lambda p,n:alter_first(p,n,'path',base+'p/../external.md'),expect='issue')
run('external_child',damage=lambda p,n:alter_first(p,n,'path',external['path']),expect='issue')
def symlink(repo,rp):
 p=(repo/rp).with_name('report.md');p.unlink();p.symlink_to(repo/'missing-external')
run('symlink_child',damage=symlink,expect='issue')
run('four_children_root_only',mutate=lambda r,o:o.update(extra=b'x'),expect='not_applicable')
run('four_children_bad_row_wrongly_issue',mutate=lambda r,o:o.update(extra=b'x'),damage=lambda p,n:alter_first(p,n,'bytes',True),expect='issue')
run('reduced_2048_boundary',damage=lambda p,n:(p/n).with_name('report.md').write_bytes(b'x'*2050),expect='issue',limit=2048)
summary={'scope':'14 independent synthetic probes only; no receiver, project module, QA, source/prose, native, cold, Git command or author suite executed','cases':cases,'cli':cli,'max_artifact_files':max(x['read_files'] for x in cases),'max_artifact_bytes':max(x['read_bytes'] for x in cases),'finding':'Valid-root outputs length >3 with malformed row returns applicable:true/issue instead of not_applicable because rows() precedes count check.','not_tested':'Real literary end-to-end, authenticated source/base/member checks, true identity/authorship, full default 1MiB payload, concurrency/TOCTOU, OS-wide syscall trace. Artifact audit wraps Path.open; static review confirms all checker artifact opens use it.'}
(D/'result.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='cases'},indent=2))
