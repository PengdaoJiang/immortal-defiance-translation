import ast, copy, hashlib, importlib.util, json, pathlib, unittest
HERE=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('candidate',HERE/'next.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Admission(unittest.TestCase):
 def setUp(self):
  self.p=[{'scope_id':f'TR-V{i:02d}','m6':{'status':'approved'}} for i in range(1,14)]+[{'scope_id':'TR-META','m6':{'status':'approved'}}]
  self.project={'status':'not-started'}; self.gate={'bilingual_edit_approved':False,'local_master_accepted':False}
 def run_state(self): return m.preproject_approved(self.p,self.project,self.gate)
 def reject(self):
  with self.assertRaises((ValueError,KeyError,TypeError)): self.run_state()
 def test_all13(self): self.assertEqual(self.run_state(),[f'TR-V{i:02d}' for i in range(1,14)])
 def test_zero_to_twelve(self):
  for n in range(13):
   for i,p in enumerate(self.p[:-1]): p['m6']['status']='approved' if i<n else 'not-started'
   self.assertEqual(len(self.run_state()),n)
 def test_unknown_approved(self): self.p.append({'scope_id':'TR-V14','m6':{'status':'approved'}}); self.reject()
 def test_unknown_unapproved(self): self.p[8]['scope_id']='TR-V99'; self.p[8]['m6']['status']='not-started'; self.reject()
 def test_unknown_other(self): self.p.append({'scope_id':'OTHER','m6':{'status':'not-started'}}); self.reject()
 def test_duplicate_body(self): self.p.append(copy.deepcopy(self.p[0])); self.reject()
 def test_duplicate_replaces_body(self): self.p[8]=copy.deepcopy(self.p[0]); self.reject()
 def test_duplicate_meta(self): self.p.append(copy.deepcopy(self.p[-1])); self.reject()
 def test_missing_body(self): self.p.pop(8); self.reject()
 def test_missing_meta(self): self.p.pop(); self.reject()
 def test_unapproved_meta(self): self.p[-1]['m6']['status']='not-started'; self.reject()
 def test_started_or_accepted_project(self):
  for v in ['in-progress','approved','accepted','pending',None,True]: self.project['status']=v; self.reject()
 def test_changed_gate(self):
  for key in self.gate:
   for v in [True,0,1,None,'false']:
    self.gate={'bilingual_edit_approved':False,'local_master_accepted':False}; self.gate[key]=v; self.reject()
 def test_invalid_shape(self):
  for p in [None,{},[],[None],[{'scope_id':None}], [{'scope_id':[]}]]: self.p=p; self.reject()
 def test_current_bounded_metadata(self):
  repo=HERE.parents[5]
  # Only three small selected governance documents; no source/target scan.
  self.p=json.loads((repo/'data/editorial/translation-work-packages.json').read_text())['packages']
  self.project=json.loads((repo/'data/editorial/bilingual-edit-approval.json').read_text())
  self.gate=json.loads((repo/'data/editorial/delivery-gate.json').read_text())['editorial_decisions']
  self.assertEqual(len(self.run_state()),11)
 def test_all_unmodified_functions_and_constants_identical(self):
  raw=pathlib.Path('[historical staging path omitted]').read_bytes(); ident=json.loads((HERE/'BASE_IDENTITY.json').read_text())
  self.assertEqual(len(raw),ident['bytes']); self.assertEqual(hashlib.sha256(raw).hexdigest(),ident['sha256'])
  old=ast.parse(raw); new=ast.parse((HERE/'next.py').read_text())
  def filtered(t): return [ast.dump(x,include_attributes=False) for x in t.body if not isinstance(x,ast.FunctionDef) or x.name not in ['build','preproject_approved']]
  self.assertEqual(filtered(old),filtered(new))
  oldbuild=next(x for x in old.body if isinstance(x,ast.FunctionDef) and x.name=='build')
  newbuild=next(x for x in new.body if isinstance(x,ast.FunctionDef) and x.name=='build')
  # Only the contiguous pre-PROJECT state gate differs inside build.
  def rest(f):
   start=next(i for i,x in enumerate(f.body) if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='packages')
   stop=next(i for i,x in enumerate(f.body) if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='previous')
   return ast.dump(ast.Module(body=f.body[:start]+f.body[stop:],type_ignores=[]),include_attributes=False)
  self.assertEqual(rest(oldbuild),rest(newbuild))
if __name__=='__main__': unittest.main(verbosity=2)
