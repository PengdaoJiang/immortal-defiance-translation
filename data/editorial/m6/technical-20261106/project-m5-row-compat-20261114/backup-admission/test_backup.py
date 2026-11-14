import ast,importlib.util,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent; R=next(p for p in D.parents if (p/'scripts/historical_m5.py').exists())
spec=importlib.util.spec_from_file_location('backup_candidate',D/'next.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_exact_transition(self):
  m.verify_reviewed_script('scripts/historical_m5.py','M',(R/'scripts/historical_m5.py').read_bytes(),(D.parent/'historical_m5.py').read_bytes())
  m.verify_reviewed_script_cut('scripts/historical_m5.py',(D.parent/'historical_m5.py').read_bytes())
 def test_mutations(self):
  old=(R/'scripts/historical_m5.py').read_bytes();new=(D.parent/'historical_m5.py').read_bytes()
  for a,b in [(old+b' ',new),(old,new+b' '),(new,old)]:
   with self.assertRaises(ValueError):m.verify_reviewed_script('scripts/historical_m5.py','M',a,b)
  with self.assertRaises(ValueError):m.verify_reviewed_script_cut('scripts/historical_m5.py',new+b' ')
 def test_other_path_and_status(self):
  old=(R/'scripts/historical_m5.py').read_bytes();new=(D.parent/'historical_m5.py').read_bytes()
  for path,status in [('scripts/other.py','M'),('scripts/historical_m5.py','A'),('scripts/historical_m5.py','D')]:
   with self.assertRaises(ValueError):m.verify_reviewed_script(path,status,old,new)
 def test_other_code_ast_identical(self):
  a=ast.parse(Path('[historical staging path omitted]').read_text());b=ast.parse((D/'next.py').read_text())
  ignored={'verify_reviewed_script','verify_reviewed_script_cut'}
  def nodes(t):return [ast.dump(n) for n in t.body if not (isinstance(n,ast.FunctionDef) and n.name in ignored) and not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='M5_ROW_TRANSITION' for x in n.targets))]
  self.assertEqual(nodes(a),nodes(b))
 def test_original_add_and_cut_preserved(self):
  old=(R/'scripts/historical_m5.py').read_bytes()
  m.verify_reviewed_script('scripts/historical_m5.py','A',None,old)
  m.verify_reviewed_script_cut('scripts/historical_m5.py',old)
if __name__=='__main__':unittest.main(verbosity=2)
