import ast,json,unittest
from pathlib import Path
O=Path(__file__).resolve().parent;D=O.parent;R=D.parents[4]
def load(p):
 d={'__name__':'test_only'};exec(compile(p.read_text(),str(p),'exec'),d);return d
new=load(O/'next.py');old=load(Path('[historical staging path omitted]'));pairs=json.loads((D/'CODE_BEFORE_AFTER.json').read_text())
class Tests(unittest.TestCase):
 def test_all3_exact_transitions_and_cuts(self):
  for p in pairs[:3]:
   path=p['before']['path'];b=(R/path).read_bytes();a=(R/p['after']['path']).read_bytes()
   self.assertTrue(new['allowed'](path));self.assertTrue(new['reader_transition'](path,'M',b,a));self.assertTrue(new['reader_cut'](path,a));self.assertFalse(old['reader_transition'](path,'M',b,a))
 def test_modified_and_reverse_denied(self):
  for p in pairs[:3]:
   path=p['before']['path'];b=(R/path).read_bytes();a=(R/p['after']['path']).read_bytes()
   for x,y in ((b+b' ',a),(b,a+b' '),(a,b),(None,a)):
    self.assertFalse(new['reader_transition'](path,'M',x,y))
   self.assertFalse(new['reader_cut'](path,a+b' '))
 def test_wrong_statuses(self):
  p=pairs[2];path=p['before']['path'];b=(R/path).read_bytes();a=(R/p['after']['path']).read_bytes()
  for status in ('A','D','T','R','C'):self.assertFalse(new['reader_transition'](path,status,b,a))
 def test_prior_constants_unchanged(self):
  for k,v in old.items():
   if k.isupper():self.assertEqual(v,new[k],k)
 def test_source_other_script_and_external_wrapper_denied(self):
  for p in ('data/source/history/anything.jsonl','仙逆.txt','scripts/arbitrary.py','../volume-scope-candidate-20261110/receive_volume.py'):
   self.assertFalse(new['allowed'](p));self.assertFalse(new['reader_transition'](p,'M',b'a',b'b'))
 def test_only_intended_ast_changes(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a=get(Path('[historical staging path omitted]').read_text());b=get((O/'next.py').read_text());self.assertEqual(set(a),set(b))
  self.assertEqual({k for k in a if a[k]!=b[k]},{'reader_transition','reader_cut','allowed','build'})
 def test_build_only_exact_path_set_extension(self):
  oldtext=Path('[historical staging path omitted]').read_text();newtext=(O/'next.py').read_text()
  get=lambda s:next(ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef) and x.name=='build')
  expected=oldtext.replace('elif path in READER_TRANSITIONS:','elif path in READER_TRANSITIONS or path in V09_TRANSITIONS:').replace('(touched & set(READER_TRANSITIONS)) - {CORE}','(touched & (set(READER_TRANSITIONS) | set(V09_TRANSITIONS))) - {CORE}')
  self.assertEqual(get(expected),get(newtext))
if __name__=='__main__':unittest.main()
