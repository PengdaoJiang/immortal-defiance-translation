"""Bounded positive and rejection checks; writes no formal files."""
import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).with_name('prepare_v13_candidate.py')
spec=importlib.util.spec_from_file_location('candidate',p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class CandidateTests(unittest.TestCase):
 def test_positive(self):
  before=m.digest(m.read('data/editorial/m7/reader-notes.json')); rows=[]; holds=[]
  m.process_v13(rows,holds); segments,placements=m.selection_projection(rows)
  self.assertEqual((len(segments),len(placements),holds),(0,235,[]))
  self.assertTrue(all(r['recommended_outlet']=='placements; V13 A' for r in rows))
  self.assertEqual(before,m.digest(m.read('data/editorial/m7/reader-notes.json')))
 def test_lock_drift(self):
  with patch.object(m,'V13_A_LOCK_SHA','0'*64),self.assertRaisesRegex(ValueError,'lock identity'):
   m.process_v13([],[])
 def test_reject_changed_array(self):
  orig=m.obj
  def changed(path):
   x=orig(path)
   if path.endswith('v13/adjudication/job-01/disposition.json'): x['assembly']['append_placements'][0]['position']='chapter-end'
   return x
  with patch.object(m,'obj',side_effect=changed),self.assertRaisesRegex(ValueError,'expanded A array'):
   m.process_v13([],[])
 def test_reject_open_A(self):
  orig=m.obj
  def changed(path):
   x=orig(path)
   if path.endswith('v13/adjudication/job-01/disposition.json'): x['holds']=['unresolved']
   return x
  with patch.object(m,'obj',side_effect=changed),self.assertRaisesRegex(ValueError,'unresolved/status'):
   m.process_v13([],[])
 def test_embedded_drift(self):
  orig=m.obj
  def changed(path):
   x=orig(path)
   if path.endswith('v13/adjudication/job-01/disposition.json'): x['embedded']['full_en_bytes'][0]+=1
   return x
  with patch.object(m,'obj',side_effect=changed),self.assertRaisesRegex(ValueError,'embedded string'):
   m.process_v13([],[])
if __name__=='__main__': unittest.main(verbosity=2)
