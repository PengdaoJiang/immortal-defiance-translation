"""Independent pure backup admission checks; does not import or call builder."""
import ast,hashlib,json,pathlib,re,unittest
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[5]
tree=ast.parse((HERE/'next.py').read_bytes());ns={'hashlib':hashlib,'re':re}
for n in tree.body:
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'CORE','EXACT','REVIEWED_SCRIPTS'} for t in n.targets) or isinstance(n,ast.FunctionDef) and n.name in {'sha','require','allowed','verify_reviewed_script','verify_reviewed_script_cut'}:
  exec(compile(ast.Module(body=[n],type_ignores=[]),'<pure-review>','exec'),ns)
class Tests(unittest.TestCase):
 def test_exact_six_independently_reviewed_and_installed_identities(self):
  names={'novel_pipeline.py','m6_final_reuse.py','reuse_kernel.py','capture_archive.py','status_relations.py','historical_m5.py'}
  self.assertEqual(set(ns['REVIEWED_SCRIPTS']),{'scripts/'+n for n in names})
  frozen=json.loads((HERE.parent/'candidate-v2/FROZEN_V2.json').read_bytes())['files']
  for p,rule in ns['REVIEWED_SCRIPTS'].items():
   self.assertEqual(rule['after'],frozen[pathlib.Path(p).name]);raw=(ROOT/p).read_bytes()
   ns['verify_reviewed_script_cut'](p,raw)
 def test_no_intermediate_revert_or_mode_only_helper_modification(self):
  for p,rule in ns['REVIEWED_SCRIPTS'].items():
   after=(HERE.parent/'candidate-v2'/pathlib.Path(p).name).read_bytes()
   # A second M is impossible: helpers have no predecessor, pipeline requires
   # its old digest, not already-reviewed bytes. Includes mode-only M changes.
   with self.assertRaises(ValueError):ns['verify_reviewed_script'](p,'M',after,after)
   for status in ('D','R100','C100','T','U'):
    with self.assertRaises(ValueError):ns['verify_reviewed_script'](p,status,None,after)
 def test_alias_and_similar_paths_cannot_enter_script_allowlist(self):
  for p in ('./scripts/m6_final_reuse.py','scripts/M6_final_reuse.py','scripts/m6_final_reuse.py.bak','scripts\\m6_final_reuse.py','scripts/m6_final_reuse.py/','scripts/./m6_final_reuse.py','scripts/new_helper.py'):
   self.assertFalse(ns['allowed'](p))
 def test_build_commit_checks_precede_object_pack_and_output(self):
  build=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='build')
  positions={name:min(n.lineno for n in ast.walk(build) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id==name) for name in ('verify_reviewed_script','verify_reviewed_script_cut')}
  tmp=min(n.lineno for n in ast.walk(build) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='TemporaryDirectory')
  self.assertLess(positions['verify_reviewed_script'],positions['verify_reviewed_script_cut']);self.assertLess(positions['verify_reviewed_script_cut'],tmp)
if __name__=='__main__':unittest.main(verbosity=2)
