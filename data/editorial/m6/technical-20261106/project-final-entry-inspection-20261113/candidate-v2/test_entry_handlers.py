"""Toy integration of status orchestration, no real prepare/pipeline/filesystem."""
import contextlib,io,json,types,unittest
from unittest.mock import patch
import m6_final_reuse as m
from reuse_kernel import Rejected
class ToyPath:
 def __init__(self,name):self.name=name
 def relative_to(self,root):return self
 def as_posix(self):return self.name
 def exists(self):return False
class Guard:
 def __init__(self):self.changed=False
 def add(self,path):
  return json.dumps({'artifact_locks':{'full_draft_accepted':[{'path':x,'sha256':'A'*64} for x in (m.hm.APPROVAL,m.hm.SNAPSHOT,m.hm.ARCHIVE)]}}).encode()
 def add_ref(self,ref):return b'toy verified bytes'
 def verify(self):
  if self.changed:raise Rejected('toy concurrent mutation')
class Tests(unittest.TestCase):
 def setUp(self):
  self.approved=True;self.locked=True;self.snapshot=True
  self.guard=Guard()
  self.prepared=types.SimpleNamespace(guard=self.guard,current=types.SimpleNamespace(unchanged_head=lambda:None),
   bounded=types.SimpleNamespace(_watch_receipts=lambda *a:None),corpus=object(),plan={},
   upstream={'critical':'TOY_ONLY','row':{'state':'accepted','evidence_digest':'TOY_UPSTREAM'}},facts={'toy_quality':True},
   entries=[],totals={'approved_units':3,'review_complete_units':3})
  def row(definition,**kw):
   # Toy original-state contract model, not the actual M5/M6 function or data.
   okay=all(kw['machine_checks'].values()) and kw['artifact_locks']['verified']['bilingual_edit_approved']
   return {'state':'accepted' if okay else 'stale','TOY_ONLY':True}
  self.p=types.SimpleNamespace(ROOT='toy',BILINGUAL_EDIT_APPROVAL_PATH=ToyPath('approval'),M6_TARGET_SNAPSHOT_PATH=ToyPath('snapshot'),M6_TARGET_ARCHIVE_PATH=ToyPath('archive'),load_json=lambda p:{},
   validate_delivery_gate=lambda:{'decisions':{'full_draft_accepted':True,'bilingual_edit_approved':True},'artifact_locks':{'verified':{'full_draft_accepted':True,'bilingual_edit_approved':self.locked},'states':{'bilingual_edit_approved':'verified' if self.locked else 'drifted'}}},
   validate_target_stage_snapshot=lambda *a,**kw:{'complete':self.snapshot,'translation_snapshot_sha256':'TOY_SNAPSHOT','has_work':True},
   validate_delivery_approval=lambda *a,**kw:{'complete':self.approved,'has_work':True},
   validate_milestone_contract=lambda:{'milestones':[{'milestone_id':'M6'}]},_milestone_row=row)
 def invoke(self):
  with patch.object(m,'prepare',return_value=self.prepared),contextlib.redirect_stdout(io.StringIO()) as out:
   code=m.command_status(self.p,types.SimpleNamespace())
  return code,json.loads(out.getvalue())
 def test_success_is_toy_only_and_separate_chain(self):
  code,result=self.invoke();self.assertEqual(code,0);self.assertTrue(result['milestone']['TOY_ONLY'])
 def test_project_not_approved(self):
  self.approved=False;self.assertEqual(self.invoke()[0],2)
 def test_lock_or_snapshot_drift(self):
  self.locked=False;self.assertEqual(self.invoke()[0],2)
  self.locked=True;self.snapshot=False;self.assertEqual(self.invoke()[0],2)
 def test_concurrency_refuses_output(self):
  self.guard.changed=True
  with self.assertRaises(Rejected):self.invoke()
 def test_provenance_exact_not_purpose_labels(self):
  import copy
  m.require_provenance_selection(copy.deepcopy(m.HISTORICAL_PROVENANCE))
  for key,value in (('path','arbitrary-small-file.json'),('sha256','0'*64),('commit','0'*40),('bytes',1)):
   proofs=copy.deepcopy(m.HISTORICAL_PROVENANCE);proofs[0][key]=value
   with self.assertRaises(Rejected):m.require_provenance_selection(proofs)
 def test_missing_selection_no_fallback(self):
  # This exits before any file reads/imported project modules. No real prepare.
  with self.assertRaises(Rejected):m.prepare(types.SimpleNamespace(),types.SimpleNamespace())
 def test_status_explicit_current_snapshot_not_historical_replay(self):
  seen=[]
  self.p.validate_target_stage_snapshot=lambda *a,**kw:(seen.append(kw) or {'complete':True,'translation_snapshot_sha256':'TOY','has_work':True})
  self.invoke();self.assertIs(seen[0]['historical_acceptance'],False);self.assertEqual(seen[0]['captured_entries'],[])
if __name__=='__main__':unittest.main(verbosity=2)
