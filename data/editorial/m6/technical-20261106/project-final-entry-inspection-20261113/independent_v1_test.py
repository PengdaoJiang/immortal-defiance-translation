"""Independent synthetic filesystem orchestration; never real prepare or pipeline import."""
import ast,contextlib,hashlib,io,json,pathlib,re,sys,tempfile,types,unittest,zipfile
from datetime import datetime,timezone
from typing import Any,Sequence
from unittest.mock import patch
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[4]
sys.path.insert(0,str(HERE/'candidate'));sys.path.insert(0,str(ROOT/'scripts'))
import m6_final_reuse as m
import m5_bounded_freeze as bounded
class PipelineError(Exception):pass

def extracted(root):
 t=ast.parse((HERE/'candidate/novel_pipeline.py').read_text())
 names={'_target_tree_paths','_target_tree_entries','_target_tree_digest','validate_target_stage_snapshot','_milestone_row','_is_timezone_aware_iso8601'}
 ns=dict(Path=pathlib.Path,Any=Any,Sequence=Sequence,Corpus=object,json=json,re=re,zipfile=zipfile,datetime=datetime,PipelineError=PipelineError,ROOT=root,
   sha256_bytes=lambda b:hashlib.sha256(b).hexdigest().upper(),sha256_text=lambda s:hashlib.sha256(s.encode()).hexdigest().upper(),
   load_json=lambda p:json.loads(p.read_bytes()),real_read_path=lambda p:p)
 ns.update(ALIGNMENT_STATUS_PATH=root/'data/alignment/status.tsv',TRANSLATION_ISSUES_PATH=root/'data/editorial/translation-issues.tsv',TRANSLATION_DIR=root/'translation/en/units',METADATA_TRANSLATION_PATH=root/'translation/en/metadata.json',M5_TARGET_ARCHIVE_PATH=root/'old.zip',M6_TARGET_ARCHIVE_PATH=root/'data/editorial/history/M6.zip')
 for n in t.body:
  if isinstance(n,ast.FunctionDef) and n.name in names:exec(compile(ast.Module(body=[n],type_ignores=[]),'<extracted-real-predicates>','exec'),ns)
 return ns

class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='m6-review-synthetic-');self.addCleanup(self.tmp.cleanup);r=pathlib.Path(self.tmp.name);self.ns=extracted(r)
  self.p=types.SimpleNamespace(**self.ns);self.p.M6_TARGET_SNAPSHOT_PATH=r/'data/editorial/snapshot.json';self.p.BILINGUAL_EDIT_APPROVAL_PATH=r/'data/editorial/approval.json'
  self.p.write_json=lambda p,d:p.write_text(json.dumps(d));self.approved=False;self.decision=False;self.locked=False
  self.p.validate_delivery_gate=lambda:{'decisions':{'bilingual_edit_approved':self.decision},'artifact_locks':{'verified':{'bilingual_edit_approved':self.locked},'states':{'bilingual_edit_approved':'verified' if self.locked else 'inactive'}}}
  self.p.validate_delivery_approval=lambda *a,**kw:{'complete':self.approved and kw['machine_evidence_complete'],'has_work':self.approved}
  self.p.validate_milestone_contract=lambda:{'milestones':[dict(milestone_id='M6',title_zh='Synthetic stage',depends_on=['M5'],machine_profile='toy',decision_names=['bilingual_edit_approved'])]}
  uid=('SU-000001',);data={x:b'toy' for x in m.ca.CONTROLS};data['translation/en/units/SU-000001.json']=b'{"toy":true}'
  for n,b in data.items():p=r/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  (r/'data/editorial/delivery-gate.json').write_text('{}');self.p.BILINGUAL_EDIT_APPROVAL_PATH.write_text('{}')
  self.capture,self.entries,self.tree=m.ca.capture(uid,data)
  empty=dict(schema_version=1,milestone_id='M6',quality_profile='bilingual-approved-v1',status='not-started',source_critical_sha256=None,upstream_acceptance_digest=None,translation_snapshot_sha256=None,archive_path=None,archive_sha256=None,file_count=0,files=[],machine_facts={},captured_at=None,notes='')
  self.p.write_json(self.p.M6_TARGET_SNAPSHOT_PATH,empty)
 def prepared(self):
  g=bounded.ReadGuard(self.p);g.record_units()
  for name in self.capture:g.add(name)
  return types.SimpleNamespace(guard=g,current=types.SimpleNamespace(unchanged_head=lambda:None),bounded=types.SimpleNamespace(output_transaction=bounded.output_transaction,_watch_receipts=lambda *a:None),upstream={'critical':'A'*64,'row':{'state':'accepted','evidence_digest':'B'*64}},corpus=types.SimpleNamespace(units=[types.SimpleNamespace(source_unit_id='SU-000001')]),plan={},facts={'synthetic_fact':True},captured=self.capture,entries=self.entries,tree_digest=self.tree,selection_sha256='c'*64,totals={'approved_units':1,'review_complete_units':1})
 def invoke(self,which):
  with patch.object(m,'prepare',return_value=self.prepared()),contextlib.redirect_stdout(io.StringIO()) as out:
   code=getattr(m,which)(self.p,types.SimpleNamespace())
  return code,json.loads(out.getvalue())
 def test_before_freeze_then_freeze_then_status_no_fake_approval(self):
  self.assertEqual(self.invoke('command_status')[0],2)
  self.assertEqual(self.invoke('command_freeze')[0],0)
  result=self.invoke('command_status');self.assertEqual(result[0],2);self.assertTrue(result[1]['snapshot_complete']);self.assertFalse(result[1]['approval_complete'])
 def test_repeat_freeze_same_zip_and_separate_accepted_status(self):
  self.invoke('command_freeze');old=self.p.M6_TARGET_ARCHIVE_PATH.read_bytes();self.invoke('command_freeze');self.assertEqual(old,self.p.M6_TARGET_ARCHIVE_PATH.read_bytes())
  self.approved=self.locked=self.decision=True
  self.assertEqual(self.invoke('command_status')[0],0)
  with self.assertRaises(m.k.Rejected):self.invoke('command_freeze')
 def test_EXPOSES_v1_ignores_failed_current_M5_locks(self):
  # Model the exact validate_delivery_gate result when the mutable old ZIP
  # fails its lock, while immutable historical Git M5 remains authentic.
  def delivery():
   return {'decisions':{'full_draft_accepted':True,'bilingual_edit_approved':self.decision},
    'artifact_locks':{'verified':{'full_draft_accepted':False,'bilingual_edit_approved':self.locked},
      'states':{'full_draft_accepted':'drifted','bilingual_edit_approved':'verified' if self.locked else 'inactive'}}}
  self.p.validate_delivery_gate=delivery
  # These success results expose the defect, not the desired contract.
  self.assertEqual(self.invoke('command_freeze')[0],0)
  self.approved=self.locked=self.decision=True
  code,result=self.invoke('command_status')
  self.assertEqual(code,0);self.assertEqual(result['milestone']['state'],'accepted')
 def test_EXPOSES_v1_snapshot_changed_after_lock_check_is_accepted(self):
  self.invoke('command_freeze');self.approved=self.locked=self.decision=True
  old=self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes()
  def delivery_then_drift():
   # The real lock reader could return verified, then another writer changes
   # an unguarded snapshot before command_status first adds that file.
   d=json.loads(old);d['notes']='different bytes AFTER actual lock check'
   self.p.write_json(self.p.M6_TARGET_SNAPSHOT_PATH,d)
   return {'decisions':{'bilingual_edit_approved':True},'artifact_locks':{'verified':{'bilingual_edit_approved':True},'states':{'bilingual_edit_approved':'verified'}}}
  self.p.validate_delivery_gate=delivery_then_drift
  self.assertEqual(self.invoke('command_status')[0],0)
  self.assertNotEqual(old,self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes())
 def test_write_failure_restores_both_existing_files(self):
  self.invoke('command_freeze');a=self.p.M6_TARGET_ARCHIVE_PATH.read_bytes();s=self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes()
  def fail(p,d):p.write_text('PARTIAL');raise OSError('injected write failure')
  self.p.write_json=fail
  with self.assertRaises(OSError):self.invoke('command_freeze')
  self.assertEqual(a,self.p.M6_TARGET_ARCHIVE_PATH.read_bytes());self.assertEqual(s,self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes())
 def test_write_failure_removes_new_archive(self):
  s=self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes()
  self.p.write_json=lambda *a:(_ for _ in ()).throw(OSError('injected'))
  with self.assertRaises(OSError):self.invoke('command_freeze')
  self.assertFalse(self.p.M6_TARGET_ARCHIVE_PATH.exists());self.assertEqual(s,self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes())
 def test_real_snapshot_member_integrity_rejects_tampering(self):
  self.invoke('command_freeze');self.p.M6_TARGET_ARCHIVE_PATH.write_bytes(b'not ZIP')
  code,r=self.invoke('command_status');self.assertEqual(code,2);self.assertFalse(r['snapshot_complete'])
 def test_concurrent_target_mutation_rolls_back(self):
  before=self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes();real=self.p.validate_target_stage_snapshot
  def mutate(*a,**kw):
   result=real(*a,**kw);(self.p.ROOT/'translation/en/units/SU-000001.json').write_bytes(b'changed');return result
  self.p.validate_target_stage_snapshot=mutate
  with self.assertRaises(PipelineError):self.invoke('command_freeze')
  self.assertFalse(self.p.M6_TARGET_ARCHIVE_PATH.exists());self.assertEqual(before,self.p.M6_TARGET_SNAPSHOT_PATH.read_bytes())
if __name__=='__main__':unittest.main(verbosity=2)
