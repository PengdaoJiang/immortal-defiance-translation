import sys,types,copy,unittest,json,hashlib,ast
from datetime import datetime,timezone,timedelta
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent
# Execute author's genuine API harness, redirect ONLY its evidence output to review
# directory. Frozen original result is not overwritten. No validator is stubbed.
a=types.ModuleType('actual_harness');a.__file__=str(O/'test_actual.py');sys.modules[a.__name__]=a
src=(O/'test_actual.py').read_text().replace("(D/'UPSTREAM_RESULT.json')","(D/'independent-review/UPSTREAM_RERUN.json')")
exec(compile(src,str(O/'test_actual.py'),'exec'),a.__dict__)
class Independent(unittest.TestCase):
 def test_pins(self):
  b=(O/'FROZEN.json').read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(2106,'15b18acabb0ce3f7e44953aabade137a75428c22fdb3b569793438a19fba1967'))
  for row in json.loads(b)['files']:
   raw=(O/row['path']).read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(row['bytes'],row['sha256']))
 def test_wrong_instant_naive_and_offset(self):
  for rid in a.h.M5_IDS:
   v=a.REPORT['by_id'][rid]['_created_at_datetime']
   for bad in [v+timedelta(seconds=1),v.replace(tzinfo=None),v.astimezone(timezone(timedelta(hours=8)))]:
    r=copy.deepcopy(a.REPORT['by_id'][rid]);r['_created_at_datetime']=bad
    with self.assertRaises(a.Rejected):a.h._same_original_receipt(a.rows[rid],r,a.SUBJECT)
 def test_original_identity_schema(self):
  for rid in a.h.M5_IDS:
   for key,value in [('scope_id','TR-V01'),('stage','M6'),('role','alien')]:
    o=copy.deepcopy(a.rows[rid]);r=copy.deepcopy(a.REPORT['by_id'][rid]);o[key]=r[key]=value
    with self.assertRaises(a.Rejected):a.h._same_original_receipt(o,r,a.SUBJECT)
   o=dict(a.rows[rid],extra='x')
   with self.assertRaises(a.Rejected):a.h._same_original_receipt(o,a.REPORT['by_id'][rid],a.SUBJECT)
 def test_subject_exact_parser_value(self):
  rid=a.h.M5_IDS[0]
  for value in [None,'a'*64,a.SUBJECT[:-1],'0'*64]:
   with self.assertRaises(a.Rejected):a.h._same_original_receipt(a.rows[rid],a.REPORT['by_id'][rid],value)
 def test_no_generic_private_key_stripping(self):
  for rid in a.h.M5_IDS:
   r=copy.deepcopy(a.REPORT['by_id'][rid]);r['_approved_override']=True
   with self.assertRaises(a.Rejected):a.h._same_original_receipt(a.rows[rid],r,a.SUBJECT)
 def test_real_upstream(self):
  a.Tests('test_real_upstream_prepare').test_real_upstream_prepare()
 def test_other_function_and_constants_unchanged(self):
  old=ast.parse((a.R/'scripts/historical_m5.py').read_text());new=ast.parse((O/'historical_m5.py').read_text())
  def extract(t):return {x.name:ast.dump(x) for x in t.body if isinstance(x,ast.FunctionDef)}
  x,y=extract(old),extract(new);self.assertEqual({k for k in x if x[k]!=y[k]},{'prepare'})
  self.assertEqual([ast.dump(x) for x in old.body if isinstance(x,ast.Assign)],[ast.dump(x) for x in new.body if isinstance(x,ast.Assign)])
if __name__=='__main__':
 suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Independent),unittest.defaultTestLoader.loadTestsFromTestCase(a.Tests)])
 result=unittest.TextTestRunner(verbosity=2).run(suite);sys.exit(not result.wasSuccessful())
