"""Synthetic pure state fixtures only; NOT actual project acceptance evidence."""
import ast,copy,hashlib,io,json,unittest,zipfile
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[4]
def load(p):
 n={'__name__':'test_only'};exec(compile(p.read_text(),str(p),'exec'),n);return n
n=load(O/'next.py');old=load(Path('[historical staging path omitted]'))
class Tests(unittest.TestCase):
 def setUp(self):
  self.data={};self.packages=[{'scope_id':x,'m6':{'status':'approved'}} for x in [*(f'TR-V{i:02d}' for i in range(1,14)),'TR-META']]
  self.gate=json.loads((R/n['PROJECT_GATE']).read_bytes());self.baseline=copy.deepcopy(self.gate)
  self.approval=json.loads((R/n['PROJECT_APPROVAL']).read_bytes());self.snap=json.loads((R/n['PROJECT_SNAPSHOT']).read_bytes())
  self.cut={'phase':'not-started','files':{},'accepted_run':None};self.update()
 def row(self,path,raw):
  self.data[path]=raw;return dict(path=path,bytes=len(raw),sha256=n['sha'](raw))
 def update(self):
  self.cut['files']={path:self.row(path,n['js'](v)) for path,v in [(n['PROJECT_GATE'],self.gate),(n['PROJECT_APPROVAL'],self.approval),(n['PROJECT_SNAPSHOT'],self.snap)]}
  self.cut['files'][n['PROJECT_ARCHIVE']]=self.row(n['PROJECT_ARCHIVE'],self.data[n['PROJECT_ARCHIVE']]) if n['PROJECT_ARCHIVE'] in self.data else None
 def run_state(self):return n['project_state'](self.data.get,self.cut,self.packages,self.baseline)
 def frozen(self):
  paths=sorted({f'translation/en/units/SU-{i:06d}.json' for i in range(1,2080)}|{'data/alignment/status.tsv','data/editorial/translation-issues.tsv','data/editorial/translation-work-packages.json','translation/en/metadata.json'})
  entries=[dict(path=p,sha256=n['sha'](b'fixture').upper()) for p in paths];buf=io.BytesIO()
  with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
   for p in paths:z.writestr(p,b'fixture')
  self.data[n['PROJECT_ARCHIVE']]=buf.getvalue();tree=n['sha'](json.dumps(entries,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).upper()
  self.snap.update(status='frozen',archive_path=n['PROJECT_ARCHIVE'],archive_sha256=n['sha'](buf.getvalue()).upper(),source_critical_sha256='A'*64,upstream_acceptance_digest='B'*64,translation_snapshot_sha256=tree,files=entries,file_count=2083,machine_facts={'synthetic_fixture':True})
  self.cut['phase']='frozen-reviewing';self.update()
 def accepted(self):
  self.frozen();ids=['RCP-20261113-00%02d'%i for i in range(1,4)];paths=['data/editorial/m6/fixture/%s.md'%x for x in ('P','C','A')]
  self.approval.update(status='approved',source_critical_sha256=self.snap['source_critical_sha256'],translation_snapshot_sha256=self.snap['translation_snapshot_sha256'],producer_receipt_id=ids[0],review_receipt_id=ids[1],adjudication_receipt_id=ids[2],dossier_path=paths[0]);self.update()
  self.gate['editorial_decisions']['bilingual_edit_approved']=True;self.gate['artifact_locks']['bilingual_edit_approved']=[{'path':p,'sha256':n['sha'](self.data[p]).upper()} for p in (n['PROJECT_APPROVAL'],n['PROJECT_SNAPSHOT'],n['PROJECT_ARCHIVE'])]
  self.cut['phase']='true-accepted';report={'scope':'M6-current-bounded-reuse','snapshot_complete':True,'approval_complete':True,'milestone':{'state':'accepted'},'upstream_m5':{'state':'accepted'}}
  header='receipt_id task_id role stage scope_id status review_of_receipt_id output_path output_sha256'.split();rows=['\t'.join(header)]
  for i,(role,status) in enumerate(zip(('producer','counter-reviewer','adjudicator'),('completed','completed','accepted'))):
   self.data[paths[i]]=b'fixture dossier';values=[ids[i],'/root/fixture_'+str(i),role,'M6','PROJECT',status,ids[i-1] if i else '',paths[i],n['sha'](self.data[paths[i]])];rows.append('\t'.join(values))
  self.cut['accepted_run']={'report':self.row('data/editorial/m6/fixture/report.json',n['js'](report)),'receipt_registry':self.row(n['PROJECT_RECEIPTS'],('\n'.join(rows)+'\n').encode()),'exit_code':0,'scope':'M6-current-bounded-reuse'};self.update()
 def test_notstarted(self):self.assertFalse(self.run_state()['accepted'])
 def test_frozen_notstarted(self):self.frozen();self.assertEqual(self.run_state()['phase'],'frozen-reviewing')
 def test_reviewing(self):
  self.frozen();self.approval.update(status='in-review',source_critical_sha256=self.snap['source_critical_sha256'],translation_snapshot_sha256=self.snap['translation_snapshot_sha256']);self.update();self.assertFalse(self.run_state()['accepted'])
 def test_accepted_fixture(self):self.accepted();self.assertTrue(self.run_state()['accepted'])
 def test_accepted_without_report(self):
  self.accepted();self.cut['accepted_run']=None
  with self.assertRaises(ValueError):self.run_state()
 def test_gate_true_while_pending(self):
  self.frozen();self.gate['editorial_decisions']['bilingual_edit_approved']=True;self.update()
  with self.assertRaises(ValueError):self.run_state()
 def test_m7(self):
  self.gate['editorial_decisions']['local_master_accepted']=True;self.update()
  with self.assertRaises(ValueError):self.run_state()
 def test_stale(self):
  self.approval['status']='stale';self.update()
  with self.assertRaises(ValueError):self.run_state()
 def test_missing_volume(self):
  self.packages.pop(0)
  with self.assertRaises(ValueError):self.run_state()
 def test_mutated_lock(self):
  self.accepted();self.gate['artifact_locks']['bilingual_edit_approved'][0]['sha256']='0'*64;self.update()
  with self.assertRaises(ValueError):self.run_state()
 def test_dossier_corruption(self):
  self.accepted();self.data[self.approval['dossier_path']]+=b'x'
  with self.assertRaises(ValueError):self.run_state()
 def test_upstream_lock_change(self):
  self.gate['artifact_locks']['full_draft_accepted'].pop();self.update()
  with self.assertRaises(ValueError):self.run_state()
 def test_samepath_different_bytes(self):
  self.data[n['PROJECT_APPROVAL']]+=b' '
  with self.assertRaises(ValueError):self.run_state()
 def test_caps_and_anchors_unchanged(self):
  for k in ('MAX_OBJECT','MAX_TOTAL','MAX_BUNDLE','MAX_ZIP','MAX_PATHS','BASE','PREV','PREVSHA','MEMBERS','REVIEWED_SCRIPTS','READER_TRANSITIONS','FINAL338_TRANSITIONS'):self.assertEqual(n[k],old[k],k)
 def test_paths_exact(self):
  for p in n['PROJECT_PATHS']:self.assertTrue(n['allowed'](p))
  for p in ('translation/en/metadata.json','data/editorial/translation-issues.tsv','data/editorial/history/M5-full-draft.zip','data/source/x','data/editorial/../secret'):self.assertFalse(n['allowed'](p))
 def test_unaffected_functions_ast(self):
  f=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a=f(Path('[historical staging path omitted]').read_text());b=f((O/'next.py').read_text())
  for k in a:
   if k not in ('allowed','build','main'):self.assertEqual(a[k],b[k],k)
if __name__=='__main__':unittest.main()
