import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).with_name('prepare_v09_a_candidate.py'); spec=importlib.util.spec_from_file_location('candidate',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A='data/editorial/m7/reader-notes/v09/adjudication/job-02/disposition.json'
class Tests(unittest.TestCase):
 def mutate(self,change):
  old=m.obj
  def fake(path):
   d=old(path)
   if path==A:change(d)
   return d
  with patch.object(m,'obj',side_effect=fake):m.process_v09([],[])
 def test_positive(self):
  rows=[];holds=[];m.process_v09(rows,holds);segments,placements=m.selection_projection(rows);a=m.obj(A)
  self.assertEqual(segments,a['segments']);self.assertEqual(placements,a['placements']);self.assertEqual(holds,[])
 def test_reject_2079(self):
  def change(a):next(r for r in a['placements'] if r['target_id']=='SU-001297-T0021')['after']['target_id']='SU-002079-T0047'
  with self.assertRaisesRegex(ValueError,'exact A release'):self.mutate(change)
 def test_reject_other_cross_release(self):
  def change(a):next(r for r in a['placements'] if r['target_id']=='SU-001376-T0026')['after']['target_id']='SU-002056-T0030'
  with self.assertRaisesRegex(ValueError,'exact A release'):self.mutate(change)
 def test_reject_shared_release_move(self):
  def change(a):next(r for r in a['placements'] if r['target_id']=='SU-001339-T0024')['after']['target_id']='SU-001339-T0026'
  with self.assertRaisesRegex(ValueError,'exact A release'):self.mutate(change)
 def test_reject_pair_drift(self):
  def change(a):a['segments'][next(iter(a['segments']))]='0'*64
  with self.assertRaisesRegex(ValueError,'full-pair drift'):self.mutate(change)
 def test_shared_body_printed_once(self):
  a=m.obj(A); selected=[r for r in a['placements'] if r['target_id'].startswith('SU-001339')]
  body=m.pipeline._master_external_text(selected[0],{})
  self.assertEqual(body,m.pipeline._master_external_text(selected[1],{}))
  real=m.pipeline.build_expected_master_artifacts; outputs=[]
  def capture(*args,**kwargs):
   result=real(*args,**kwargs);outputs.append(result);return result
  with patch.object(m.pipeline,'build_expected_master_artifacts',side_effect=capture):m.bounded_preview([{'placement':p} for p in selected],{},['SU-001339'])
  txt=outputs[0]['build/master/immortal-defiance.en.txt']
  if isinstance(txt,bytes):txt=txt.decode()
  self.assertEqual(txt.count(body),1)
if __name__=='__main__':unittest.main(verbosity=2)


