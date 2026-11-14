"""Independent finite-scope repair audit. No production full/WIP read or real25 operation.
Use the exact producer successor manifest hash supplied by root.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse,ast,copy,datetime,hashlib,importlib.util,json,os,re,subprocess,sys
sys.dont_write_bytecode=True
A=Path(__file__).resolve().parent;P=A.parent/'twenty-fifth-backup-prep';C=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def lock(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def passed(name,**kw):C.append({'case':name,'passed':True,**kw})
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,FileNotFoundError,KeyError,TypeError):passed(name,expected_rejection=True)
 else:raise AssertionError('Unexpected acceptance: '+name)
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def tree(p):return ast.parse(p.read_bytes())
def execute(n,e):
 env=dict(e)
 fn=ast.FunctionDef(name='_exact',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[copy.deepcopy(n)],decorator_list=[])
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'<exact-repaired25-AST>','exec'),env);return env['_exact']()
def replay(name,report,fixture=None):
 t=tree(P/name)
 class Redirect(ast.NodeTransformer):
  count=0
  def visit_Compare(self,n):
   self.generic_visit(n)
   if ast.unparse(n) in ['a.report.parent == HERE','args.report.parent == HERE','a.fixture_dir.parent == HERE']:
    n.comparators[0]=ast.Name(id='AUDIT_PARENT',ctx=ast.Load());self.count+=1
   return n
 x=Redirect();t=x.visit(t);assert x.count==(2 if fixture else 1)
 env={'__name__':'_independent_replay','__file__':str(P/name),'AUDIT_PARENT':A}
 exec(compile(ast.fix_missing_locations(t),str(P/name),'exec'),env);prior=sys.argv
 try:
  sys.argv=[str(P/name),'--report',str(A/report)]
  if fixture:sys.argv+=['--fixture-dir',str(A/fixture)]
  env['main']()
 finally:sys.argv=prior
 obj=json.loads((A/report).read_bytes());passed('independent-replay-'+name,case_count=obj['case_count'],report=lock(A/report),sole_harness_change='report and fixture parent guard redirected in memory')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--expected-manifest-sha256',required=True);ap.add_argument('--expected-manifest-bytes',type=int,required=True);q=ap.parse_args()
 sums=P/'SCOPE-REPAIR-SHA256SUMS.json';before=lock(sums);assert before['sha256']==q.expected_manifest_sha256 and before['bytes']==q.expected_manifest_bytes
 manifest=json.loads(sums.read_bytes());rows=manifest['files']
 def checkrows():
  for row in rows:
   path=Path(row['path']);path=path if path.is_absolute() else P/path;assert path.is_relative_to(P)
   if row.get('kind','').startswith('symlink'):
    assert path.is_symlink() and os.readlink(path)==row['link_target'] and sha(os.readlink(path).encode())==row['link_target_string_sha256'];continue
   assert path.is_file() and not path.is_symlink();got=lock(path);assert got['bytes']==row['bytes'] and got['sha256']==row['sha256'],path
 checkrows();passed('all-exact-successor-manifest-locks',manifest=before,entries=len(rows))
 retention=json.loads((P/'ORIGINAL-CANDIDATE-RETENTION.json').read_bytes());assert len(retention['original_files'])==51
 originals={}
 for row in retention['original_files']:
  p=P/row['retained_original_relative_path'];b=p.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];originals[row['original_relative_path']]=p
 assert sha(originals['SHA256SUMS.json'].read_bytes())=='c5d0a1901a0e616a827f4863ac22623f6b01cc40be2d578b6a44d540de9d7206'
 passed('all51-original-files-preserved-and-original-c5-manifest-not-resigned')
 original=tree(originals['check_bindings_and_scope.py']);current=tree(P/'check_bindings_and_scope.py')
 oldf={n.name:n for n in original.body if isinstance(n,ast.FunctionDef)};newf={n.name:n for n in current.body if isinstance(n,ast.FunctionDef)}
 assert set(newf)-set(oldf)=={'required_execution_files','verify_required_execution_scope'}
 for n in set(oldf)-{'main'}:assert ast.dump(oldf[n],include_attributes=False)==ast.dump(newf[n],include_attributes=False),n
 oldassert=[ast.dump(n,include_attributes=False) for n in ast.walk(oldf['main']) if isinstance(n,ast.Assert)]
 newassert=[ast.dump(n,include_attributes=False) for n in ast.walk(newf['main']) if isinstance(n,ast.Assert)]
 # Only the old combined NEW-report guard was split for the explicit read-only phase.
 reportguard=next(n for n in ast.walk(oldf['main']) if isinstance(n,ast.Assert) and 'args.report.is_absolute()' in ast.unparse(n))
 missing=[x for x in oldassert if x not in newassert and x!=ast.dump(reportguard,include_attributes=False)];assert not missing
 passed('all-inherited-checker-functions-and-security-assertions-retained',old_assertions=len(oldassert),new_assertions=len(newassert),only_original_assertion_restructured=ast.unparse(reportguard))
 for name in ['check_capacity.py','archive_transport.py','audit_wip_input_preservation.py','build_m5_cumulative_twentyfifth_20261101.py','consolidate_m5_wip_twentyfifth_20261101.py','verify-cumulative-twentyfifth-20261101.py','verify_consolidated_wip_twentyfifth_20261101.py','snapshot_m5_wip_workspace_twentyfifth_candidate.py']:
  assert (P/name).read_bytes()==originals[name].read_bytes();passed('unchanged-from-original25-'+name)
 amap=json.loads((P/'ROOT-ALLOWLIST.json').read_bytes());allow=amap['exact_RECOVERY_FILES_additions'];oldallow=json.loads(originals['ROOT-ALLOWLIST.json'].read_bytes())['exact_RECOVERY_FILES_additions'];assert len(oldallow)==89 and all(allow[k]==v for k,v in oldallow.items())
 for k,v in allow.items():assert not any(c in k+v for c in '*?[]') and Path(v).is_absolute()
 permanent=amap['exact_new_live_evidence_additions_without_utility_overrides'];utility=amap['exact_consolidator_RECOVERY_FILES_additions'];assert len(utility)==7 and not set(permanent)&set(utility)
 assert all(k.startswith('recovery-evidence/twentyfifth-backup-prep/') and allow[k]==v for k,v in permanent.items())
 assert permanent=={k:v for k,v in allow.items() if k.startswith('recovery-evidence/twentyfifth-backup-prep/')}
 assert not any('scope-fixture' in v or 'tiny-fixture' in v for v in allow.values())
 passed('finite-successor-map-all89-preserved-and-permanent-vs-memory-utility-separated',exact_pairs=len(allow),permanent_evidence_pairs=len(permanent),utility_pairs=7)
 for p in P.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 passed('all-current-python-compiles-without-production-execution')
 replay('test_delta_scope.py','RETAINED-SMALL-DELTA-REPAIRED.json')
 replay('test_preflight_gates.py','RETAINED-PREFLIGHT-REPAIRED.json')
 replay('test_required_scope.py','RETAINED-SCOPE-REPAIR.json','scope-retained')
 checker=load(P/'check_bindings_and_scope.py','independent_repaired25');root=A/'scope-independent';root.mkdir();cases_original_here=checker.HERE
 def fixture(label,missing=(),link=None):
  base=root/label;base.mkdir();checker.HERE=base;report=base/'CHECK-root-20990101-010203.json';required=checker.required_execution_files(report)
  for key,path in required.items():
   if path.name in missing:continue
   if path.name==link:
    target=base/'link-target';target.write_bytes(b'nonsecret tiny adversarial fixture\n');path.symlink_to(target.name)
   else:path.write_bytes(b'current required fixture\n')
  allow={k:str(p) for k,p in required.items()};mapped=dict(required);selected={k:p for k,p in required.items() if p.is_file()};return base,required,allow,mapped,selected
 base,req,approved,mapped,selected=fixture('ready-all-six');assert checker.verify_required_execution_scope(req,approved,mapped,selected,True)['stage']=='CAPTURE_READY_ALL_SIX_PRESENT';passed('independent-all-six-real-current-files-accept')
 names=[p.name for p in req.values()]
 for name in names:
  base,req,approved,mapped,selected=fixture('missing-'+name,missing=[name])
  reject('physical-missing-'+name,lambda req=req,approved=approved,mapped=mapped:checker.verify_required_execution_scope(req,approved,mapped,dict(req),True))
  if not name.startswith(('CHECK-root-','CAPACITY-root-')):reject('binding-phase-fixed-file-missing-'+name,lambda req=req,approved=approved,mapped=mapped,selected=selected:checker.verify_required_execution_scope(req,approved,mapped,selected,False))
 for name in names:
  base,req,approved,mapped,selected=fixture('symlink-'+name,link=name)
  reject('physical-symlink-'+name,lambda req=req,approved=approved,mapped=mapped,selected=selected:checker.verify_required_execution_scope(req,approved,mapped,selected,True))
 base,req,approved,mapped,selected=fixture('pending-two-reports',missing=[n for n in names if n.startswith(('CHECK-root-','CAPACITY-root-'))]);pending=checker.verify_required_execution_scope(req,approved,mapped,selected,False);assert sum(x['state']=='PENDING_REPORT_GENERATION_NOT_CAPTURE_READY' for x in pending['required_files'])==2;passed('only-two-reports-pending-is-binding-only-never-capture-ready')
 reject('pending-two-reports-cannot-capture',lambda:checker.verify_required_execution_scope(req,approved,mapped,selected,True))
 # Execute exact production final-readiness branch, real tiny files; no actual25 final config.
 branch=next(n for n in newf['main'].body if isinstance(n,ast.If) and ast.unparse(n.test)=='args.capture_ready' and any(isinstance(x,ast.Return) for x in n.body))
 assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ['open','write_text','write_bytes','unlink','rename','replace'] for n in ast.walk(branch))
 passed('capture-ready-branch-contains-no-report-write-or-removal')
 def branch_fixture(label,change=None,mutate_during_select=None):
  base,req,approved,mapped,selected=fixture('branch-'+label);report=next(p for p in req.values() if p.name.startswith('CHECK-root-'));capacity=next(p for p in req.values() if p.name.startswith('CAPACITY-root-'));snapshot=base/'runtime.py';snapshot.write_bytes(b'# tiny immutable runtime\n');snapshot_raw=snapshot.read_bytes();raw=b'tiny-config';target='1'*40;tree='2'*40
  counts={'target':target,'tree':tree,'drafts':3,'source_paragraphs_sum_from_pinned_units_not_body_reaudit':4,'produced':['fixture']};boundary={'state':'ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY'}
  prev={'fixed_formal_boundary_checked':counts,'config_sha256':sha(raw),'execution_boundary_state':boundary['state'],'current_snapshot':{'sha256':sha(snapshot_raw)},'execution_required_scope':{'stage':'BINDINGS_ONLY_CAPTURE_READINESS_STILL_REQUIRED'},'capture_ready':False}
  cap={'gate':'PLANNING_PASS_REFRESH_BEFORE_EXECUTION','mandatory_new_independent_bare_count':2,'mandatory_new_pure_WIP_restore_count':2}
  if change:change(prev,cap)
  report.write_text(json.dumps(prev)+'\n');capacity.write_text(json.dumps(cap)+'\n');before_report=report.read_bytes();before_capacity=capacity.read_bytes();out=[]
  def select():
   if mutate_during_select=='CHECK':report.write_bytes(before_report+b' ')
   if mutate_during_select=='CAPACITY':capacity.write_bytes(before_capacity+b' ')
   if mutate_during_select=='runtime':snapshot.write_bytes(snapshot_raw+b' ')
   return {k:p for k,p in mapped.items() if p.is_file()}
  env={**checker.__dict__,'args':SimpleNamespace(capture_ready=True,report=report,target=target,tree=tree),'required':req,'approved':approved,'module':SimpleNamespace(RECOVERY_FILES=mapped,selected_files=select),'counts':counts,'raw':raw,'snapshot':snapshot,'snapshot_raw':snapshot_raw,'boundary':boundary,'print':lambda x:out.append(json.loads(x))}
  def run():
   try:execute(branch,env)
   finally:
    if not mutate_during_select:assert report.read_bytes()==before_report and capacity.read_bytes()==before_capacity
   assert out and out[-1]['capture_ready'] and out[-1]['passed'] and prev['capture_ready'] is False
   assert out[-1]['check_report_sha256']==sha(before_report) and out[-1]['capacity_report_sha256']==sha(before_capacity)
  return run,base
 fn,_=branch_fixture('valid');fn();passed('independent-final-existing-CHECK-capacity-real-read-and-exact-output-locks')
 changes=[('CHECK-counts',lambda p,c:p.update(fixed_formal_boundary_checked={})),('CHECK-config',lambda p,c:p.update(config_sha256='0'*64)),('CHECK-runtime',lambda p,c:p.update(current_snapshot={'sha256':'0'*64})),('CHECK-state',lambda p,c:p.update(execution_boundary_state='PENDING')),('CHECK-stage',lambda p,c:p.update(execution_required_scope={'stage':'CAPTURE_READY_ALL_SIX_PRESENT'})),('capacity-blocked',lambda p,c:c.update(gate='BLOCKED_INSUFFICIENT_CAPACITY')),('capacity-one-bare',lambda p,c:c.update(mandatory_new_independent_bare_count=1)),('capacity-one-WIP',lambda p,c:c.update(mandatory_new_pure_WIP_restore_count=1))]
 for label,change in changes:
  fn,_=branch_fixture(label,change);reject('exact-final-branch-'+label,fn)
 for part in ['CHECK','CAPACITY','runtime']:
  fn,_=branch_fixture('late-'+part,mutate_during_select=part);reject('exact-final-branch-late-mutation-'+part,fn)
 checker.HERE=cases_original_here
 # The production CLI accepts --capture-ready but actual unknown boundary still rejects.
 h=subprocess.run([sys.executable,str(P/'check_bindings_and_scope.py'),'--help'],capture_output=True,text=True,check=True);assert '--capture-ready' in h.stdout
 blocks=re.findall(r'```sh\n(.*?)```',(P/'README.md').read_text(),re.S)
 for b in blocks:subprocess.run(['bash','-n'],input=b,text=True,capture_output=True,check=True)
 production=next(b for b in blocks if 'set -euo pipefail' in b);assert production.index('--capture-ready')<production.index('python "$P/consolidate_m5_wip_twentyfifth_20261101.py"')
 assert 'capture_ready:false' in (P/'README.md').read_text() and 'Preserve stdout as root execution proof' in (P/'README.md').read_text()
 passed('actual-capture-ready-CLI-and-failfast-recipe-before-consolidation',production_recipe_not_run=True)
 assert not (P/'inputs-twentyfourth-plus-eight.json').exists() and not (P/'ROOT-EXECUTION-BOUNDARY.json').exists();passed('actual-final-config-and-boundary-still-absent-not-invented')
 checkrows();assert lock(sums)==before;passed('successor-locks-reverified-at-end-no-producer-edit')
 files=[p for p in root.rglob('*') if p.is_file() and not p.is_symlink()]
 out={'status':'PASS_REPAIRED_PENDING_CANDIDATE_ONLY_NOT_REAL25_EXECUTION_OR_RECOVERY','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independent_task_id':'/root/audit_twenty_fifth_backup','successor_manifest':before,'case_count':len(C),'cases':C,'fixture_regular_bytes':sum(p.stat().st_size for p in files),'fixture_symlinks_retained':sum(p.is_symlink() for p in root.rglob('*')),'original_defect_fixed_by_mandatory_six_file_capture_ready_phase':True,'no_actual_final_boundary_full_archive_read_backup_restore_remote_operation_delete_or_live_repo_change':True,'remaining':'Root must fix actual9 inputs/eighth target counts/report literals/fresh runtime and locks, obtain distinct final binding review, actually run and preserve exit0/output of capture-ready immediately before capture, retain stable identities, actual local+remote-only independent recoveries and full preservation/raw proof. Initial CHECK remains capture_ready:false by design; no real capture-ready PASS is claimed here.'}
 (A/'INDEPENDENT-RESULTS-successor.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'report':str(A/'INDEPENDENT-RESULTS-successor.json'),'cases':len(C),'status':out['status']},indent=2))
if __name__=='__main__':main()
