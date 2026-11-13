import ast, copy, hashlib, json, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parent
C=ROOT.parent/'backup-admission-v4-preproject'
old=pathlib.Path('[historical staging path omitted]').read_bytes(); new=(C/'next.py').read_bytes()
ns={}; tree=ast.parse(new)
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('require','preproject_approved')],type_ignores=[]),'pure','exec'),ns)
f=ns['preproject_approved']
def state():
 return ([{'scope_id':f'TR-V{i:02}','m6':{'status':'approved'}} for i in range(1,14)]+[{'scope_id':'TR-META','m6':{'status':'approved'}}],{'status':'not-started'},{'bilingual_edit_approved':False,'local_master_accepted':False})
class Review(unittest.TestCase):
 def test_pins(self):
  self.assertEqual(hashlib.sha256(new).hexdigest(),'07cb899d946fe50dd20adf3a58e0769e6b10fcb264ae354a24f5a5d54d0a6326')
  frozen=(C/'FROZEN.json').read_bytes(); self.assertEqual(hashlib.sha256(frozen).hexdigest(),'68d25b584e9b45e087fad96e3d6c579adb4c035e72312fb7f6d877da0b1ffa78')
  for r in json.loads(frozen)['files']:
   b=(C/r['path']).read_bytes(); self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(r['bytes'],r['sha256']))
 def test_exact_change_only(self):
  # Independently reverse the complete reviewed textual modification, not merely AST omissions.
  start=new.index(b'def preproject_approved('); stop=new.index(b'def build(',start)
  reconstructed=new[:start]+new[stop:]
  begin=b"    packages = committed_json(repo, head, 'data/editorial/translation-work-packages.json')['packages']"
  end=b'    previous = verify_previous('
  a=old.index(begin); b=old.index(end,a); x=reconstructed.index(begin); y=reconstructed.index(end,x)
  self.assertEqual(reconstructed[:x]+old[a:b]+reconstructed[y:],old)
 def test_real_current_metadata(self):
  repo=C.parents[5]; p=json.loads((repo/'data/editorial/translation-work-packages.json').read_bytes())['packages']; j=json.loads((repo/'data/editorial/bilingual-edit-approval.json').read_bytes()); g=json.loads((repo/'data/editorial/delivery-gate.json').read_bytes())['editorial_decisions']
  self.assertEqual(len(f(p,j,g)),11)
 def test_every_approved_count(self):
  for count in range(14):
   p,j,g=state()
   for i in range(count,13): p[i]['m6']['status']='not-started'
   self.assertEqual(f(p,j,g),[f'TR-V{i:02}' for i in range(1,count+1)])
 def test_census_rejections(self):
  for mutate in [lambda p:p.pop(0),lambda p:p.append(copy.deepcopy(p[0])),lambda p:p[0].update(scope_id='TR-V14'),lambda p:p[0].update(scope_id='TR-V1'),lambda p:p[-1].update(scope_id='TR-V13'),lambda p:p[-1]['m6'].update(status='pending')]:
   p,j,g=state(); mutate(p)
   with self.assertRaises((ValueError,KeyError,TypeError)): f(p,j,g)
 def test_project_rejections(self):
  for status in ['in-progress','approved','accepted','ready',False,None]:
   p,j,g=state();j['status']=status
   with self.assertRaises(ValueError): f(p,j,g)
 def test_gate_rejections(self):
  for key in ['bilingual_edit_approved','local_master_accepted']:
   for value in [True,0,1,None,'false']:
    p,j,g=state();g[key]=value
    with self.assertRaises(ValueError):f(p,j,g)
if __name__=='__main__':unittest.main(verbosity=2)
