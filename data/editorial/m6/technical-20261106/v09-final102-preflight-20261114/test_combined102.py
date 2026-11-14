"""Actual frozen metadata; source/current target payloads strictly blocked."""
import ast,copy,hashlib,json,re,sys,types,unittest
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[4]
def need(x,m):
 if not x:raise ValueError(m)
def collect(x):
 if isinstance(x,dict):
  if {'path','bytes','sha256'}<=x.keys():yield x
  for v in x.values():yield from collect(v)
 elif isinstance(x,list):
  for v in x:yield from collect(v)
b=types.ModuleType('mainline_bridge');b.need=need;b.OID=re.compile('[0-9a-f]{40}\\Z');b.FIELD=re.compile('/segments/([0-9]+)/(en|notes)\\Z');b.safe_path=lambda p:p;b.collect_rows=collect;b.sha=lambda raw:hashlib.sha256(raw).hexdigest();b.json=json
sys.modules['mainline_bridge']=b;sys.modules['scoped_source']=types.ModuleType('scoped_source')
n={};exec(compile((O/'combined_adjudication.py').read_text(),str(O/'combined_adjudication.py'),'exec'),n)
INDEX=json.loads((R.parent/'pinned-source-index-v2.json').read_bytes())
class PayloadBoundary(Exception):pass
class Snapshot:
 def __init__(self):
  self.mutations={};self.reads=[];self.refs={r['path']:r for r in json.loads((R/n['V09_BASE']).read_bytes())['target_bases']}
  self.refs.update({r['path']:r for r in n['V09_INTERFACES']});self.refs.update({r['path']:r for r in INDEX['files'].values()})
 def read(self,p):
  if p.startswith(('translation/','data/source/')):raise PayloadBoundary(p)
  self.reads.append(p);return self.mutations.get(p,(R/p).read_bytes())
 def doc(self,p):return json.loads(self.read(p))
 def verify(self,r):
  if r['path'] in self.refs:
   need(n['_same'](r,self.refs[r['path']]),'mock identity mismatch');return
  raw=self.read(r['path']);need(len(raw)==r['bytes'] and b.sha(raw)==r['sha256'].lower(),'exact byte pin mismatch')
 def ref(self,p):return self.refs[p]['git_blob']
 def evidence(self,p):
  if p in self.refs:return self.refs[p]
  raw=self.read(p);return dict(path=p,bytes=len(raw),sha256=b.sha(raw))
class Tests(unittest.TestCase):
 def setUp(self):self.s=Snapshot();self.a=self.s.doc(n['V09_A']+'output-locks.json')
 def test_actual_roots(self):self.assertTrue(n['_v09_actual'](self.s,n['V09_A']+'output-locks.json',self.a))
 def test_each_exact_root_child_mutation(self):
  for p in n['V09_ROOT_PINS']:
   s=Snapshot();s.mutations[p]=s.read(p)+b' '
   with self.assertRaises(ValueError):n['_v09_actual'](s,n['V09_A']+'output-locks.json',self.a)
 def test_actual_edges_and102(self):
  view,components,deps=n['_v09_selected'](self.s,self.a,self.s.doc(n['V09_A']+'input-locks.json'),INDEX)
  self.assertEqual((len(view['target_bases']),len(view['interfaces']),len(components[0]['accepted_change_pointers'])),(345,2,102))
 def test_wrong_PC_edge(self):
  ai=self.s.doc(n['V09_A']+'input-locks.json');ai['counter_root']['sha256']='0'*64
  with self.assertRaises(ValueError):n['_v09_selected'](self.s,self.a,ai,INDEX)
 def test_missing_P_child(self):
  ai=self.s.doc(n['V09_A']+'input-locks.json');ai['producer_children'].pop()
  with self.assertRaises(ValueError):n['_v09_selected'](self.s,self.a,ai,INDEX)
 def test_every102_view_current_base(self):
  delta=self.s.doc(n['V09_P']+'changes.json')['changes'];bases={k:v for k,v in self.s.refs.items() if k.startswith('translation/')}
  for c in delta:
   v=n['_v09_change_view'](c,bases);self.assertEqual(v['before'],c['before']);self.assertEqual(v['after'],c['after'])
   bad=copy.deepcopy(bases);bad[c['path']]['sha256']='0'*64
   with self.assertRaises(ValueError):n['_v09_change_view'](c,bad)
 def test_seven_note_exact_guards(self):
  bases={k:v for k,v in self.s.refs.items() if k.startswith('translation/')};edges=dict(self.s.refs)
  for c in self.s.doc(n['V09_P']+'changes.json')['changes']:
   if c['pointer']!='/notes':continue
   v=n['_v09_change_view'](c,bases);n['_v09_note_guard'](self.s,v,bases,edges,INDEX)
   for key,value in [('after',v['after']+'x'),('before','bad'),('attachment','other'),('pointer','/segments/0/notes')]:
    bad=copy.deepcopy(v);bad[key]=value
    with self.assertRaises(ValueError):n['_v09_note_guard'](self.s,bad,bases,edges,INDEX)
 def test_actual_full_metadata_flow_stops_before_payload(self):
  old=n['_index'];n['_index']=lambda *a:INDEX
  try:
   with self.assertRaises(PayloadBoundary):n['prepare_combined_adjudication'](self.s,n['V09_A']+'output-locks.json','notread','notread')
  finally:n['_index']=old
 def test_unrelated_functions_unchanged(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a=get((R/'scripts/optimized_translation/combined_adjudication.py').read_text());z=get((O/'combined_adjudication.py').read_text())
  for k in a:
   if k!='prepare_combined_adjudication':self.assertEqual(a[k],z[k],k)
if __name__=='__main__':unittest.main()
