import sys,importlib.util,copy,json,hashlib,unittest,ast
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;sys.path.insert(0,str(O));import test_candidate as a;import prepare_admission as gen
m=a.m
class Independent(unittest.TestCase):
 def test_all_frozen_identities(self):
  b=(O/'FROZEN.json').read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(1758,'76fe3930177ae50065c9573eaea5f12c8c7a90fe6a97a1fe64f964573cb7201d'))
  for row in json.loads(b)['files']:
   raw=(O/row['path']).read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(row['bytes'],row['sha256']))
 def test_real_admission_collector_reproduces_exact(self):
  doc,obs=gen.prepare(a.R,a.HEAD);self.assertEqual(m.js(doc),(O/'ADMISSION.json').read_bytes());self.assertEqual(obs,json.loads((O/'CUT_VALIDATION.json').read_bytes()));self.assertFalse(obs[a.HEAD]['accepted']);self.assertEqual(set(doc['cuts']),{a.HEAD})
 def test_actual_git_blob_binds_exception(self):
  self.assertEqual(m.git(a.R,'rev-parse',a.HEAD+':'+m.PROJECT_ARCHIVE).decode().strip(),m.ARCHIVE_CAP_EXCEPTION['git_blob'])
 def test_exact_pending_not_selfaccepted(self):
  data={p:m.project_read(a.R,a.HEAD,p) for p in m.PROJECT_PATHS};pk=m.committed_json(a.R,a.HEAD,'data/editorial/translation-work-packages.json')['packages'];gate=m.committed_json(a.R,m.BASE,m.PROJECT_GATE)
  bad=copy.deepcopy(a.CUT);bad['files'][m.PROJECT_SNAPSHOT]['sha256']='0'*64
  with self.assertRaises(ValueError):m.project_state(data.get,bad,pk,gate)
  bad=copy.deepcopy(a.CUT);bad['accepted_run']={'report':'fabricated'}
  with self.assertRaises(ValueError):m.project_state(data.get,bad,pk,gate)
 def test_large_object_path_swaps_and_bad_types(self):
  e=m.ARCHIVE_CAP_EXCEPTION
  for p in ['translation/en/units/SU-000001.json',m.PROJECT_ARCHIVE+'.bak','./'+m.PROJECT_ARCHIVE,'data/editorial/history/M5-full-draft.zip']:
   self.assertFalse(m.object_identity_cap(p,e['bytes'],e['sha256']))
  for size in [True,-1,float(e['bytes']),str(e['bytes']),e['bytes']-1,e['bytes']+1]:self.assertFalse(m.object_identity_cap(e['path'],size,e['sha256']))
 def test_wrong_row_rejected_before_reader(self):
  called=[];r=dict(a.CUT['files'][m.PROJECT_ARCHIVE],sha256='0'*64)
  with self.assertRaises(ValueError):m.project_row(lambda p:called.append(p),r)
  self.assertEqual(called,[])
 def test_object_inventory_and_caps(self):
  ids=m.git(a.R,'rev-list','--objects','--no-object-names',m.BASE+'..'+a.HEAD).splitlines();info=m.git(a.R,'cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)',data=b'\n'.join(ids)+b'\n').decode().splitlines();m.verify_git_object_caps(info);self.assertEqual(len(info),70);self.assertEqual(sum(int(x.split()[2]) for x in info),12898924)
  with self.assertRaises(ValueError):m.verify_git_object_caps(info+['0'*40+' blob '+str(m.MAX_OBJECT+1)])
if __name__=='__main__':
 suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Independent),unittest.defaultTestLoader.loadTestsFromTestCase(a.Tests)]);r=unittest.TextTestRunner(verbosity=2).run(suite);sys.exit(not r.wasSuccessful())
