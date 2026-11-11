"""Independent tiny fixtures. No production build; reuses author fixture setup only."""
import importlib.util, json, os, tempfile, unittest, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('author_tests',HERE.parent/'disaster-backup-recovery-20261111/test_candidate.py')
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);m=a.m
tempfile.tempdir=str(HERE)
class Additional(a.CandidateTests):
 def test_symlink_rejected(self):
  os.symlink('fixture.txt',self.r/'data/editorial/m6/link');self.commit()
  with self.assertRaisesRegex(ValueError,'nonregular'):self.run_build()
 def test_previous_member_corruption_rejected(self):
  with zipfile.ZipFile(self.prev) as z: contents={n:z.read(n) for n in z.namelist()}
  contents['README.txt']=b'tampered'
  with zipfile.ZipFile(self.prev,'w') as z:
   for n,b in contents.items():z.writestr(n,b)
  m.PREVSHA=m.sha(self.prev.read_bytes())
  with self.assertRaisesRegex(ValueError,'member SHA'):self.run_build()
 def test_existing_output_preserved(self):
  out=self.root/'out.zip';out.write_bytes(b'keep')
  with self.assertRaisesRegex(ValueError,'already exists'):self.run_build()
  self.assertEqual(out.read_bytes(),b'keep')
 def test_m7_gate_rejected(self):
  self.write('data/editorial/delivery-gate.json','{"editorial_decisions":{"bilingual_edit_approved":false,"local_master_accepted":true}}');self.commit()
  with self.assertRaisesRegex(ValueError,'PROJECT/M7'):self.run_build()
 def test_prior_base_not_ancestor_rejected(self):
  m.git(self.r,'checkout','--orphan','unrelated');self.commit()
  with self.assertRaises(Exception):self.run_build()
 def test_complete_hash_closure(self):
  result=self.run_build();raw=(self.root/'out.zip').read_bytes()
  self.assertEqual(m.sha(raw),result['current']['sha256'])
  with zipfile.ZipFile(self.root/'out.zip') as z:
   for f in result['current']['members']:
    self.assertEqual(m.sha(z.read(f['path'])),f['sha256']);self.assertEqual(len(z.read(f['path'])),f['bytes'])
   cp=json.loads(z.read('CHECKPOINT.json'))
   for f in cp['files']:self.assertEqual(m.sha(z.read(f['path'])),f['sha256'])
   self.assertEqual(cp['previous_drive_id'],m.PREV);self.assertEqual(cp['previous_zip_sha256'],m.PREVSHA)
   self.assertIsNone(result['current']['drive_id'])
   self.assertEqual(cp['git_prerequisite'],m.BASE)
if __name__=='__main__':
 names=[n for n in Additional.__dict__ if n.startswith('test_')]
 result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Additional(n) for n in names))
 raise SystemExit(not result.wasSuccessful())
