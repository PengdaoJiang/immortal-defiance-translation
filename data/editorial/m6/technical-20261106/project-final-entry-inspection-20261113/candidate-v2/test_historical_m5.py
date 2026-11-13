"""Protocol toy tests only: mocks are not acceptance evidence or integration tests."""
import copy,hashlib,json,types,unittest
import historical_m5 as h
from reuse_kernel import Rejected

def raw(x):return json.dumps(x,sort_keys=True).encode()
def sha(x):return hashlib.sha256(x).hexdigest().upper()
class Snapshot:
 def __init__(self,files,commit):self.files=files;self.commit=commit;self.ref_override={};self.reads=[]
 def ref(self,path):return self.ref_override.get(path,'toy-immutable-'+path)
 def read(self,path):
  if path==h.ARCHIVE or path in ('source.txt','cleaning.json'):raise AssertionError('heavy read')
  self.reads.append(path);return self.files[path]
 def doc(self,path):return json.loads(self.read(path))
 def unchanged_head(self):pass
class Guard:
 def __init__(self,files):self.files=files;self.drift=False
 def add(self,path):return self.files[path]
 def verify(self):
  if self.drift:raise Rejected('toy concurrent drift')
class Tests(unittest.TestCase):
 def setUp(self):
  snap={'status':'frozen','milestone_id':'M5','quality_profile':'full-draft-v1','file_count':2083,
   'archive_sha256':'C'*64,'machine_facts':{k:True for k in h.FACTS},'source_critical_sha256':'A'*64,'translation_snapshot_sha256':'B'*64}
  app={'source_critical_sha256':'A'*64,'translation_snapshot_sha256':'B'*64,
   **dict(zip(('producer_receipt_id','review_receipt_id','adjudication_receipt_id'),h.M5_IDS))}
  self.files={'project.json':raw({'source_path':'source.txt','cleaning_log_path':'cleaning.json'}),h.APPROVAL:raw(app),h.SNAPSHOT:raw(snap),h.DEFINITION:raw({'milestones':[{'milestone_id':'M5'}]}),
    'scripts/novel_pipeline.py':b'def _milestone_row(): pass\ndef _stage_machine_facts(): pass\n'}
  self.files[h.DELIVERY]=raw({'editorial_decisions':{'full_draft_accepted':True},'artifact_locks':{'full_draft_accepted':[
    {'path':h.APPROVAL,'sha256':sha(self.files[h.APPROVAL])},{'path':h.SNAPSHOT,'sha256':sha(self.files[h.SNAPSHOT])},{'path':h.ARCHIVE,'sha256':'C'*64}]}})
  self.old=Snapshot(dict(self.files),h.ACCEPTED);self.current=Snapshot(dict(self.files),'toy-current')
  self.guard=Guard(dict(self.files));self.chain_ok=True
  self.p=types.SimpleNamespace(sha256_bytes=sha,FULL_DRAFT_APPROVAL_PATH=h.APPROVAL,
   validate_delivery_approval=lambda *a,**kw:{'complete':self.chain_ok},
   _milestone_row=lambda *a,**kw:{'toy_only':True,'checks':kw['machine_checks']})
  self.original_rows={rid:{'receipt_id':rid,'toy':'original'} for rid in h.M5_IDS}
  registry=('receipt_id\ttoy\n'+''.join(rid+'\toriginal\n' for rid in h.M5_IDS)).encode()
  self.old.files['data/governance/task-receipts.tsv']=registry
  self.helpers=types.SimpleNamespace(_watch_receipts=lambda *a:{'by_id':copy.deepcopy(self.original_rows)})
 def call(self):return h.prepare(self.p,self.old,self.current,self.guard,self.helpers)
 def test_valid_inheritance_toy_no_real_row(self):
  result=self.call();self.assertTrue(result['row']['toy_only']);self.assertEqual(result['historical_semantic_replay_calls'],0)
 def test_wrong_original_boundary(self):
  self.old.commit='wrong'
  with self.assertRaises(Rejected):self.call()
 def test_source_object_drift(self):
  self.current.ref_override['source.txt']='other'
  with self.assertRaises(Rejected):self.call()
 def test_dirty_small_control(self):
  self.guard.files[h.APPROVAL]+=b' '
  with self.assertRaises(Rejected):self.call()
 def test_chain_no_longer_accepted(self):
  self.chain_ok=False
  with self.assertRaises(Rejected):self.call()
 def test_current_lock_changed(self):
  d=json.loads(self.guard.files[h.DELIVERY]);d['artifact_locks']['full_draft_accepted'][0]['sha256']='0'*64
  self.guard.files[h.DELIVERY]=raw(d)
  with self.assertRaises(Rejected):self.call()
 def test_row_algorithm_changed(self):
  self.current.files['scripts/novel_pipeline.py']=b'def _milestone_row(): return 7\ndef _stage_machine_facts(): pass\n'
  with self.assertRaises(Rejected):self.call()
 def test_concurrent_drift(self):
  self.guard.drift=True
  with self.assertRaises(Rejected):self.call()
if __name__=='__main__':unittest.main(verbosity=2)
