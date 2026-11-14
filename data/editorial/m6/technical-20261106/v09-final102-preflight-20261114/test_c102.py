import copy,json,unittest
from pathlib import Path
from observed_c102 import observed_c102,COUNTER,PRODUCER
O=Path(__file__).resolve().parent;R=O.parents[4];raw=(R/'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json').read_text();d=json.loads(raw)
class Tests(unittest.TestCase):
 def test_true(self):self.assertEqual(observed_c102(raw,COUNTER,PRODUCER),(COUNTER,d['producer_root'],d['first_freeze_utc']))
 def test_wrong_role(self):
  self.assertIsNone(observed_c102(raw,PRODUCER,COUNTER));self.assertIsNone(observed_c102(raw,COUNTER,'/root/other'))
 def test_each_field_mutation(self):
  for k in d:
   q=copy.deepcopy(d);q[k]=None;self.assertIsNone(observed_c102(json.dumps(q),COUNTER,PRODUCER),k)
 def test_extra_alias(self):
  q=copy.deepcopy(d);q['counter_reviewer_task_id']=COUNTER;self.assertIsNone(observed_c102(json.dumps(q),COUNTER,PRODUCER))
 def test_duplicate(self):self.assertIsNone(observed_c102(raw.replace('"schema_version": 1','"schema_version": 1,"schema_version": 1',1),COUNTER,PRODUCER))
if __name__=='__main__':unittest.main()
