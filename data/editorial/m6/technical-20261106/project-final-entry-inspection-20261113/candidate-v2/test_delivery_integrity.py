"""Real extracted lock validator + original ReadGuard on toy files only.
No real preparation, novel archive, pipeline import or actual acceptance.
"""
import ast,hashlib,json,pathlib,re,sys,tempfile,types,unittest
from typing import Any,Sequence
from unittest.mock import patch
import m6_final_reuse as m
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[5]
sys.path.insert(0,str(ROOT/'scripts'))
import m5_bounded_freeze as bounded
class PipelineError(Exception):pass

def sha(b):return hashlib.sha256(b).hexdigest().upper()
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='m6-v2-lock-toy-');self.addCleanup(self.tmp.cleanup)
  self.root=pathlib.Path(self.tmp.name);(self.root/'translation/en/units').mkdir(parents=True)
  self.m5=(m.hm.APPROVAL,m.hm.SNAPSHOT,m.hm.ARCHIVE)
  self.m6=('data/editorial/bilingual-edit-approval.json','data/editorial/m6-bilingual-approved-snapshot.json','data/editorial/history/M6-bilingual-approved.zip')
  for path in self.m5+self.m6:
   p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(('TOY '+path).encode())
  self.gate={'schema_version':1,'notes':'toy only','editorial_decisions':{'full_draft_accepted':True,'bilingual_edit_approved':True,'local_master_accepted':False},'artifact_locks':{'full_draft_accepted':[{'path':x,'sha256':sha((self.root/x).read_bytes())} for x in self.m5],'bilingual_edit_approved':[{'path':x,'sha256':sha((self.root/x).read_bytes())} for x in self.m6],'local_master_accepted':[]}}
  self.gatepath=self.root/'data/editorial/delivery-gate.json';self.save()
  ns=dict(Any=Any,Sequence=Sequence,Path=pathlib.Path,re=re,ROOT=self.root,PipelineError=PipelineError,
   load_json=lambda path:json.loads(path.read_bytes()),sha256_bytes=sha,DELIVERY_GATE_PATH=self.gatepath,
   DELIVERY_EDITORIAL_DECISIONS=tuple(self.gate['editorial_decisions']),
   DELIVERY_REQUIRED_LOCK_PATHS={'full_draft_accepted':set(self.m5),'bilingual_edit_approved':set(self.m6),'local_master_accepted':set()})
  tree=ast.parse((HERE/'novel_pipeline.py').read_text())
  for n in tree.body:
   if isinstance(n,ast.FunctionDef) and n.name in {'_validate_artifact_locks','validate_delivery_gate'}:
    exec(compile(ast.Module(body=[n],type_ignores=[]),'<original-lock-functions-toy-files>','exec'),ns)
  self.p=types.SimpleNamespace(**ns)
 def save(self):self.gatepath.write_text(json.dumps(self.gate))
 def prepared(self):
  g=bounded.ReadGuard(self.p);g.record_units()
  return types.SimpleNamespace(guard=g,current=types.SimpleNamespace(unchanged_head=lambda:None))
 def test_real_valid_locks_guarded_before_validator(self):
  prepared=self.prepared();result=m._delivery(self.p,prepared)
  self.assertTrue(result['artifact_locks']['verified']['full_draft_accepted'])
  self.assertTrue(set(self.m5+self.m6)<=set(prepared.guard.files))
 def test_corrupt_M5_zip_both_commands_reject(self):
  (self.root/m.hm.ARCHIVE).write_bytes(b'corrupt old toy ZIP')
  self.assertFalse(self.p.validate_delivery_gate()['artifact_locks']['verified']['full_draft_accepted'])
  for command in (m.command_freeze,m.command_status):
   with patch.object(m,'prepare',return_value=self.prepared()):
    with self.assertRaises((PipelineError,m.k.Rejected)):command(self.p,types.SimpleNamespace())
 def test_false_M5_decision_rejects_both(self):
  self.gate['editorial_decisions']['full_draft_accepted']=False;self.save()
  for command in (m.command_freeze,m.command_status):
   with patch.object(m,'prepare',return_value=self.prepared()):
    with self.assertRaises(m.k.Rejected):command(self.p,types.SimpleNamespace())
 def test_explicit_failed_M5_verified_cannot_be_ignored(self):
  real=self.p.validate_delivery_gate
  def failed():
   result=real();result['artifact_locks']['verified']['full_draft_accepted']=False;return result
  self.p.validate_delivery_gate=failed
  with self.assertRaises(m.k.Rejected):m._delivery(self.p,self.prepared())
 def test_M6_snapshot_changed_during_validator_rejected(self):
  real=self.p.validate_delivery_gate
  def race():
   result=real();(self.root/self.m6[1]).write_bytes(b'notes changed AFTER lock verification');return result
  self.p.validate_delivery_gate=race
  with self.assertRaises(PipelineError):m._delivery(self.p,self.prepared())
 def test_M5_zip_changed_during_validator_rejected(self):
  real=self.p.validate_delivery_gate
  def race():
   result=real();(self.root/m.hm.ARCHIVE).write_bytes(b'changed after verification');return result
  self.p.validate_delivery_gate=race
  with self.assertRaises(PipelineError):m._delivery(self.p,self.prepared())
 def test_after_delivery_all_six_locks_remain_guarded(self):
  for path in self.m5+self.m6:
   old=(self.root/path).read_bytes();prepared=self.prepared();m._delivery(self.p,prepared)
   (self.root/path).write_bytes(old+b'changed')
   with self.assertRaises(PipelineError):prepared.guard.verify()
   (self.root/path).write_bytes(old)
 def test_missing_or_wrong_three_lock_set(self):
  self.gate['artifact_locks']['full_draft_accepted'].pop();self.save()
  with self.assertRaises(m.k.Rejected):m._delivery(self.p,self.prepared())
if __name__=='__main__':unittest.main(verbosity=2)
