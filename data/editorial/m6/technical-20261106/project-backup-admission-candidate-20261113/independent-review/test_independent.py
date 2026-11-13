import sys,json,copy,hashlib,tempfile,unittest,ast
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;sys.path.insert(0,str(O));import test_project as a
n=a.n
class Independent(unittest.TestCase):
 def fixture(self,phase='frozen'):
  t=a.Tests('test_notstarted');t.setUp()
  if phase=='frozen':t.frozen()
  if phase=='accepted':t.accepted()
  return t
 def test_pins(self):
  for f,size,h in [('FROZEN.json',1237,'68fb4156ff55fa914f2a152e05fbb569aacf2688892371a2cc36e77e7a5cda90'),('next.py',31337,'5eab7df90dc7669b3533242727791ea6ad1ad2fc3b59955d548dd952000f6056')]:
   b=(O/f).read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(size,h))
 def test_pending_not_acceptance(self):
  t=self.fixture();self.assertFalse(t.run_state()['accepted']);t.cut['accepted_run']={'forged':True}
  with self.assertRaises(ValueError):t.run_state()
 def test_manifest_member_swap(self):
  t=self.fixture();t.snap['files'][0]['path']='data/editorial/other.json';t.update()
  with self.assertRaises(ValueError):t.run_state()
 def test_wrong_inreview_subject(self):
  t=self.fixture();t.approval.update(status='in-review',source_critical_sha256='C'*64,translation_snapshot_sha256=t.snap['translation_snapshot_sha256']);t.update()
  with self.assertRaises(ValueError):t.run_state()
 def test_pinned_report_missing_or_false(self):
  for kind in ('missing','false'):
   t=self.fixture('accepted');r=t.cut['accepted_run']['report']
   if kind=='missing':del t.data[r['path']]
   else:
    report=json.loads(t.data[r['path']]);report['upstream_m5']['state']='pending';t.cut['accepted_run']['report']=t.row(r['path'],n['js'](report))
   with self.assertRaises(ValueError):t.run_state()
 def test_duplicate_receipt_identity(self):
  t=self.fixture('accepted');r=t.cut['accepted_run']['receipt_registry'];lines=t.data[r['path']].decode().splitlines();lines.append(lines[1]);t.cut['accepted_run']['receipt_registry']=t.row(r['path'],('\n'.join(lines)+'\n').encode())
  with self.assertRaises(ValueError):t.run_state()
 def test_wrong_role_link(self):
  t=self.fixture('accepted');r=t.cut['accepted_run']['receipt_registry'];raw=t.data[r['path']].replace(b'counter-reviewer',b'producer');t.cut['accepted_run']['receipt_registry']=t.row(r['path'],raw)
  with self.assertRaises(ValueError):t.run_state()
 def test_unpinned_changed_accepted_report(self):
  t=self.fixture('accepted');r=t.cut['accepted_run']['report'];t.data[r['path']]+=b' '
  with self.assertRaises(ValueError):t.run_state()
 def test_latest_anchors_required(self):
  base={'format':'reviewed-project-backup-admission/v1','base':n['BASE'],'previous_drive_id':n['PREV'],'previous_zip_sha256':n['PREVSHA'],'head':'a'*40,'cuts':{'a'*40:{}}}
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'synthetic-admission.json'
   for key in ('base','previous_drive_id','previous_zip_sha256'):
    d=copy.deepcopy(base);d[key]='stale';b=n['js'](d);p.write_bytes(b)
    with self.assertRaises(ValueError):n['load_project_admission'](p,n['sha'](b))
   b=n['js'](base);p.write_bytes(b)
   with self.assertRaises(ValueError):n['load_project_admission'](p,'0'*64)
 def test_no_extra_path_scope(self):
  for p in ['data/editorial/history/other.zip','data/editorial/delivery-gate.json.bak','translation/en/metadata.json','data/editorial/translation-issues.tsv','./data/editorial/delivery-gate.json']:
   self.assertFalse(n['allowed'](p))
 def test_overcap_fails_before_read(self):
  calls=[]
  with self.assertRaises(ValueError):n['project_row'](lambda p:calls.append(p),{'path':n['PROJECT_ARCHIVE'],'bytes':n['MAX_OBJECT']+1,'sha256':'a'*64})
  self.assertEqual(calls,[])
if __name__=='__main__':unittest.main(verbosity=2)
