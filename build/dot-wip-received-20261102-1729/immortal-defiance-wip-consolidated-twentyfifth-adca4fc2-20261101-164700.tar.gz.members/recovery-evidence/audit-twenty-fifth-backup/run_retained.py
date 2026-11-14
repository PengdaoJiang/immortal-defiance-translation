from pathlib import Path
import ast,sys,json,hashlib
sys.dont_write_bytecode=True
A=Path(__file__).resolve().parent;P=A.parent/'twenty-fifth-backup-prep'
for name,out in [('test_delta_scope.py','RETAINED-SMALL-DELTA-TESTS.json'),('test_preflight_gates.py','RETAINED-PREFLIGHT-GATES.json'),('test_tiny_transport.py','RETAINED-TINY-TRANSPORT-TESTS.json')]:
 t=ast.parse((P/name).read_bytes())
 class Redirect(ast.NodeTransformer):
  count=0
  def visit_Compare(self,n):
   self.generic_visit(n)
   if ast.unparse(n) in ('a.report.parent == HERE','args.report.parent == HERE','root.parent == HERE'):
    n.comparators[0]=ast.Name(id='AUDIT_PARENT',ctx=ast.Load());self.count+=1
   return n
 x=Redirect();t=x.visit(t);assert x.count==(2 if name=='test_tiny_transport.py' else 1)
 env={'__name__':'_independent_retained','__file__':str(P/name),'AUDIT_PARENT':A}
 exec(compile(ast.fix_missing_locations(t),str(P/name),'exec'),env)
 old=sys.argv
 try:
  sys.argv=[str(P/name),'--report',str(A/out)]
  if name=='test_tiny_transport.py':sys.argv+=['--fixture-dir',str(A/'tiny-retained')]
  env['main']()
 finally:sys.argv=old
