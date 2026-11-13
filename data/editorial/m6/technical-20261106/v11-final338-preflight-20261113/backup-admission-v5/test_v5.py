import ast,copy,hashlib,json,unittest
from pathlib import Path
O=Path(__file__).resolve().parent;D=O.parent;R=D.parents[4]
def load(p):
 ns={'__name__':'inactive_test'};exec(compile(p.read_text(),str(p),'exec'),ns);return ns
new=load(O/'next.py');old=load(Path('[historical staging path omitted]'))
pairs=json.loads((D/'CODE_BEFORE_AFTER.json').read_text())
class Tests(unittest.TestCase):
 def test_exact_transitions(self):
  for pair in pairs[:2]:
   path=pair['before']['path'];before=(R/path).read_bytes();after=(R/pair['after']['path']).read_bytes()
   self.assertTrue(new['reader_transition'](path,'M',before,after));self.assertTrue(new['reader_cut'](path,after));self.assertFalse(old['reader_transition'](path,'M',before,after))
 def test_mutated_bytes_denied(self):
  for pair in pairs[:2]:
   path=pair['before']['path'];before=(R/path).read_bytes();after=(R/pair['after']['path']).read_bytes()
   for b,a in ((before+b' ',after),(before,after+b' '),(after,before),(None,after),(before,b'')):
    self.assertFalse(new['reader_transition'](path,'M',b,a))
   self.assertFalse(new['reader_cut'](path,after+b' '))
 def test_statuses_denied(self):
  pair=pairs[0];path=pair['before']['path'];b=(R/path).read_bytes();a=(R/pair['after']['path']).read_bytes()
  for status in ('A','D','R','C','T'):self.assertFalse(new['reader_transition'](path,status,b,a))
 def test_unknown_and_wrapper_denied(self):
  for p in ('scripts/arbitrary.py','../volume-scope-candidate-20261110/receive_volume.py','data/source/history/source.jsonl','仙逆.txt','data/editorial/patches.json'):
   self.assertFalse(new['allowed'](p));self.assertFalse(new['reader_transition'](p,'M',b'x',b'y'))
 def test_wrapper_recovery_candidate_only(self):
  self.assertTrue(new['allowed'](pairs[2]['after']['path']))
  self.assertFalse(new['allowed'](pairs[2]['before']['path']))
 def test_no_guard_function_changes(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a=get(Path('[historical staging path omitted]').read_text());b=get((O/'next.py').read_text())
  self.assertEqual(set(a),set(b))
  for k in a:
   if k not in ('reader_transition','reader_cut'):self.assertEqual(a[k],b[k],k)
 def test_all_prior_constants_and_chain_unchanged(self):
  for k,v in old.items():
   if k.isupper():self.assertEqual(v,new[k],k)
  self.assertEqual(new['BASE'],'782d4ff9fadb3148e8a312bd7b63ba735ff9b1f4');self.assertEqual(new['PREV'],'private-drive-2816c6cdc0e168589e')
 def test_only_exact_existing_paths_added(self):
  self.assertEqual(set(new['FINAL338_TRANSITIONS']),set(old['READER_TRANSITIONS']))
  for path in new['FINAL338_TRANSITIONS']:
   self.assertEqual(new['FINAL338_TRANSITIONS'][path]['before'],old['READER_TRANSITIONS'][path]['after'])
if __name__=='__main__':unittest.main()
