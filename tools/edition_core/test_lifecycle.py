import unittest,subprocess,sys,json
import test_system_store as fixtures
from core import Conflict
class LifecycleTests(unittest.TestCase):
 def setUp(self):self.f=fixtures.SystemTests();self.f.setUp()
 def tearDown(self):self.f.tearDown()
 def test_active_prepare_prevents_gc(self):
  p=self.f.e.prepare(self.f.plan())
  try:
   with self.assertRaises(Conflict):self.f.e.collect_abandoned()
  finally:self.f.e.discard(p)
  result=self.f.e.collect_abandoned();self.assertGreater(result['removed_file_payload_bytes'],0)
  self.assertEqual(self.f.e._test_current_views()[0],0)
 def test_gc_keeps_current(self):
  p=self.f.e.prepare(self.f.plan());self.f.e.publish(p);self.f.e.collect_abandoned()
  self.assertEqual(self.f.e._test_current_views(True)[0],1)
 def test_active_os_lock_not_removed(self):
  with self.f.e.lock():
   with self.assertRaises(Conflict):self.f.e._test_current_views()
   self.assertTrue((self.f.e.root/'LOCK.v2').exists())
 def test_process_exit_releases_lock(self):
  code="import os,sys;from core import Core as SystemStore;e=SystemStore(sys.argv[1],sys.argv[2]);ctx=e.lock();ctx.__enter__();os._exit(42)"
  r=subprocess.run([sys.executable,'-B','-c',code,str(self.f.e.root),str(self.f.e.repo)])
  self.assertEqual(r.returncode,42);self.assertEqual(self.f.e._test_current_views()[0],0)
 def test_legacy_protocol_rejected(self):
  (self.f.e.root/'LOCK').write_text('unknown owner')
  with self.assertRaises(Conflict):self.f.e._test_current_views()
