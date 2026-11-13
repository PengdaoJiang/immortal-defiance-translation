"""Toy-only archive tests; no pipeline import or real target/source reads."""
import ast,hashlib,io,json,pathlib,unittest,warnings,zipfile
import capture_archive as c
from reuse_kernel import Rejected
class Tests(unittest.TestCase):
 def setUp(self):
  self.ids=('SU-000001',);self.payloads={p:b'toy\n' for p in c.CONTROLS}
  self.payloads['translation/en/units/SU-000001.json']=b'{"toy":"only"}'
 def test_immutable_copy(self):
  frozen,entries,digest=c.capture(self.ids,self.payloads);self.payloads[next(iter(self.payloads))]=b'changed'
  self.assertNotEqual(dict(frozen),self.payloads)
  with self.assertRaises(TypeError):frozen['x']=b'x'
  self.assertEqual(len(entries),5);self.assertEqual(len(digest),64)
 def test_roundtrip_repeat(self):
  frozen,_,_=c.capture(self.ids,self.payloads);a=c.build_archive(frozen)
  self.assertEqual(a,c.build_archive(frozen));self.assertEqual(len(c.verify_archive(a,frozen)),64)
 def test_missing_extra_mutable(self):
  for payloads in ({},dict(self.payloads,extra=b'x'),dict(self.payloads,**{'translation/en/metadata.json':bytearray(b'x')})):
   with self.assertRaises(Rejected):c.capture(self.ids,payloads)
 def test_units(self):
  for ids in (('SU-../bad',),self.ids*2,('SU-０００００１',)):
   with self.assertRaises(Rejected):c.capture(ids,self.payloads)
 def test_archive_rejects(self):
  frozen,_,_=c.capture(self.ids,self.payloads)
  with self.assertRaises(Rejected):c.verify_archive(b'not zip',frozen)
  for kind in ('extra','missing','bytes','duplicate'):
   b=io.BytesIO()
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',UserWarning)
    with zipfile.ZipFile(b,'w') as z:
     for n,(p,v) in enumerate(frozen.items()):
      if kind=='missing' and n==0:continue
      z.writestr(p,b'wrong' if kind=='bytes' and n==0 else v)
     if kind=='extra':z.writestr('../escape',b'x')
     if kind=='duplicate':z.writestr(next(iter(frozen)),b'duplicate')
   with self.assertRaises(Rejected):c.verify_archive(b.getvalue(),frozen)
 def test_original_digest_differential(self):
  root=pathlib.Path(__file__).resolve().parents[6]
  tree=ast.parse((root/'scripts/novel_pipeline.py').read_text())
  fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_target_tree_digest')
  env={'Sequence':list,'Any':object,'json':json,'sha256_text':lambda s:hashlib.sha256(s.encode()).hexdigest().upper()}
  exec(compile(ast.Module(body=[fn],type_ignores=[]),'<toy-original-tree-digest>','exec'),env)
  _,entries,digest=c.capture(self.ids,self.payloads);self.assertEqual(env['_target_tree_digest'](entries),digest)
if __name__=='__main__':unittest.main(verbosity=2)
