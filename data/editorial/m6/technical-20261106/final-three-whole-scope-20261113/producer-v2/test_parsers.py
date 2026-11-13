import ast,copy,hashlib,json,re,types,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[5]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def collect(x):
 if isinstance(x,dict):
  if {'path','bytes','sha256'}<=x.keys():yield x
  for v in x.values():yield from collect(v)
 elif isinstance(x,list):
  for v in x:yield from collect(v)
def extracted(path,names,ns):
 tree=ast.parse(path.read_text());nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'isolated-parse','exec'),ns);return ns
PINS=json.loads((HERE/'PINS.json').read_text());ROWS=list(PINS.values());RAW={r['path']:(REPO/r['path']).read_bytes() for r in ROWS}
P=json.loads(RAW[ROWS[0]['path']]);A=json.loads(RAW[ROWS[4]['path']])
class Snapshot:
 def __init__(self):self.raw=dict(RAW);self.calls=[]
 def verify(self,row):
  raw=self.raw[row['path']];need(len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'exact pin');self.calls.append(row['path'])
 def doc(self,p):return json.loads(self.raw[p])
class Tests(unittest.TestCase):
 def setUp(self):
  self.g=extracted(HERE/'pipeline_governance.py',{'_v12_p61_observed_subject','_parse_dossier_subject_sha256'},dict(json=json,hashlib=hashlib,re=re,Any=object))
  self.c=extracted(HERE/'combined_adjudication.py',{'_v12_final61_observed'},dict(b=types.SimpleNamespace(need=need),V12_FINAL61_PINS=PINS))
 def test_exact_p_raw_and_canonical(self):
  f=self.g['_v12_p61_observed_subject'];p=P['producer_task_id']
  self.assertEqual(f(RAW[ROWS[0]['path']].decode(),p),P['candidate_subject_sha256'])
  self.assertEqual(f(json.dumps(P),p),P['candidate_subject_sha256'])
  self.assertEqual(self.g['_parse_dossier_subject_sha256'](json.dumps(P),suffix='.json',expected_producer_task_id=p),P['candidate_subject_sha256'])
 def test_wrong_identity(self):self.assertIsNone(self.g['_v12_p61_observed_subject'](json.dumps(P),'/root/impostor'))
 def test_each_root_field_tamper_rejected(self):
  for key in P:
   q=copy.deepcopy(P);q[key]=None
   with self.subTest(key=key):self.assertIsNone(self.g['_v12_p61_observed_subject'](json.dumps(q),P['producer_task_id']))
 def test_old_boolean_fabrication_rejected(self):
  q=copy.deepcopy(P);q['producer_confirmation']['complete_own_four_files_read_back_before_first_freeze']=True
  self.assertIsNone(self.g['_v12_p61_observed_subject'](json.dumps(q),P['producer_task_id']))
 def test_duplicate_key_rejected(self):
  raw=json.dumps(P);raw=raw[:-1]+',"role":'+json.dumps(P['role'])+'}'
  self.assertIsNone(self.g['_v12_p61_observed_subject'](raw,P['producer_task_id']))
 def test_nan_rejected(self):self.assertIsNone(self.g['_v12_p61_observed_subject']('{"x":NaN}',None))
 def test_six_exact_pins(self):
  s=Snapshot();self.assertTrue(self.c['_v12_final61_observed'](s,ROWS[4]['path'],A));self.assertEqual(s.calls,list(PINS))
 def test_every_pin_tamper_rejected(self):
  for path in PINS:
   s=Snapshot();s.raw[path]+=b' '
   with self.subTest(path=path),self.assertRaises(ValueError):self.c['_v12_final61_observed'](s,ROWS[4]['path'],A)
 def test_wrong_path_no_admission(self):self.assertFalse(self.c['_v12_final61_observed'](Snapshot(),'arbitrary/output-locks.json',A))
 def test_fake_a_object_rejected(self):
  a=copy.deepcopy(A);a['author_confirmation']['statement']='fake'
  with self.assertRaises(ValueError):self.c['_v12_final61_observed'](Snapshot(),ROWS[4]['path'],a)
 def test_edge_mapping_synthetic(self):
  def row(p):return dict(path=p,bytes=1,sha256='a'*64)
  def rows(s,rs,label,**kw):
   out={}
   for r in rs:need(r['path'] not in out,'duplicate');out[r['path']]=r
   return out
  same=lambda a,b: all(a[k]==b[k] for k in ('path','bytes','sha256'))
  def edges(s,selected,manifest):
   known=list(collect(manifest));need(all(any(same(r,k) for k in known) for r in selected),'undeclared');return rows(s,selected,'')
  ns=extracted(HERE/'combined_adjudication.py',{'_v12_final61_edges'},dict(b=types.SimpleNamespace(need=need,collect_rows=collect),_rows=rows,_same=same,_selected_edges=edges))
  f=ns['_v12_final61_edges'];po={p:row(p) for p in ['p/input','p/reading','p/scope','p/changes']};co={p:row(p) for p in ['c/input','c/reading','c/scope']};comp={'producer_output_lock':row('p/root'),'counter_output_lock':row('c/root')};base={'target':row('target')};src={'source':row('source')};inter={'interface':row('interface')};pi={'target_bases':list(base.values()),'source_inputs':list(src.values()),'interface_bases':list(inter.values())};ci={'input_locks':[comp['producer_output_lock'],*po.values()],'source_inputs':list(src.values())};ai={'direct_P_C_inputs':[comp['producer_output_lock'],comp['counter_output_lock'],*po.values(),*co.values()]}
  args=[None,ai,comp,{'input_lock':po['p/input']},po,pi,{},co,ci,base,src,inter]
  pe,ce=f(*args);self.assertIn('target',pe);self.assertIn('target',ce)
  for mutation in ('missing_c_p_manifest','wrong_target','incomplete_a'):
   aa=copy.deepcopy(args)
   if mutation=='missing_c_p_manifest':aa[8]['input_locks']=[r for r in aa[8]['input_locks'] if r['path']!='p/input']
   if mutation=='wrong_target':aa[5]['target_bases']=[dict(aa[5]['target_bases'][0],sha256='b'*64)]
   if mutation=='incomplete_a':aa[1]['direct_P_C_inputs'].pop()
   with self.subTest(mutation=mutation),self.assertRaises(ValueError):f(*aa)
 def test_unchanged_other_function_ast(self):
  pairs=[('receive_volume.py',REPO.parent/'volume-scope-candidate-20261110/receive_volume.py',{'producer_freeze_fields'}),('pipeline_governance.py',REPO/'scripts/pipeline_governance.py',{'_parse_dossier_subject_sha256'}),('combined_adjudication.py',REPO/'scripts/optimized_translation/combined_adjudication.py',{'prepare_combined_adjudication'})]
  for name,path,changed in pairs:
   old={x.name:ast.dump(x) for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)};new={x.name:ast.dump(x) for x in ast.parse((HERE/name).read_text()).body if isinstance(x,ast.FunctionDef)}
   for key in old:
    if key not in changed:self.assertEqual(old[key],new[key],name+':'+key)
if __name__=='__main__':unittest.main()
