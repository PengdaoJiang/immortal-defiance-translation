"""Real selected M5 upstream only. No PROJECT prepare, capture, source or target payload."""
import ast,copy,csv,hashlib,importlib.util,io,json,subprocess,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent; R=next(p for p in D.parents if (p/'scripts/novel_pipeline.py').exists())
sys.path[:0]=[str(R),str(R/'scripts'),str(R/'scripts/optimized_translation')]
from scripts import novel_pipeline as p, pipeline_governance as g, m5_bounded_freeze as b
from mainline_bridge import Snapshot
from reuse_kernel import Rejected
spec=importlib.util.spec_from_file_location('m5_compat_candidate',D/'historical_m5.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
HEAD='d499f54d6d788e521326de188fc27f11ec51de3a'
old=Snapshot(R,h.ACCEPTED)
rows={v['receipt_id']:v for v in csv.DictReader(io.StringIO(old.read('data/governance/task-receipts.tsv').decode()),delimiter='\t') if v['receipt_id'] in h.M5_IDS}
READS=[]
def reader(path):
 assert path in {'data/governance/task-receipts.tsv'}|{v['output_path'] for v in rows.values()},path
 READS.append(path);return (R/path).read_bytes()
REPORT=g.validate_selected_task_receipts(h.M5_IDS,workspace_root=g.ROOT,byte_reader=reader,include_review_ancestors=True)
SUBJECT=g._parse_dossier_subject_sha256(old.read(rows[h.M5_IDS[0]]['output_path']).decode(),suffix='.md',expected_producer_task_id=rows[h.M5_IDS[0]]['task_id'])
class Tests(unittest.TestCase):
 def test_actual_three(self):
  self.assertTrue(REPORT['valid'],REPORT['errors'])
  for rid in h.M5_IDS:h._same_original_receipt(rows[rid],REPORT['by_id'][rid],SUBJECT)
 def test_each_original_column(self):
  for rid in h.M5_IDS:
   for key in rows[rid]:
    row=copy.deepcopy(REPORT['by_id'][rid]);row[key]+='!'
    with self.assertRaises(Rejected):h._same_original_receipt(rows[rid],row,SUBJECT)
 def test_unknown_or_missing_derived(self):
  for rid in h.M5_IDS:
   for key in ('_created_at_datetime','_unknown'):
    row=copy.deepcopy(REPORT['by_id'][rid])
    if key in row:del row[key]
    else:row[key]=True
    with self.assertRaises(Rejected):h._same_original_receipt(rows[rid],row,SUBJECT)
 def test_wrong_subject(self):
  row=copy.deepcopy(REPORT['by_id'][h.M5_IDS[0]]);row['_subject_sha256']='0'*64
  with self.assertRaises(Rejected):h._same_original_receipt(rows[h.M5_IDS[0]],row,SUBJECT)
 def test_wrong_datetime(self):
  for rid in h.M5_IDS:
   row=copy.deepcopy(REPORT['by_id'][rid]);row['_created_at_datetime']=row['created_at']
   with self.assertRaises(Rejected):h._same_original_receipt(rows[rid],row,SUBJECT)
 def test_counter_fake_subject(self):
  row=copy.deepcopy(REPORT['by_id'][h.M5_IDS[1]]);row['_subject_sha256']=SUBJECT
  with self.assertRaises(Rejected):h._same_original_receipt(rows[h.M5_IDS[1]],row,SUBJECT)
 def test_old_interface_reproduces_failure(self):
  for rid in h.M5_IDS:self.assertNotEqual(rows[rid],REPORT['by_id'][rid])
 def test_real_upstream_prepare(self):
  allowed=set(h.CLOSURE)-{h.ARCHIVE}|{h.DELIVERY,'scripts/novel_pipeline.py','data/governance/task-receipts.tsv'}
  reads=[]
  class BoundedSnapshot(Snapshot):
   def read(self,path,**kwargs):
    assert path in allowed,('forbidden Git payload',path)
    reads.append({'channel':'git','commit':self.commit,'path':path});return super().read(path,**kwargs)
  class Guard(b.ReadGuard):
   def add(self,name,expected=None):
    assert name in allowed,('forbidden worktree payload',name)
    reads.append({'channel':'guard','path':name});return super().add(name,expected)
  # Directory membership only. This is the actual guard, not a fake validator.
  guard=Guard(p);guard.record_units();guard.head=HEAD
  config=json.loads((R/'project.json').read_bytes())
  denied={str(R/config['source_path']),str(R/config['cleaning_log_path']),str(R/h.ARCHIVE)}
  audit_active=[True];opens=[]
  def audit(event,args):
   if audit_active[0] and event=='open' and isinstance(args[0],(str,bytes)):
    path=str(Path(args[0]).resolve())
    assert path not in denied and not path.startswith(str(R/'translation')+'/'), ('forbidden payload open',path)
    if path.startswith(str(R)+'/'):opens.append(path)
  sys.addaudithook(audit)
  try:result=h.prepare(p,BoundedSnapshot(R,h.ACCEPTED),BoundedSnapshot(R,HEAD),guard,b)
  finally:audit_active[0]=False
  self.assertEqual(result['row']['state'],'accepted');self.assertFalse(result['new_literary_approval'])
  (D/'UPSTREAM_RESULT.json').write_text(json.dumps({'result':result,'bounded_reads':reads,'actual_worktree_opens':opens,'guarded_paths':sorted(guard.files),'target_payload_reads':0,'source_payload_reads':0,'archive_payload_reads':0,'project_prepare_calls':0},indent=2)+'\n')
if __name__=='__main__':unittest.main(verbosity=2)
