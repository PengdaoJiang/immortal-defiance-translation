"""Pure admission predicates/AST invariants only; no backup build or Git writes."""
import ast,copy,hashlib,json,pathlib,re,subprocess,unittest
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[5]
identity=json.loads((HERE/'BASE_IDENTITY.json').read_bytes())
base=pathlib.Path(identity['base_path']).read_bytes()
assert hashlib.sha256(base).hexdigest()==identity['base_sha256'],'backup base changed; inspect instead of guessing'
old=ast.parse(base);new=ast.parse((HERE/'next.py').read_bytes())
ns={'hashlib':hashlib,'re':re}
names={'require','sha','allowed','verify_reviewed_script','verify_reviewed_script_cut'}
for node in new.body:
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'EXACT','CORE','REVIEWED_SCRIPTS'} for t in node.targets):
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<literal-admission-config>','exec'),ns)
 if isinstance(node,ast.FunctionDef) and node.name in names:
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<pure-admission-only>','exec'),ns)
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.after={p:(HERE.parent/'candidate-v2'/pathlib.Path(p).name).read_bytes() for p in ns['REVIEWED_SCRIPTS']}
  cls.before=subprocess.check_output(['git','-C',str(ROOT),'show',identity['pipeline_before_source_commit']+':scripts/novel_pipeline.py'])
 def test_six_exact_positive(self):
  for path,data in self.after.items():
   status='M' if path=='scripts/novel_pipeline.py' else 'A'
   ns['verify_reviewed_script'](path,status,self.before if status=='M' else None,data)
   ns['verify_reviewed_script_cut'](path,data);self.assertTrue(ns['allowed'](path))
 def test_wrong_byte_and_size_reject_every_script(self):
  for path,data in self.after.items():
   status='M' if path=='scripts/novel_pipeline.py' else 'A';before=self.before if status=='M' else None
   for changed in (data+b' ',bytes([data[0]^1])+data[1:]):
    with self.assertRaises(ValueError):ns['verify_reviewed_script'](path,status,before,changed)
    with self.assertRaises(ValueError):ns['verify_reviewed_script_cut'](path,changed)
 def test_helper_replacement_or_second_modification_reject(self):
  path='scripts/reuse_kernel.py';data=self.after[path]
  with self.assertRaises(ValueError):ns['verify_reviewed_script'](path,'M',data,data)
  with self.assertRaises(ValueError):ns['verify_reviewed_script'](path,'A',b'existing',data)
 def test_pipeline_wrong_predecessor_or_status(self):
  p='scripts/novel_pipeline.py';data=self.after[p]
  for status,before in [('A',None),('D',self.before),('M',self.before+b' '),('M',data)]:
   with self.assertRaises(ValueError):ns['verify_reviewed_script'](p,status,before,data)
 def test_no_broad_scripts_permission(self):
  for p in ['scripts/arbitrary.py','scripts/optimized_translation/scoped_source.py','scripts/../reuse_kernel.py','scripts//reuse_kernel.py','scripts/reuse_kernel.py/extra']:
   self.assertFalse(ns['allowed'](p))
   with self.assertRaises(ValueError):ns['verify_reviewed_script'](p,'A',None,b'x')
 def test_all_existing_constants_unchanged(self):
  def constants(tree):return {ast.unparse(n.targets[0]):ast.dump(n.value) for n in tree.body if isinstance(n,ast.Assign)}
  a,b=constants(old),constants(new)
  self.assertEqual(a,{k:b[k] for k in a});self.assertEqual(set(b)-set(a),{'REVIEWED_SCRIPTS'})
 def test_unrelated_functions_unchanged(self):
  a={n.name:ast.dump(n) for n in old.body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in new.body if isinstance(n,ast.FunctionDef)}
  self.assertEqual({k for k in a if a[k]!=b[k]},{'allowed','build'})
  self.assertEqual(set(b)-set(a),{'verify_reviewed_script','verify_reviewed_script_cut'})
 def test_build_only_added_transition_and_cut_checks(self):
  a=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='build')
  b=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='build')
  class RemoveAdditions(ast.NodeTransformer):
   def visit_If(self,node):
    if ast.unparse(node.test)=='path in REVIEWED_SCRIPTS':return None
    return self.generic_visit(node)
   def visit_For(self,node):
    if ast.unparse(node.iter)=='sorted(touched & set(REVIEWED_SCRIPTS))':return None
    return self.generic_visit(node)
  self.assertEqual(ast.dump(a),ast.dump(RemoveAdditions().visit(copy.deepcopy(b))))
if __name__=='__main__':unittest.main(verbosity=2)
