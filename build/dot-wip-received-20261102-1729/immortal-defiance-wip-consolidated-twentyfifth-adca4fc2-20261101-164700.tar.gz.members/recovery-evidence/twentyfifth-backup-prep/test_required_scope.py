"""Exact current-stage reverse-scope adversarial tests; no formal backup/gate."""
from pathlib import Path
from types import SimpleNamespace
import argparse, ast, copy, hashlib, importlib.util, json, re, sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent

def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);p.add_argument('--fixture-dir',type=Path,required=True);a=p.parse_args()
 assert a.report.is_absolute() and a.report.parent==HERE and not a.report.exists()
 assert a.fixture_dir.is_absolute() and a.fixture_dir.parent==HERE and not a.fixture_dir.exists();a.fixture_dir.mkdir()
 checker=load(HERE/'check_bindings_and_scope.py','repaired25_checker');cases=[]
 def passed(name,**more):cases.append({'case':name,'passed':True,**more})
 def rejects(name,fn):
  try:fn()
  except (AssertionError,FileNotFoundError):passed(name,expected_rejection=True)
  else:raise AssertionError('Unexpected acceptance: '+name)
 def fixture(label,missing=(),symlink=None):
  base=a.fixture_dir/label;base.mkdir();checker.HERE=base
  report=base/'CHECK-root-20990101-010203.json';required=checker.required_execution_files(report)
  for key,path in required.items():
   if path.name in missing:continue
   if path.name==symlink:
    target=base/'tiny-symlink-target.txt';target.write_bytes(b'not allowed through link\n');path.symlink_to(target.name)
   else:path.write_bytes(b'tiny required fixture\n')
  approved={k:str(v) for k,v in required.items()};selection={k:v for k,v in required.items() if v.is_file()}
  return required,approved,dict(required),selection
 required,approved,mapped,selection=fixture('all-six')
 def verify(required=required,approved=approved,mapped=mapped,selection=selection,ready=True):
  return checker.verify_required_execution_scope(required,approved,mapped,selection,ready)
 assert verify()['stage']=='CAPTURE_READY_ALL_SIX_PRESENT';passed('all-six-real-regular-files-exact-maps-and-selection-accept')
 for key in required:
  rejects('omitted-selected-key-'+Path(key).name,lambda key=key:verify(selection={k:v for k,v in selection.items() if k!=key}))
  rejects('omitted-live-map-key-'+Path(key).name,lambda key=key:verify(mapped={k:v for k,v in mapped.items() if k!=key}))
  rejects('wrong-live-map-'+Path(key).name,lambda key=key:verify(mapped={**mapped,key:a.fixture_dir/'wrong-but-not-required.txt'}))
  rejects('missing-approval-'+Path(key).name,lambda key=key:verify(approved={k:v for k,v in approved.items() if k!=key}))
 rejects('empty-prep-selection-never-capture-pass',lambda:verify(selection={}))
 r,allow,m,s=fixture('missing-execution',missing=('EXECUTION-SHA256SUMS.json',))
 rejects('actually-missing-execution-file-fails-even-if-map-and-selection-forged',lambda:checker.verify_required_execution_scope(r,allow,m,dict(r),True))
 r,allow,m,s=fixture('reports-not-produced',missing=('CHECK-root-20990101-010203.json','CAPACITY-root-20990101-010203.json'))
 result=checker.verify_required_execution_scope(r,allow,m,s,False)
 assert result['stage']=='BINDINGS_ONLY_CAPTURE_READINESS_STILL_REQUIRED' and sum(x['state'].startswith('PENDING_') for x in result['required_files'])==2
 passed('binding-phase-allows-only-two-not-yet-generated-report-files-not-capture-completion')
 rejects('same-two-pending-reports-fail-final-capture-readiness',lambda:checker.verify_required_execution_scope(r,allow,m,s,True))
 r,allow,m,s=fixture('symlink-execution',symlink='EXECUTION-SHA256SUMS.json')
 rejects('actual-file-symlink-fails-with-correct-allow-map-and-is-file-selection',lambda:checker.verify_required_execution_scope(r,allow,m,s,True))
 checker.HERE=HERE
 rejects('nonliteral-or-unfixed-CHECK-report-name-rejected',lambda:checker.required_execution_files(HERE/'CHECK-root-UNAPPROVED.json'))
 # The exact capture-ready branch contains no output-file write: failed final
 # readiness cannot mutate the original bindings-only pending-capture artifact.
 tree=ast.parse((HERE/'check_bindings_and_scope.py').read_bytes());main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 final=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='args.capture_ready' and any(isinstance(x,ast.Return) for x in n.body))
 assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('open','write_text','write_bytes','unlink','rename','replace') for n in ast.walk(final))
 passed('final-readiness-branch-is-read-only-no-report-mutation-on-pass-or-failure')
 # Execute the exact final AST branch against real tiny report/config/tool files.
 # Only formal Git/content enumeration is supplied as already-computed fixture
 # values; its exact preceding hash/HEAD/tree assertions are tested separately.
 r,allow,m,s=fixture('real-file-final-branch');base=next(iter(r.values())).parent;checker.HERE=base
 report=next(p for p in r.values() if p.name.startswith('CHECK-root-'))
 capacity=next(p for p in r.values() if p.name.startswith('CAPACITY-root-'))
 snapshot=base/'tiny-snapshot.py';snapshot.write_bytes(b'# tiny retained collector fixture\n');snapshot_raw=snapshot.read_bytes()
 raw=b'fixture-final-config';target='1'*40;target_tree='2'*40
 counts={'target':target,'tree':target_tree,'drafts':3,'source_paragraphs_sum_from_pinned_units_not_body_reaudit':4,'produced':['fixture']}
 boundary={'state':'ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY','input_config_sha256':checker.sha(raw),'runtime_snapshot_sha256':checker.sha(snapshot_raw),'last_backed_up_head':'3'*40}
 previous={'fixed_formal_boundary_checked':counts,'config_sha256':checker.sha(raw),'execution_boundary_state':boundary['state'],'current_snapshot':{'sha256':checker.sha(snapshot_raw)},'execution_required_scope':{'stage':'BINDINGS_ONLY_CAPTURE_READINESS_STILL_REQUIRED'},'capture_ready':False}
 cap={'gate':'PLANNING_PASS_REFRESH_BEFORE_EXECUTION','mandatory_new_independent_bare_count':2,'mandatory_new_pure_WIP_restore_count':2}
 args=SimpleNamespace(capture_ready=True,target=target,tree=target_tree,report=report)
 def write_variant(label,prior,capacity_value):
  # Retain each exact adversarial input as well as exercising the actual reader.
  (base/(label+'-CHECK-input.json')).write_text(json.dumps(prior)+'\n')
  (base/(label+'-CAPACITY-input.json')).write_text(json.dumps(capacity_value)+'\n')
  report.write_text(json.dumps(prior)+'\n');capacity.write_text(json.dumps(capacity_value)+'\n')
 def run_node(node,extra):
  env={**checker.__dict__,**extra}
  fn=ast.FunctionDef(name='_exact_gate',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[copy.deepcopy(node)],decorator_list=[])
  exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'<exact-current25-final-phase>','exec'),env)
  return env['_exact_gate']()
 def final_run():
  output=[];before_check=report.read_bytes();before_capacity=capacity.read_bytes()
  module=SimpleNamespace(RECOVERY_FILES=m,selected_files=lambda:{k:p for k,p in m.items() if p.is_file()})
  try:run_node(final,{'args':args,'counts':counts,'boundary':boundary,'raw':raw,'snapshot':snapshot,'snapshot_raw':snapshot_raw,'required':r,'approved':allow,'module':module,'print':lambda text:output.append(json.loads(text))})
  finally:assert report.read_bytes()==before_check and capacity.read_bytes()==before_capacity
  assert output and output[0]['capture_ready'] and output[0]['report_not_overwritten']==str(report)
 write_variant('valid',previous,cap);final_run();passed('exact-final-branch-real-existing-reports-PASS-without-overwrite')
 initial=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='args.capture_ready' and 'Capture-readiness requires five formal arguments' in ast.unparse(n))
 run_node(initial,{'args':args});passed('capture-ready-existing-report-does-not-enter-normal-nooverwrite-guard')
 rejects('normal-NEW-CHECK-still-rejects-existing-report',lambda:run_node(initial,{'args':SimpleNamespace(capture_ready=False,target=target,report=report)}))
 for label,bad in [('wrong-counts',{**previous,'fixed_formal_boundary_checked':{}}),('wrong-config',{**previous,'config_sha256':'0'*64}),('wrong-runtime',{**previous,'current_snapshot':{'sha256':'0'*64}}),('wrong-boundary-state',{**previous,'execution_boundary_state':'PENDING'}),('wrong-initial-stage',{**previous,'execution_required_scope':{'stage':'CAPTURE_READY_ALL_SIX_PRESENT'}})]:
  write_variant(label,bad,cap);rejects('real-file-final-branch-'+label,final_run)
 for label,bad in [('capacity-not-PASS',{**cap,'gate':'BLOCKED_INSUFFICIENT_CAPACITY'}),('capacity-one-bare',{**cap,'mandatory_new_independent_bare_count':1}),('capacity-one-WIP',{**cap,'mandatory_new_pure_WIP_restore_count':1})]:
  write_variant(label,previous,bad);rejects('real-file-final-branch-'+label,final_run)
 # Reuse the exact production hash/runtime/HEAD/tree gates, not reimplementations.
 rawgate=next(n for n in main.body if isinstance(n,ast.Assert) and ast.unparse(n.test).startswith('sha(raw) =='))
 runtimegate=next(n for n in main.body if isinstance(n,ast.If) and 'Live collector differs from root-fixed exact execution hash' in ast.unparse(n))
 headgate=next(n for n in main.body if isinstance(n,ast.If) and "git('merge-base', '--is-ancestor'" in ast.unparse(n))
 for label,node,extra in [('config-now-changed',rawgate,{'raw':raw+b'changed'}),('runtime-now-changed',runtimegate,{'snapshot_raw':snapshot_raw+b'changed'}),('HEAD-now-changed',headgate,{'git':lambda *a:('4'*40+'\n').encode()}),('tree-now-changed',headgate,{'git':lambda *a:((target if a==('rev-parse','HEAD') else '4'*40)+'\n').encode()})]:
  rejects('exact-preceding-current-'+label,lambda node=node,extra=extra:run_node(node,{'args':args,'boundary':boundary,'raw':raw,'snapshot_raw':snapshot_raw,**extra}))
 write_variant('final-valid-pending-capture-artifact',previous,cap);final_run()
 passed('failed-final-attempts-never-relabel-or-overwrite-bindings-only-report')
 checker.HERE=HERE
 # Actual composition, not a bulk89 map install: retain the live adjacent helper;
 # inject only compact evidence permanently, seven tools only in test memory.
 livepath=Path('[historical staging path omitted]');before=livepath.read_bytes();live=load(livepath,'repair25_actual_collector')
 amap=json.loads((HERE/'ROOT-ALLOWLIST.json').read_bytes());allmap=amap['exact_RECOVERY_FILES_additions']
 compact={k:Path(v) for k,v in allmap.items() if k.startswith('recovery-evidence/twentyfifth-backup-prep/')}
 live.RECOVERY_FILES.update(compact)
 adjacent=livepath.resolve().with_name('archive_transport.py')
 assert live.RECOVERY_FILES['tools/backup/archive_transport.py']==adjacent
 assert live.selected_files()['tools/backup/archive_transport.py']==adjacent
 assert adjacent.read_bytes()==(HERE/'archive_transport.py').read_bytes()
 passed('actual-live-plus-only-compact-evidence-keeps-adjacent-helper-selected-byte-identical')
 utilities={k:Path(v) for k,v in amap['exact_consolidator_RECOVERY_FILES_additions'].items()};assert len(utilities)==7
 live.RECOVERY_FILES.update(utilities);selected=live.selected_files()
 assert all(selected.get(k)==v and allmap.get(k)==str(v) for k,v in utilities.items())
 passed('actual-seven-utility-in-memory-composition-selected-and-exactly-approved')
 assert livepath.read_bytes()==before
 passed('composition-test-did-not-modify-live-collector',observed_live_bytes=len(before),observed_live_sha256=hashlib.sha256(before).hexdigest())
 files=[p for p in a.fixture_dir.rglob('*') if p.is_file() and not p.is_symlink()]
 result={'candidate_only':True,'passed':True,'case_count':len(cases),'cases':cases,'finite_fixture_regular_bytes':sum(p.stat().st_size for p in files),'retained_symlink_adversarial_fixture_count':sum(p.is_symlink() for p in a.fixture_dir.rglob('*')),'only_current_six_required_not_all_allowlist_or_historical_roots':True,'no_real_final_preflight_backup_restore_upload_delete_or_live_write':True}
 with a.report.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps({'report':str(a.report),'cases':len(cases),'fixture_bytes':result['finite_fixture_regular_bytes'],'passed':True}))
if __name__=='__main__':main()
