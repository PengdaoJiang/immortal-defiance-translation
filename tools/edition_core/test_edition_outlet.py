import unittest,tempfile,json,zipfile,subprocess,sys
from pathlib import Path
import test_system_store as fixtures
from core import Conflict,Pending
from session import Session
from edition_outlet import EditionOutlet
class EditionTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.SystemTests();self.f.setUp();self.e=self.f.e;self.root=Path(self.f.t.name)/'outlet';self.o=EditionOutlet.create(self.root)
 def tearDown(self):self.f.tearDown()
 def install(self,expected=None,failpoint=None):return Session(self.e,True).install_isolated(self.o,expected_edition=expected,failpoint=failpoint)
 def test_complete_isolated_output(self):
  self.e.publish(self.e.prepare(self.f.plan()));d=self.install()
  with self.assertRaises(Pending):self.o.read('UNACCEPTED/master.en.txt')
  plain=self.o.read('UNACCEPTED/master.en.txt',inspect_draft=True);self.assertIn(b'Sigil',plain['bytes']);self.assertIn(b'UNACCEPTED DRAFT',plain['bytes']);self.assertFalse(d['literarily_accepted'])
  self.assertIn(b'Sigil',self.o.read('UNACCEPTED/dictionary/terms.tsv',inspect_draft=True)['bytes']);self.assertIn('UNACCEPTED/source-corrections.json',d['members'])
 def test_foreign_directory_and_stale_install_refused(self):
  with self.assertRaises(Conflict):EditionOutlet.create(self.root)
  d=self.install()
  with self.assertRaises(Conflict):self.install()
  self.assertEqual(self.o.descriptor()['edition_id'],d['edition_id'])
 def test_before_after_failure_and_explicit_recovery(self):
  d=self.install()
  with self.assertRaises(RuntimeError):self.install(d['edition_id'],'before')
  self.assertEqual(self.o.descriptor()['edition_id'],d['edition_id']);self.o.recover()
  with self.assertRaises(RuntimeError):self.install(d['edition_id'],'after')
  self.assertNotEqual(self.o.descriptor()['edition_id'],d['edition_id']);self.assertEqual(self.o.recover()['discarded_uncommitted_stage_bytes'],0)
 def test_budget_refusal_does_not_damage_current(self):
  d=self.install()
  with self.assertRaises(Pending):Session(self.e,True).install_isolated(self.o,expected_edition=d['edition_id'],max_archive_bytes=100)
  self.assertEqual(self.o.descriptor()['edition_id'],d['edition_id']);self.o.recover()
 def test_active_writer_refuses_recovery(self):
  from process_lock import locked
  with locked(self.root/'WRITE.lock'):
   with self.assertRaises(Conflict):self.o.recover()
 def test_subprocess_death_before_and_after_replace(self):
  original=self.install();code="""import sys,os
from pathlib import Path
from core import Core
from session import Session
from edition_outlet import EditionOutlet
e=Core(sys.argv[1],sys.argv[2]);o=EditionOutlet(sys.argv[3]);old=os.replace
mode=sys.argv[5]
def replace(src,dst):
 if Path(dst).name=='CURRENT.edition.zip':
  if mode=='before':os._exit(71)
  old(src,dst);os._exit(72)
 return old(src,dst)
os.replace=replace
Session(e,True).install_isolated(o,expected_edition=sys.argv[4])
"""
  for mode in ('before','after'):
   previous=self.o.descriptor()['edition_id'];r=subprocess.run([sys.executable,'-B','-c',code,str(self.e.root),str(self.e.repo),str(self.root),previous,mode]);self.assertEqual(r.returncode,71 if mode=='before' else 72)
   current=self.o.descriptor()['edition_id'];self.assertEqual(current==previous,mode=='before');self.o.recover()
   with zipfile.ZipFile(self.root/'CURRENT.edition.zip') as z:self.assertIsNone(z.testzip())

 def test_complete_output_includes_actual_changed_source_note_and_dictionary_fixture(self):
  from core import rowsha
  p=self.f.plan();n=p['patches'][0]['after'];n['zh_critical']=['Corrected fixture source'];n['reader_note']='Updated fixture note.';p['source_corrections']={'s1':{'before':'source1','after':'Corrected fixture source'}};p['reviewed'][n['target_segment_id']]=rowsha(n)
  self.e.publish(self.e.prepare(p));d=self.install();data=self.o.read('UNACCEPTED/master.bilingual.jsonl',inspect_draft=True)['bytes'];rows=[json.loads(line) for line in data.splitlines()[1:]];row=next(r for r in rows if r['target_segment_id']==n['target_segment_id']);self.assertEqual(row,n)
  source=json.loads(self.o.read('UNACCEPTED/source-corrections.json',inspect_draft=True)['bytes']);self.assertEqual(source['corrections']['s1']['after'],'Corrected fixture source')
  self.assertIn(b'Sigil',self.o.read('UNACCEPTED/dictionary/terms.tsv',inspect_draft=True)['bytes'])

 def rewrite_archive(self,mutate):
  path=self.root/'CURRENT.edition.zip'
  with zipfile.ZipFile(path) as z:files={name:z.read(name) for name in z.namelist()}
  mutate(files)
  with zipfile.ZipFile(path,'w') as z:
   for name,data in files.items():z.writestr(name,data)
 def test_invalid_kind_and_acceptance_rejected(self):
  self.install()
  for key,value in [('kind','foreign'),('literarily_accepted',True)]:
   original=(self.root/'CURRENT.edition.zip').read_bytes()
   def mutate(files):
    d=json.loads(files['EDITION.json']);d[key]=value;files['EDITION.json']=json.dumps(d).encode()
   self.rewrite_archive(mutate)
   with self.assertRaises(Conflict):self.o.read('UNACCEPTED/master.en.txt',inspect_draft=True)
   (self.root/'CURRENT.edition.zip').write_bytes(original)
 def test_changed_member_with_valid_zip_crc_rejected(self):
  self.install();self.rewrite_archive(lambda files:files.__setitem__('UNACCEPTED/master.en.txt',b'changed with recomputed ZIP CRC'))
  with self.assertRaises(Conflict):self.o.read('UNACCEPTED/master.en.txt',inspect_draft=True)
