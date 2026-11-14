import sys,json,hashlib,copy,unittest
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;sys.path.insert(0,str(O));import test_wrapper as a
m=a.m
class Independent(unittest.TestCase):
 def setUp(self):m.configure(copy.deepcopy(a.contract));self.b,self.l,self.p,self.z=a.fixtures()
 def test_frozen_pins(self):
  raw=(O/'FROZEN.json').read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(1647,'9e1e5522b9d9c9583f89dd615c36bb067c4b243cb4835d8ca26dc334328562cd'))
  for row in json.loads(raw)['files']:
   b=(a.R/row['path']).read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(row['bytes'],row['sha256']))
 def test_actual_all_pins_and_note_objects(self):
  s=a.Metadata();self.assertTrue(m.v09_verify_roles(s,a.roots));note=[x for x in a.objects if x['pointer']=='/notes'];self.assertEqual(len(note),7)
  for x in note:
   p=m.V09_UNIT_NOTES[(x['path'],x['pointer'])];self.assertEqual(x['after'],x['before']+'\nM6 factual correction: '+p['attachment']['path']);self.assertEqual(a.digest(x['before'].encode()),p['before_sha256']);self.assertEqual(a.digest(x['after'].encode()),p['after_sha256']);s.verify(p['attachment'])
 def test_independent_real_overlap_partition(self):
  overlaps=[]
  for row in a.sel['fields']:
   x=a.newmap.get((row['path'],row['pointer']))
   if x is not None:self.assertEqual(x['before'],row['after']);self.assertEqual(row['field_kind'],'en');overlaps.append(row)
  self.assertEqual(len(overlaps),5);self.assertEqual(len(a.sel['fields']),389)
 def test_metadata_pin_corruption_all(self):
  class Bad(a.Metadata):
   def read(self,p):return super().read(p)+(b' ' if p==self.bad else b'')
  for path in m.V09_PINS:
   s=Bad();s.bad=path
   with self.assertRaises((AssertionError,RuntimeError)):m.v09_verify_roles(s,a.roots)
 def test_full_unit_anchor_order_drift(self):
  n=next(x for x in self.p if x['field_kind']=='unit_notes');n['source_ids']=list(reversed(n['source_ids']))
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_lifecycle_and_missing_key_conservation(self):
  for key in ['status','source_critical_sha256','extra']:
   b,l,p,z=a.fixtures();l[0][key]='drift'
   with self.assertRaises(RuntimeError):m.census(b,l,p,z)
 def test_wrong_whole_unit_target(self):
  n=next(x for x in self.p if x['field_kind']=='unit_notes');n['target']=n['source_unit_id']+'-T0001'
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_plan_duplicate(self):
  self.p.append(copy.deepcopy(self.p[0]))
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_wrong_A_supersession_excerpt(self):
  m.CONTRACT['superseded_afters'][0]['excerpt']='invented old-index author judgment'
  with self.assertRaises(RuntimeError):m.v09_retained(a.Metadata(),a.R,self.b,self.l,self.p,a.roots[2])
 def test_actual_contract_fragment(self):
  f=json.loads((O/'CONTRACT_FRAGMENT.json').read_bytes());self.assertEqual(f['superseded_afters'],a.contract['superseded_afters']);self.assertEqual(f['retained_selection'],m.V09_SELECTOR)
if __name__=='__main__':unittest.main(verbosity=2)
