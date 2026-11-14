"""Actual wrapper+combined candidate metadata path, hard blocked target/source payload.
Status/code bootstrap only are stubs; no real prepare output or QA is produced.
"""
from test_combined102 import Snapshot,PayloadBoundary,n,INDEX,O,R
import importlib.util,types,unittest,tempfile,pathlib,hashlib,json
W=R/'data/editorial/m6/technical-20261106/v09-wrapper-candidate-20261114'
spec=importlib.util.spec_from_file_location('wrapper_fixture_support',W/'test_wrapper.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
class Metadata(Snapshot):
 def ref(self,p):
  if p in self.refs:return self.refs[p]['git_blob']
  b=self.read(p);return hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()
 def unchanged_head(self):pass
class Tests(unittest.TestCase):
 def test_real_wrapper_and_combined_to_payload_boundary(self):
  m=t.m;m.configure(t.contract);s=Metadata();oldstatus=m.status_check;oldload=m.load_pipeline;oldindex=n['_index']
  def verify(root,**kw):
   for r in root.get('files',root.get('outputs',[])):s.verify(r)
  m.status_check=lambda _:None;m.load_pipeline=lambda _:(None,types.SimpleNamespace(verify_handoff_files=verify));n['_index']=lambda *a:INDEX
  try:
   with tempfile.TemporaryDirectory() as tmp:
    out=pathlib.Path(tmp)/'must-not-exist';args=types.SimpleNamespace(head=t.contract['head'],created_at=t.contract['created_at'])
    with self.assertRaises(PayloadBoundary) as caught:
     m.prepare(args,R,out,(types.SimpleNamespace(Snapshot=lambda *a:s),types.SimpleNamespace(prepare_combined_adjudication=n['prepare_combined_adjudication']),None,lambda _:t.contract['pipeline_code']))
    self.assertTrue(str(caught.exception).startswith('translation/en/units/'));self.assertFalse(out.exists());self.assertFalse(any(p.startswith(('translation/','data/source/')) for p in s.reads))
  finally:m.status_check=oldstatus;m.load_pipeline=oldload;n['_index']=oldindex
if __name__=='__main__':unittest.main()
