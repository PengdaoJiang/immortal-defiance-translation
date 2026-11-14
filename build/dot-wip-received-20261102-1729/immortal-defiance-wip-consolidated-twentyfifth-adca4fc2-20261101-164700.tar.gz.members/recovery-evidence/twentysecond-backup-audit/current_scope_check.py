"""Terminal scope observation after root's exact 1618-A addition; read only."""
from pathlib import Path
import ast, hashlib, importlib.util, json, os, subprocess, sys
sys.dont_write_bytecode = True
A=Path(__file__).resolve().parent; W=A.parent; P=W/'twentysecond-backup-prep'; R=W/'immortal-defiance-translation'
TARGET='92057f2b8f8f9c5d2d6e6d1212ef0b8cd0646aff'; TREE='a47aeb3fd202aaff674a0b81b8a0f22334d23700'
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def functions(raw): return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
actual=Path('[historical staging path omitted]'); raw=actual.read_bytes(); current=load(actual,'terminal_current')
# Recover the exact observed initial script from our retained negative fixture;
# that fixture changed only one dictionary value, not any runtime function.
negative=(A/'reject-unrelated-root-remap.py').read_text()
bad="'recovery-candidates/workspace/review-1619-artifacts':Path('"+str(R)+"')"
good="'recovery-candidates/workspace/review-1619-artifacts':Path('"+str(R/'review-1619-artifacts')+"')"
assert negative.count(bad)==1
initial=negative.replace(bad,good,1).encode()
first=json.loads((A/'INDEPENDENT-RESULTS.json').read_bytes())
assert sha(initial)==first['snapshot_observation']['sha256']
assert functions(initial)==functions(raw)
# Import original observed assignments from AST without writing another file.
old={}; exec(compile(ast.parse(initial),'initial-observed-snapshot','exec'),dict(__file__=str(actual),__name__='initial_observed',**{}),old)
for k,v in old['RECOVERY_DIRS'].items(): assert current.RECOVERY_DIRS.get(k)==v,('Lost earlier observed root',k)
for k,v in old['RECOVERY_FILES'].items(): assert current.RECOVERY_FILES.get(k)==v,('Lost earlier observed exact file',k)
newroots={k:str(v) for k,v in current.RECOVERY_DIRS.items() if k not in old['RECOVERY_DIRS']}
assert newroots=={'recovery-candidates/repo/adjudicate-1618-locals':str(R/'adjudicate-1618-locals')}
assert not (R/'adjudicate-1618-locals').is_symlink() and (R/'adjudicate-1618-locals').is_dir()
for name in ('1618-heaven-mercy-A.md','1618-li-muwan-surface-A.md'):
 assert not (R/'adjudicate-1618-locals'/name).is_symlink() and (R/'adjudicate-1618-locals'/name).is_file()
assert current.RECOVERY_DIRS['recovery-candidates/workspace/adjudicate-1618-locals']==W/'adjudicate-1618-locals'
selection=current.selected_files()
for key,directory in current.RECOVERY_DIRS.items():
 assert not directory.resolve().is_relative_to(A) and not directory.resolve().is_relative_to(P)
 if directory.is_dir():
  for f in directory.rglob('*'):
   if f.is_file(): assert selection.get(key+'/'+f.relative_to(directory).as_posix())==f
assert not any(v.resolve().is_relative_to(A) for v in selection.values())
checker=load(P/'check_bindings_and_scope.py','terminal_checker')
checker.verify_scope_subset(actual,P/'snapshot_m5_wip_workspace_twentysecond_candidate.py')
checker.verify_scope_subset(actual,W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py')
env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env.update(GIT_OPTIONAL_LOCKS='0')
git=lambda *a:subprocess.check_output(['git','-C',str(R),*a],env=env).decode().strip()
assert git('rev-parse','HEAD')==TARGET and git('rev-parse',TARGET+'^{tree}')==TREE
assert actual.read_bytes()==raw
result={'passed':True,'current_snapshot_sha256':sha(raw),'bytes':len(raw),'head':TARGET,'tree':TREE,'root_confirmed_new_exact_1618_A_directory':newroots,'old_sibling_key_preserved':True,'all_earlier_observed_roots_and_files_retained':True,'all_function_AST_unchanged':True,'older21_and_latest_reference_subsets_checked':True,'selected_paths_at_terminal_observation':len(selection),'all_regular_files_under_selected_roots_present':True,'audit_and_fixture_tree_not_selected':True,'not_future_execution_snapshot_lock':True,'no_build_restore_upload_default_switch':True}
with (A/'CURRENT-SCOPE-CHECK.json').open('x') as f: json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result,indent=2))
