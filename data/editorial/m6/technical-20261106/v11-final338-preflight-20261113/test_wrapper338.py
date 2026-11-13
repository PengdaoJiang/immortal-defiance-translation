"""Retention structural fixtures built only from frozen deltas, never target bodies."""
from test_combined338 import Snapshot,O,R
import ast,copy,hashlib,json,re,unittest
w={'__name__':'candidate_only'};exec(compile((O/'receive_volume.py').read_text(),str(O/'receive_volume.py'),'exec'),w)
class Tests(unittest.TestCase):
 def setUp(self):
  self.s=Snapshot();self.a=self.s.doc(w['V11_FINAL338_A_PATH']);self.sel=self.s.doc(w['V11_FINAL338_RETENTION']['path'])
  w['ROLE_PATHS']=['P','C',w['V11_FINAL338_A_PATH']];w['ROLE_INPUT_PATHS']=['P','C','A'];w['VOLUME_ID']='V11';w['COUNTS']={'retained_installed_afters':253};w['UNIT_PATHS']=['translation/en/units/SU-%06d.json'%i for i in range(1604,1785)]
  excerpt='All338 objects are accepted; no additional mandatory change and no new proposal is authored here.'
  carrier=next(x['path'] for x in self.a['outputs'] if x['path'].endswith('/adjudication.md'))
  w['CONTRACT']={'retained_selection':dict(w['V11_FINAL338_RETENTION_SELECTOR']),'superseded_afters':[dict(delta_path=x['delta_path'],change_index=x['change_index'],a_output_path=carrier,excerpt=excerpt) for x in self.sel['overlap']]}
  self.bases=[{'segments':[{'target_segment_id':'SU-%06d-T%04d'%(i,j+1),'source_paragraph_ids':['SU-%06d-P%04d'%(i,j+1)]} for j in range(200)]} for i in range(1604,1785)]
  for row in self.sel['selected_installed_en']:
   d=self.s.doc(row['path']);ds=d if isinstance(d,list) else d['changes']
   for index in row['selected_array_indices']:
    x=ds[index];path,pointer,k=w['retained_address'](x,self.bases);self.bases[w['UNIT_PATHS'].index(path)]['segments'][k]['en']=x['after']
  note=self.sel['notes'][0];self.bases[w['UNIT_PATHS'].index(note['path'])]['segments'][25]['notes']=note['after']
  self.literary=copy.deepcopy(self.bases);self.changes=[]
  for x in self.sel['overlap']:
   k=int(x['pointer'].split('/')[2]);self.literary[w['UNIT_PATHS'].index(x['path'])]['segments'][k]['en']=x['new_after']
   self.changes.append(dict(path=x['path'],pointer=x['pointer'],before_sha256=x['after_sha256'],after_sha256=x['new_after_sha256']))
 def run_check(self):return w['verify_retained_afters'](self.s,R,self.bases,self.literary,self.changes,self.a)
 def test_true253_and17(self):self.assertIn(w['V11_FINAL338_RETENTION']['path'],self.run_check())
 def test_missing_supersession(self):
  w['CONTRACT']['superseded_afters'].pop()
  with self.assertRaises(RuntimeError):self.run_check()
 def test_false_a_excerpt(self):
  w['CONTRACT']['superseded_afters'][0]['excerpt']='nonexistent-author-judgment'
  with self.assertRaises(RuntimeError):self.run_check()
 def test_corrupt_complete_note(self):
  self.literary[1632-1604]['segments'][25]['notes']='shortened'
  with self.assertRaises(RuntimeError):self.run_check()
 def test_corrupt_baseline_after(self):
  x=self.sel['overlap'][0];self.bases[w['UNIT_PATHS'].index(x['path'])]['segments'][int(x['pointer'].split('/')[2])]['en']='bad'
  with self.assertRaises(RuntimeError):self.run_check()
 def test_wrong_successor_hash(self):
  self.changes[0]['after_sha256']='0'*64
  with self.assertRaises(RuntimeError):self.run_check()
 def test_census_zero(self):
  w['COUNTS']['retained_installed_afters']=0
  with self.assertRaises(RuntimeError):self.run_check()
 def test_bad_selector(self):
  w['CONTRACT']['retained_selection']['pointer']='/inputs'
  with self.assertRaises(RuntimeError):self.run_check()
 def test_unrelated_unchanged(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  old=get((R.parent/'volume-scope-candidate-20261110/receive_volume.py').read_text());new=get((O/'receive_volume.py').read_text())
  for k in old:
   if k not in ('prepare','verify_retained_afters'):self.assertEqual(old[k],new[k],k)
if __name__=='__main__':unittest.main()
