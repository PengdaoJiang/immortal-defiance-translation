import unittest,tempfile,json,sys,subprocess,time
from pathlib import Path
import test_system_store as fixtures
from core import Conflict,Pending
from edition_outlet import EditionOutlet
from session import Session
class ManyReadTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.SystemTests();self.f.setUp();self.e=self.f.e;self.root=Path(self.f.t.name)/'edition';self.o=EditionOutlet.create(self.root);self.initial=Session(self.e,True).install_isolated(self.o,expected_edition=None)
 def tearDown(self):self.f.tearDown()
 def test_bundle_identity_and_closed_handle(self):
  names=['UNACCEPTED/master.en.txt','UNACCEPTED/dictionary/terms.tsv'];bundle=self.o.read_many(names,inspect_draft=True);self.assertEqual(bundle['edition_id'],self.initial['edition_id']);self.assertEqual(set(bundle['members']),set(names))
  self.e.publish(self.e.prepare(self.f.plan()));new=Session(self.e,True).install_isolated(self.o,expected_edition=bundle['edition_id']);self.assertNotEqual(new['edition_id'],bundle['edition_id']);self.assertIn(b'Seal',bundle['members'][names[0]])
 def test_empty_duplicate_and_default_request_refused(self):
  with self.assertRaises(Pending):self.o.read_many(['UNACCEPTED/master.en.txt'])
  for names in ([],['UNACCEPTED/master.en.txt']*2):
   with self.assertRaises(Conflict):self.o.read_many(names,inspect_draft=True)
 def test_corrupted_second_member_returns_no_bundle(self):
  import zipfile
  path=self.root/'CURRENT.edition.zip'
  with zipfile.ZipFile(path) as z:files={name:z.read(name) for name in z.namelist()}
  files['UNACCEPTED/dictionary/terms.tsv']=b'corrupted but valid ZIP CRC'
  with zipfile.ZipFile(path,'w') as z:
   for name,data in files.items():z.writestr(name,data)
  with self.assertRaises(Conflict):self.o.read_many(['UNACCEPTED/master.en.txt','UNACCEPTED/dictionary/terms.tsv'],inspect_draft=True)
 def test_child_reader_pins_one_version_and_explicit_retry(self):
  result=concurrent_trial(self.e,self.o,self.f.plan(),Path(self.f.t.name));self.assertTrue(result['reader_pair_was_old']);self.assertTrue(result['new_pair_matches']);self.assertTrue(result['reader_closed_before_retry'])
def concurrent_trial(e,o,plan,root):
 ready=root/'reader-ready';go=root/'reader-go';code="""import sys,time,json,zipfile
from pathlib import Path
from edition_outlet import EditionOutlet
root=Path(sys.argv[1]);old=zipfile.ZipFile.read
first='UNACCEPTED/master.en.txt';second='UNACCEPTED/dictionary/terms.tsv'
def read(self,name,*args,**kwargs):
 data=old(self,name,*args,**kwargs)
 if name==first:
  (root/'reader-ready').write_text('ready');until=time.monotonic()+20
  while not (root/'reader-go').exists():
   if time.monotonic()>until:raise RuntimeError('reader coordination timeout')
   time.sleep(.005)
 return data
zipfile.ZipFile.read=read
b=EditionOutlet(root/'edition').read_many([first,second],inspect_draft=True)
print(json.dumps({'edition_id':b['edition_id'],'old_english':b'Seal' in b['members'][first] and b'Sigil' not in b['members'][first],'old_terms':b'Seal' in b['members'][second] and b'Sigil' not in b['members'][second]}))
"""
 old_id=o.descriptor()['edition_id'];p=subprocess.Popen([sys.executable,'-B','-c',code,str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  until=time.monotonic()+20
  while not ready.exists():
   if p.poll() is not None:raise RuntimeError(p.communicate())
   if time.monotonic()>until:raise RuntimeError('reader did not signal')
   time.sleep(.005)
  e.publish(e.prepare(plan));session=Session(e,True);t=time.perf_counter();blocked=False;reason=None
  try:session.install_isolated(o,expected_edition=old_id)
  except Conflict as ex:
   blocked=True;reason=str(ex);assert 'destination replacement denied (possibly an open reader)' in reason
  attempt_seconds=time.perf_counter()-t
  if blocked:assert o.descriptor()['edition_id']==old_id
  go.write_text('go');stdout,stderr=p.communicate(timeout=20);assert p.returncode==0,stderr;reader=json.loads(stdout)
  assert reader['edition_id']==old_id and reader['old_english'] and reader['old_terms']
  t=time.perf_counter();discard=0
  if blocked:
   discard=o.recover()['discarded_uncommitted_stage_bytes'];session.install_isolated(o,expected_edition=old_id)
  retry_seconds=time.perf_counter()-t
  names=['UNACCEPTED/master.en.txt','UNACCEPTED/dictionary/terms.tsv'];new=o.read_many(names,inspect_draft=True)
  return {'writer_blocked_by_reader':blocked,'blocking_reason':reason,'writer_attempt_seconds':attempt_seconds,'recover_republish_seconds':retry_seconds,'discarded_stage_bytes':discard,'reader_pair_was_old':reader['old_english'] and reader['old_terms'],'new_pair_matches':all(b'Sigil' in new['members'][n] for n in names),'reader_closed_before_retry':p.poll()==0,'new_id_differs':new['edition_id']!=old_id}
 finally:
  if p.poll() is None:p.kill();p.wait()
