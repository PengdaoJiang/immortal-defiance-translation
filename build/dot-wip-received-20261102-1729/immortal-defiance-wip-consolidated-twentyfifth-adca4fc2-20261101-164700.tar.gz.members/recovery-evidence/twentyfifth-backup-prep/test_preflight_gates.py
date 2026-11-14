"""Tiny exact-AST tests for new read-only gate logic; no formal input reads."""
from pathlib import Path
from types import SimpleNamespace
import argparse,ast,json
HERE=Path(__file__).resolve().parent

def execute(node,values):exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<exact-preflight-AST>','exec'),values)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);a=p.parse_args();assert a.report.is_absolute() and a.report.parent==HERE and not a.report.exists()
 results=[]
 tree=ast.parse((HERE/'check_capacity.py').read_bytes());observe=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='observe');loop=next(n for n in observe.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='paths')
 class FakePath:
  def __init__(self,present):self.present=present
  def exists(self):return self.present
  def is_dir(self):return True
  def is_symlink(self):return False
  def __str__(self):return 'synthetic-prior-proof-dir'
 for present in (True,False):
  fake=FakePath(present);values={'paths':[fake],'footprints':[],'prior_measurements':{str(fake):12345},'subprocess':SimpleNamespace(check_output=lambda args:b'12345 synthetic\n')};execute(loop,values);record,=values['footprints'];assert record['allocated_bytes']==12345
  assert record['measurement_source']==('current_read_only_du' if present else 'locked_historical_measurement_for_budget_only_not_restore_input')
  results.append({'case':'capacity-footprint-'+('present' if present else 'absent-historical-budget'),'passed':True,'no_real_path_deleted_or_used_as_restore_input':True})
 tree=ast.parse((HERE/'check_bindings_and_scope.py').read_bytes());mainnode=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 gate=next(n for n in mainnode.body if isinstance(n,ast.If) and any(isinstance(x,ast.Assert) and 'Root must create exact fixed-boundary file' in ast.unparse(x) for x in n.body))
 args=SimpleNamespace(target='1'*40,tree='2'*40,drafts=3,paragraphs=4,produced=5)
 fixed={k:getattr(args,k) for k in ('target','tree','drafts','paragraphs','produced')};fixed['state']='ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY'
 for label,boundary,accepted in [('pending',{'state':'PENDING_ROOT_FIXED_EXECUTION_BOUNDARY_NOT_BACKUP_COMPLETION'},False),('exact-fixed',fixed,True),('mismatched-fixed',{**fixed,'drafts':6},False)]:
  try:execute(gate,{'args':args,'boundary':boundary})
  except AssertionError:assert not accepted
  else:assert accepted
  results.append({'case':'root-boundary-'+label,'passed':True,'expected_acceptance':accepted})
 report={'synthetic_only':True,'cases':results,'case_count':len(results),'no_real_build_restore_upload_delete_or_default_change':True}
 with a.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps({'report':str(a.report),'cases':len(results),'passed':True}))
if __name__=='__main__':main()
