import ast,hashlib,json,re,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[5]
old=Path('[historical staging path omitted]').read_text();new=(HERE/'next.py').read_text();identity=json.loads((HERE/'BASE_IDENTITY.json').read_text())
def nodes(s):return ast.parse(s).body
ns={'hashlib':hashlib,'re':re}
selected=[x for x in nodes(new) if isinstance(x,ast.Assign) or isinstance(x,ast.FunctionDef) and x.name in {'require','sha','reader_transition','reader_cut','allowed','verify_reviewed_script','verify_reviewed_script_cut'}]
exec(compile(ast.Module(body=selected,type_ignores=[]),'isolated-predicates','exec'),ns)
class Tests(unittest.TestCase):
 def test_exact_two(self):
  self.assertEqual(set(ns['READER_TRANSITIONS']),{'scripts/pipeline_governance.py','scripts/optimized_translation/combined_adjudication.py'})
  for p in ns['READER_TRANSITIONS']:
   b=(REPO/p).read_bytes();a=(HERE.parent/'producer-v2'/Path(p).name).read_bytes()
   self.assertTrue(ns['reader_transition'](p,'M',b,a));self.assertTrue(ns['reader_cut'](p,a));self.assertTrue(ns['allowed'](p))
 def test_mutations(self):
  for p in ns['READER_TRANSITIONS']:
   b=(REPO/p).read_bytes();a=(HERE.parent/'producer-v2'/Path(p).name).read_bytes()
   for status,x,y in [('A',None,a),('D',b,a),('M',b+b' ',a),('M',b,a+b' '),('M',a,b),('M',b,b)]:
    with self.subTest(p=p,status=status):self.assertFalse(ns['reader_transition'](p,status,x,y))
   self.assertFalse(ns['reader_cut'](p,a+b' '))
 def test_wrong_path(self):
  for p in ['scripts/evil.py','scripts/pipeline_governance.py/../evil.py','scripts/optimized_translation/combined_adjudication.py.bak']:
   self.assertFalse(ns['allowed'](p));self.assertFalse(ns['reader_transition'](p,'M',b'a',b'b'))
 def test_old_constants_and_anchors(self):
  olda={x.targets[0].id:ast.dump(x.value) for x in nodes(old) if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)}
  newa={x.targets[0].id:ast.dump(x.value) for x in nodes(new) if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)}
  for k,v in olda.items():self.assertEqual(v,newa[k],k)
  self.assertEqual(ns['BASE'],'737f879a8eca33744e40982b61faefff2ea09e67')
  self.assertEqual(ns['PREV'],'private-drive-05868d8afe7ee585ec')
  self.assertEqual(ns['PREVSHA'],'103b62410d660513aa2d372acbbffdc35a1b075adc12a44f4c310239b2bb56f5')
 def test_original_other_functions(self):
  a={x.name:ast.dump(x) for x in nodes(old) if isinstance(x,ast.FunctionDef)};b={x.name:ast.dump(x) for x in nodes(new) if isinstance(x,ast.FunctionDef)}
  for k,v in a.items():
   if k not in {'allowed','build'}:self.assertEqual(v,b[k],k)
 def test_all_other_build_checks_preserved(self):
  def calls(s):return [ast.dump(x) for x in ast.walk(next(x for x in nodes(s) if isinstance(x,ast.FunctionDef) and x.name=='build')) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='require']
  a=calls(old);b=calls(new)
  exempt=['only independently reviewed exact V10 array reader transition','exact reviewed reader must remain at checkpoint cut']
  for c in a:
   if not any(e in c for e in exempt):self.assertIn(c,b)
 def test_original_identity(self):self.assertEqual(hashlib.sha256(old.encode()).hexdigest(),identity['sha256'])
 def test_synthetic_predicate_pins(self):
  saved=ns['READER_TRANSITIONS'];ns['READER_TRANSITIONS']={'toy':{'before':{'bytes':1,'sha256':hashlib.sha256(b'a').hexdigest()},'after':{'bytes':1,'sha256':hashlib.sha256(b'b').hexdigest()}}}
  try:
   self.assertTrue(ns['reader_transition']('toy','M',b'a',b'b'));self.assertFalse(ns['reader_transition']('toy','M',b'c',b'b'));self.assertFalse(ns['reader_transition']('toy','M',b'a',b'c'))
  finally:ns['READER_TRANSITIONS']=saved
if __name__=='__main__':unittest.main()
