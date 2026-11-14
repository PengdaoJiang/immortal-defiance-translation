import importlib.util,unittest
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).with_name('prepare_v06_v08_a_candidate.py');spec=importlib.util.spec_from_file_location('candidate',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A='data/editorial/m7/reader-notes/v06-v08/adjudication/job-01/disposition.json'
class Tests(unittest.TestCase):
 def mutate(self,change):
  old=m.obj
  def fake(path):
   d=old(path)
   if path==A:change(d)
   return d
  with patch.object(m,'obj',side_effect=fake):m.process_v06_v08([],[])
 def test_exact_table(self):
  rows=[];holds=[];m.process_v06_v08(rows,holds);segments,placements=m.selection_projection(rows)
  self.assertEqual(segments,{})
  self.assertEqual(placements,m.obj(A)['placements']);self.assertEqual(holds,[])
  self.assertEqual(sum(p.get('origin_marker') is False for p in placements),9)
  self.assertEqual(sum('original' in p for p in placements),26)
 def test_reject_legacy_union(self):
  with self.assertRaisesRegex(ValueError,'full table drift'):self.mutate(lambda a:a['placements'].append(a['placements'][0]))
 def test_reject_markers(self):
  def change(a):next(p for p in a['placements'] if p.get('origin_marker') is False)['origin_marker']=True
  with self.assertRaisesRegex(ValueError,'full table drift'):self.mutate(change)
 def test_reject_original_loss(self):
  def change(a):next(p for p in a['placements'] if 'original' in p).pop('original')
  with self.assertRaisesRegex(ValueError,'full table drift'):self.mutate(change)
 def test_reject_part_order(self):
  def change(a):next(p for p in a['placements'] if len(p.get('parts',[]))>1)['parts'].reverse()
  with self.assertRaisesRegex(ValueError,'full table drift'):self.mutate(change)
 def test_reject_holds(self):
  with self.assertRaisesRegex(ValueError,'status/hold'):self.mutate(lambda a:a['literary_holds'].append('unresolved'))
if __name__=='__main__':unittest.main(verbosity=2)
