import unittest,json
import test_system_store as fixtures
from core import Core as BudgetStore,SpaceBudgetExceeded
from core import Conflict
class BudgetTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.SystemTests();self.f.setUp();self.e=BudgetStore(self.f.e.root,self.f.e.repo)
 def tearDown(self):self.f.tearDown()
 def test_budget_reject_keeps_old(self):
  self.e.set_budget(self.e.payload()+65536+128)
  with self.assertRaises(SpaceBudgetExceeded):self.e.prepare(self.f.plan())
  self.assertEqual(self.e._test_current_views()[0],0);self.e.collect_abandoned()
 def test_lossless_and_reusable(self):
  self.e.set_budget(1000000);p=self.e.prepare(self.f.plan());expected=self.e.plain(list(self.e.snapshot()[3].values()),{'SU-000001':'V01'})
  self.e.publish(p);self.assertIn(b'Sigil',self.e._test_current_views(True)[3])
 def test_active_budget_change_refused(self):
  p=self.e.prepare(self.f.plan())
  try:
   with self.assertRaises(Conflict):self.e.set_budget(1000000)
  finally:self.e.discard(p)
 def test_corrupted_reuse_refused(self):
  name=self.e._put('terms',b'abc');(self.e.root/name).write_bytes(b'bad')
  with self.assertRaises(Conflict):self.e._put('terms',b'abc')

 def test_two_processes_cannot_overcommit(self):
  import subprocess,sys
  self.e.set_budget(self.e.payload()+65536+90000)
  code="from core import Core as BudgetStore;from core import Conflict;import sys;e=BudgetStore(sys.argv[1],sys.argv[2]);\ntry:e._write(sys.argv[3],b'x'*60000);print('written')\nexcept Conflict:print('refused')"
  ps=[subprocess.Popen([sys.executable,'-B','-c',code,str(self.e.root),str(self.e.repo),'object-race'+str(i)],stdout=subprocess.PIPE,text=True) for i in range(2)]
  outputs=[p.communicate(timeout=15)[0].strip() for p in ps]
  self.assertEqual(outputs.count('written'),1);self.assertEqual(outputs.count('refused'),1)
  self.assertLess(self.e.payload(),json.loads((self.e.root/'BUDGET.json').read_text())['max_file_payload_bytes'])

 def test_unbudgeted_writer_refused(self):
  self.e.set_budget(1000000)
  self.f.e._honors_budget=False
  with self.assertRaises(Conflict):self.f.e.prepare(self.f.plan())

 def test_cross_process_budget_enable_before_registration(self):
  import subprocess,sys,time
  from pathlib import Path
  signal=self.e.root/'race-ready';go=self.e.root/'race-go'
  code="""import sys,time,json
from pathlib import Path
from contextlib import contextmanager
import core as m
root=Path(sys.argv[1]);original=m.locked
@contextmanager
def pause_registration(path):
 if Path(path).name=='MAINTENANCE.lock':
  (root/'race-ready').write_text('ready')
  until=time.monotonic()+10
  while not (root/'race-go').exists():
   if time.monotonic()>until:raise RuntimeError('race coordination timeout')
   time.sleep(.01)
 with original(path):yield
m.locked=pause_registration
e=m.Core(root,sys.argv[2]);e._honors_budget=False
try:e.prepare(json.loads(sys.argv[3]));print('unsafe')
except m.Conflict:print('refused')
"""
  p=subprocess.Popen([sys.executable,'-B','-c',code,str(self.e.root),str(self.e.repo),json.dumps(self.f.plan())],stdout=subprocess.PIPE,text=True)
  try:
   until=time.monotonic()+10
   while not signal.exists():
    if time.monotonic()>until:raise RuntimeError('child did not reach registration')
    time.sleep(.01)
   self.e.set_budget(self.e.payload()+65536+1000);go.write_text('go')
   self.assertEqual(p.communicate(timeout=15)[0].strip(),'refused');self.assertEqual(self.e._test_current_views()[0],0)
  finally:
   if p.poll() is None:p.kill();p.wait()
