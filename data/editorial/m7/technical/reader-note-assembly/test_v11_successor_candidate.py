import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).with_name('prepare_v11_successor_candidate.py'); spec=importlib.util.spec_from_file_location('candidate',p); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
P='translation/en/units/SU-001761.json'
class Tests(unittest.TestCase):
 def test_positive_current_binding(self):
  rows=[];holds=[];m.process_v11(rows,holds);segments,placements=m.selection_projection(rows)
  self.assertEqual((len(segments),len(placements),holds),(232,6,[]))
  selected=[r for r in rows if r['placement']['target_id'].startswith('SU-001761')]
  self.assertTrue(selected)
  oldraw,old=m.special_baseline(P); now=m.obj(P)
  old['segments'][48]['en']=now['segments'][48]['en'];self.assertEqual(old,now)
  for r in selected:self.assertEqual(r['placement']['source']['sha256'],m.digest(m.read(P)))
 def mutation(self,change,permit_hash=False):
  original=m.read; d=m.obj(P);change(d);raw=json.dumps(d,ensure_ascii=False).encode()
  def fake(path):return raw if path==P else original(path)
  with patch.object(m,'read',side_effect=fake):
   if permit_hash:
    with patch.dict(m.ACCEPTED_SUCCESSOR_FILES,{P:m.digest(raw)}):m.process_v11([],[])
   else:m.process_v11([],[])
 def test_reject_unapproved_successor(self):
  with self.assertRaisesRegex(ValueError,'unit-file pin drift'):
   self.mutation(lambda d:d['segments'][48].update(en='unapproved'))
 def test_reject_note_change_even_if_hash_allowlisted(self):
  with self.assertRaisesRegex(ValueError,'beyond adjudicated en'):
   self.mutation(lambda d:d['segments'][48].update(notes='unexpected'),True)
 def test_reject_other_en_even_if_hash_allowlisted(self):
  with self.assertRaisesRegex(ValueError,'beyond adjudicated en'):
   self.mutation(lambda d:d['segments'][0].update(en='unexpected'),True)
 def test_reject_wrong_baseline(self):
  original=m.special_baseline
  def fake(path):
   raw,d=original(path)
   return (raw+b' ',d) if path==P else (raw,d)
  with patch.object(m,'special_baseline',side_effect=fake),self.assertRaisesRegex(ValueError,'baseline differs'):
   m.process_v11([],[])
if __name__=='__main__':unittest.main(verbosity=2)
