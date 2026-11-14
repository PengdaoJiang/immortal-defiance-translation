import copy,json,unittest
from pathlib import Path
from observed_p102 import observed_p102,PRODUCER
O=Path(__file__).resolve().parent;R=O.parents[4];raw=(R/'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json').read_text();p=json.loads(raw)
class Tests(unittest.TestCase):
 def test_actual(self):self.assertEqual(observed_p102(raw,PRODUCER),(p['first_freeze_utc'],p['current_installed_subject_sha256'],p['candidate_subject_sha256']))
 def test_order_whitespace(self):self.assertEqual(observed_p102(json.dumps(p,sort_keys=True),PRODUCER),observed_p102(raw,PRODUCER))
 def test_wrong_role(self):self.assertIsNone(observed_p102(raw,'/root/other'))
 def test_each_root_field_mutation(self):
  for key in p:
   q=copy.deepcopy(p);q[key]=None
   self.assertIsNone(observed_p102(json.dumps(q),PRODUCER),key)
 def test_fake_confirmation(self):
  q=copy.deepcopy(p);q['author_confirmation']={'actual_approved':True};self.assertIsNone(observed_p102(json.dumps(q),PRODUCER))
 def test_duplicates(self):self.assertIsNone(observed_p102(raw.replace('"schema_version": 1','"schema_version": 1,"schema_version": 1',1),PRODUCER))
 def test_nan(self):self.assertIsNone(observed_p102(raw.replace('"schema_version": 1','"schema_version": NaN',1),PRODUCER))
if __name__=='__main__':unittest.main()
