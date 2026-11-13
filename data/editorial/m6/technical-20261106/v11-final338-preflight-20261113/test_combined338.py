"""Pure metadata tests; target/source payload reads unconditionally blocked."""
import ast,copy,hashlib,json,re,sys,types,unittest
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[4]
def need(x,message):
 if not x:raise ValueError(message)
def collect(x):
 if isinstance(x,dict):
  if {'path','bytes','sha256'}<=x.keys():yield x
  for v in x.values():yield from collect(v)
 elif isinstance(x,list):
  for v in x:yield from collect(v)
b=types.ModuleType('mainline_bridge');b.need=need;b.OID=re.compile('[0-9a-f]{40}\\Z');b.FIELD=re.compile('/segments/[0-9]+/(?:en|notes)\\Z');b.safe_path=lambda x:x;b.collect_rows=collect
sys.modules['mainline_bridge']=b;sys.modules['scoped_source']=types.ModuleType('scoped_source')
ns={};exec(compile((O/'combined_adjudication.py').read_text(),str(O/'combined_adjudication.py'),'exec'),ns)
class PayloadBoundary(Exception):pass
class Snapshot:
 def __init__(self):
  self.mutations={};self.refs={};self.reads=[]
  inv=json.loads((R/ns['V11_FINAL338_INVENTORY']).read_bytes())
  for row in inv['target_bases']+inv['source_inputs']:
   if row['path'].startswith(('translation/','data/source/')):self.refs[row['path']]=row
  pi=json.loads((R/ns['V11_FINAL338_P'].replace('output-locks','input-locks')).read_bytes())
  for x in pi['interfaces']:self.refs[x['current']['path']]=x['current']
 def read(self,path):
  if path.startswith(('translation/','data/source/')):raise PayloadBoundary(path)
  self.reads.append(path);return self.mutations.get(path,(R/path).read_bytes())
 def doc(self,path):return json.loads(self.read(path))
 def verify(self,row):
  if row['path'].startswith(('translation/','data/source/')):
   # Structural metadata simulation only; actual current-body checks remain for real QA.
   need(row['path'] in self.refs and ns['_same'](row,self.refs[row['path']]),'bad metadata identity');return
  raw=self.read(row['path']);need(len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'].lower(),'pin mismatch')
 def ref(self,path):return self.refs[path]['git_blob']
 def evidence(self,path):
  if path in self.refs:return self.refs[path]
  raw=self.read(path);return dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
class Tests(unittest.TestCase):
 def setUp(self):self.s=Snapshot();self.a=self.s.doc(ns['V11_FINAL338_A'])
 def test_true_roots(self):self.assertTrue(ns['_v11_final338_observed'](self.s,ns['V11_FINAL338_A'],self.a))
 def test_every_raw_pin_mutation(self):
  for path in ns['V11_FINAL338_PINS']:
   s=Snapshot();s.mutations[path]=s.read(path)+b' '
   with self.assertRaises(ValueError):ns['_v11_final338_observed'](s,ns['V11_FINAL338_A'],self.a)
 def test_wrong_path(self):self.assertFalse(ns['_v11_final338_observed'](self.s,'other',self.a))
 def test_a_document_tamper(self):
  self.a['accepted_change_indices'].pop()
  with self.assertRaises(ValueError):ns['_v11_final338_observed'](self.s,ns['V11_FINAL338_A'],self.a)
 def test_real_selection(self):
  ai=self.s.doc(ns['V11_FINAL338_A'].replace('output-locks','input-locks'));v,c=ns['_v11_final338_selection'](self.s,self.a,ai)
  self.assertEqual((len(v['target_bases']),len(v['source_inputs']),len(v['interfaces']),len(c[0]['accepted_change_pointers'])),(181,2,2,338))
 def test_direct_edge_loss(self):
  ai=self.s.doc(ns['V11_FINAL338_A'].replace('output-locks','input-locks'));ai['inputs'].pop(0)
  with self.assertRaises(ValueError):ns['_v11_final338_selection'](self.s,self.a,ai)
 def test_mixed_revisions_preserved(self):
  d=self.s.doc(ns['V11_FINAL338_P'].replace('output-locks','changes'))
  self.assertEqual(len(set(x['base_git_revision'] for x in d['changes'])),22)
  for x in d['changes']:
   self.assertTrue(ns['_v11_final338_revision'](x,x,[x['base_git_revision']]))
   y=copy.deepcopy(x);y['after']+='bad'
   self.assertFalse(ns['_v11_final338_revision'](y,x,[x['base_git_revision']]))
   self.assertFalse(ns['_v11_final338_revision'](x,x,[x['base_git_revision'],'0'*40]))
 def test_real_metadata_control_flow_to_payload_boundary(self):
  inv=self.s.doc(ns['V11_FINAL338_INVENTORY']); old=ns['_index'];ns['_index']=lambda *a:{'files':{str(i):r for i,r in enumerate(inv['source_inputs'])}}
  try:
   with self.assertRaises(PayloadBoundary):ns['prepare_combined_adjudication'](self.s,ns['V11_FINAL338_A'],'unused','unused')
  finally:ns['_index']=old
 def test_unrelated_functions_unchanged(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  old=get((R/'scripts/optimized_translation/combined_adjudication.py').read_text());new=get((O/'combined_adjudication.py').read_text())
  for k in old:
   if k!='prepare_combined_adjudication':self.assertEqual(old[k],new[k],k)
if __name__=='__main__':unittest.main()
