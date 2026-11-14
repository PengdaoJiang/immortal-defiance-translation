import ast,copy,importlib.util,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent;R=next(p for p in D.parents if (p/'scripts/novel_pipeline.py').exists())
spec=importlib.util.spec_from_file_location('cap',D/'next.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A=json.loads((D/'ADMISSION.json').read_text());HEAD=A['head'];CUT=A['cuts'][HEAD]
RAW=m.project_read(R,HEAD,m.PROJECT_ARCHIVE)
class Tests(unittest.TestCase):
 def test_exact_actual(self):
  self.assertEqual(len(RAW),12034188);m.verify_object_payload_cap(m.PROJECT_ARCHIVE,RAW)
  m.project_row(lambda p:RAW,CUT['files'][m.PROJECT_ARCHIVE])
 def test_wrong_path_size_hash(self):
  for path,size,digest in [('data/editorial/history/other.zip',len(RAW),m.sha(RAW)),(m.PROJECT_ARCHIVE,len(RAW)+1,m.sha(RAW)),(m.PROJECT_ARCHIVE,len(RAW),'0'*64)]:self.assertFalse(m.object_identity_cap(path,size,digest))
  with self.assertRaises(ValueError):m.verify_object_payload_cap(m.PROJECT_ARCHIVE,RAW[:-1]+bytes([RAW[-1]^1]))
 def test_other_object_limit(self):
  self.assertTrue(m.object_identity_cap('other',m.MAX_OBJECT));self.assertFalse(m.object_identity_cap('other',m.MAX_OBJECT+1))
 def test_git_identity(self):
  row=f"{m.ARCHIVE_CAP_EXCEPTION['git_blob']} blob {len(RAW)}"
  m.verify_git_object_caps([row])
  for bad in [row.replace('blob','tree'),row.replace(m.ARCHIVE_CAP_EXCEPTION['git_blob'],'0'*40),row.replace(str(len(RAW)),str(len(RAW)+1))]:
   with self.assertRaises(ValueError):m.verify_git_object_caps([bad])
  with self.assertRaises(ValueError):m.verify_git_object_caps([row]*3)
 def test_actual_frozen_pending(self):
  payloads={p:m.project_read(R,HEAD,p) for p in m.PROJECT_PATHS}
  packages=m.committed_json(R,HEAD,'data/editorial/translation-work-packages.json')['packages'];gate=m.committed_json(R,m.BASE,m.PROJECT_GATE)
  self.assertFalse(m.project_state(payloads.get,CUT,packages,gate)['accepted'])
  for phase in ('true-accepted','not-started'):
   cut=copy.deepcopy(CUT);cut['phase']=phase
   with self.assertRaises(ValueError):m.project_state(payloads.get,cut,packages,gate)
  cut=copy.deepcopy(CUT);cut['accepted_run']={'fake':True}
  with self.assertRaises(ValueError):m.project_state(payloads.get,cut,packages,gate)
 def test_admission_chain(self):
  self.assertEqual(m.load_project_admission(D/'ADMISSION.json',m.sha((D/'ADMISSION.json').read_bytes())),A)
 def test_unchanged_guards_ast(self):
  a=ast.parse(Path('[historical staging path omitted]').read_text());b=ast.parse((D/'next.py').read_text())
  allowed={'object_identity_cap','verify_object_payload_cap','verify_git_object_caps','project_read','project_row','build'}
  def selected(t):return [ast.dump(n) for n in t.body if not (isinstance(n,ast.FunctionDef) and n.name in allowed) and not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='ARCHIVE_CAP_EXCEPTION' for x in n.targets))]
  self.assertEqual(selected(a),selected(b))
  self.assertEqual((m.MAX_OBJECT,m.MAX_TOTAL,m.MAX_BUNDLE,m.MAX_ZIP,m.MAX_PATHS),(8*1024**2,32*1024**2,16*1024**2,17*1024**2,2000))
if __name__=='__main__':unittest.main(verbosity=2)
