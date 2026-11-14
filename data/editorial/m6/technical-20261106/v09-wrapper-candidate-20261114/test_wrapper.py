import importlib.util,pathlib,json,copy,hashlib,unittest,types,ast,tempfile
HERE=pathlib.Path(__file__).resolve().parent;R=HERE.parents[4]
spec=importlib.util.spec_from_file_location('wrapper_candidate',HERE/'receive_volume.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def digest(b):return hashlib.sha256(b).hexdigest()
class Metadata:
 def __init__(self):self.reads=[]
 def read(self,p):
  assert not p.startswith(('translation/','source/')), 'metadata fixture reached payload'
  self.reads.append(p);return (R/p).read_bytes()
 def doc(self,p):return m.js(self.read(p))
 def verify(self,x):
  b=self.read(x['path']);assert len(b)==x['bytes'] and digest(b)==x['sha256']
 def ref(self,p):
  b=self.read(p);return hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()
s=Metadata();roots=[s.doc(p) for p in m.V09_ROLE_PATHS];objects=s.doc(m.V09_ROLE_PATHS[0].replace('output-locks.json','changes.json'))['changes'];sel=s.doc(m.V09_RETENTION['path'])
roles=[]
for p,r in zip(m.V09_ROLE_PATHS,roots):
 def row(p):
  b=s.read(p);return {'path':p,'bytes':len(b),'sha256':digest(b),'git_blob':s.ref(p)}
 roles.append({'task_id':r.get('producer_task_id') if r['role'].startswith('actual whole') else r.get('reviewer_task_id',r.get('adjudicator_task_id')), 'output_lock':row(p),'input_lock':row(p.replace('output-locks.json','input-locks.json'))})
# Explicit real task identities, not inferred from proposal role prose.
roles[0]['task_id']=roots[0]['producer_task_id'];roles[1]['task_id']=roots[1]['reviewer_task_id'];roles[2]['task_id']=roots[2]['adjudicator_task_id']
supers=[];newmap={(x['path'],x['pointer']):x for x in objects}
for row in sel['fields']:
 if (row['path'],row['pointer']) in newmap:
  supers.append({'delta_path':row['delta']['path'],'change_index':int(row['delta_pointer'].rsplit('/',1)[1]),'a_output_path':m.V09_ROLE_PATHS[2].replace('output-locks.json','adjudication.md'),'excerpt':m.V09_ACCEPT_EXCERPT})
contract={'format':m.CONTRACT_FORMAT,'formal_writer_task_id':m.WRITER,'head':'0'*40,'pipeline_code':{'scripts_tree':'1'*40,'source_files':1,'source_bytes':1},'scope':s.doc(roles[0]['input_lock']['path'])['scope'],'counts':{'units':345,'paragraphs':19134,'changed_en':95,'changed_unit_notes':7,'changed_unit_files':67,'present_segment_notes':302,'missing_segment_notes':18832,'retained_installed_afters':381},'base_subject_sha256':m.V09_BASE,'final_subject_sha256':m.V09_FINAL,'roles':roles,'receipt_ids':['RCP-20261114-0001','RCP-20261114-0002','RCP-20261114-0003'],'created_at':'2026-11-14T01:00:00+00:00','contexts':['full-context']*3,'stage_notes':'test only','receipt_notes':['test']*3,'retained_selection':m.V09_SELECTOR,'superseded_afters':supers}
m.configure(contract)
def fixtures():
 # Synthetic scope, not a read or QA of real source/current target. Real selected
 # old/current proposal strings are available only through bounded metadata.
 docs=[{'source_unit_id':u,'source_critical_sha256':'F'*64,'status':'draft','chapter_title_en':'synthetic title','notes':'synthetic notes','segments':[]} for u in m.UNIT_IDS]
 def ensure(path,pointer):
  d=docs[m.UNIT_PATHS.index(path)]
  if pointer.startswith('/segments/'):
   n=int(pointer.split('/')[2])
   while len(d['segments'])<=n:
    k=len(d['segments'])+1;d['segments'].append({'target_segment_id':d['source_unit_id']+'-T%04d'%k,'source_paragraph_ids':[d['source_unit_id']+'-P%04d'%k],'en':'synthetic unchanged'})
  return d
 def put(d,pointer,val):
  if pointer.startswith('/segments/'):
   z=pointer.split('/');d['segments'][int(z[2])][z[3]]=val
  else:d[pointer[1:]]=val
 for x in sel['fields']:put(ensure(x['path'],x['pointer']),x['pointer'],x['after'])
 for x in objects:put(ensure(x['path'],x['pointer']),x['pointer'],x['before'])
 lit=copy.deepcopy(docs);plan=[];patches={}
 for x in objects:
  d=lit[m.UNIT_PATHS.index(x['path'])];put(d,x['pointer'],x['after']);kind='unit_notes' if x['pointer']=='/notes' else 'en'
  z={'path':x['path'],'pointer':x['pointer'],'operation':'replace','field_kind':kind,'before_present':True,'after_present':True,'before_sha256':digest(x['before'].encode()),'after_sha256':digest(x['after'].encode())}
  if kind=='en':
   q=d['segments'][int(x['pointer'].split('/')[2])];z.update(target=q['target_segment_id'],source_ids=q['source_paragraph_ids'])
  else:z.update(source_unit_id=d['source_unit_id'],target=d['source_unit_id'],source_ids=[p for q in d['segments'] for p in q['source_paragraph_ids']],source_unit_critical_sha256=d['source_critical_sha256'],attachment=m.V09_UNIT_NOTES[(x['path'],x['pointer'])]['attachment'])
  plan.append(z);patches[x['path']]=b'synthetic'
 return docs,lit,plan,patches
class Tests(unittest.TestCase):
 def setUp(self):m.configure(copy.deepcopy(contract));self.b,self.l,self.p,self.z=fixtures()
 def test_actual_metadata_roles(self):self.assertTrue(m.v09_verify_roles(Metadata(),roots));self.assertEqual(m.producer_freeze_fields(roots[0],None,roles[0]['task_id'])[2],m.V09_FINAL)
 def test_modified_root_rejected(self):
  r=copy.deepcopy(roots);r[2]['counts']['changed_fields']=101
  with self.assertRaises(RuntimeError):m.v09_verify_roles(Metadata(),r)
 def test_metadata_target_hard_boundary(self):
  q=Metadata();m.v09_verify_roles(q,roots)
  self.assertFalse(any(x.startswith('translation/') for x in q.reads))
  with self.assertRaises(AssertionError):q.read('translation/en/units/SU-001123.json')
 def test_actual_prepare_metadata_prefix(self):
  # Execute exact modified prepare statements only BEFORE the combined-reader
  # call. Snapshot is hard metadata-only; no source/target/QA or output writes.
  tree=ast.parse((HERE/'receive_volume.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='prepare')
  stop=next(i for i,x in enumerate(fn.body) if isinstance(x,ast.Assign) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Attribute) and x.value.func.attr=='prepare_combined_adjudication')
  fn=copy.deepcopy(fn);fn.body=fn.body[:stop]+[ast.Return(value=ast.Constant(value=True))];ns=dict(m.__dict__)
  q=Metadata();q.unchanged_head=lambda:None
  def verify_files(root,**kw):
   for row in root['files']:q.verify(row)
  ns['status_check']=lambda snapshot:None
  ns['load_pipeline']=lambda repo:(None,types.SimpleNamespace(verify_handoff_files=verify_files))
  exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'exact-metadata-prefix','exec'),ns)
  args=types.SimpleNamespace(head=contract['head'],created_at=contract['created_at'])
  with tempfile.TemporaryDirectory() as t:
   out=pathlib.Path(t)/'must-not-be-created'
   self.assertTrue(ns['prepare'](args,R,out,(types.SimpleNamespace(Snapshot=lambda *a:q),None,None,lambda snapshot:contract['pipeline_code'])))
   self.assertFalse(out.exists())
 def test_unrelated_function_asts_unchanged(self):
  old=pathlib.Path(json.loads((HERE/'BASE.json').read_text())['path']).read_text();new=(HERE/'receive_volume.py').read_text()
  funcs=lambda s:{x.name:ast.dump(x,include_attributes=False) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a,b=funcs(old),funcs(new);allowed={'configure','census','verify_retained_afters','producer_freeze_fields','prepare'}
  self.assertEqual({k for k in a if a[k]!=b[k]},allowed)
 def test_census_real_addresses_synthetic_docs(self):m.census(self.b,self.l,self.p,self.z)
 def test_segment_note_cannot_change(self):
  next(d for d in self.l if d['segments'])['segments'][0]['notes']='bad'
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_title_cannot_change(self):
  self.l[0]['chapter_title_en']='bad'
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_source_anchor_cannot_change(self):
  self.p[0]['source_ids']=['fake']
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_note_attachment_exact(self):
  n=next(x for x in self.p if x['field_kind']=='unit_notes');n['attachment']=dict(n['attachment'],sha256='0'*64)
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_note_cannot_omit_prefix(self):
  n=next(x for x in self.p if x['field_kind']=='unit_notes');self.l[m.UNIT_PATHS.index(n['path'])]['notes']='changed'
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_note_whole_unit_anchor_not_single(self):
  n=next(x for x in self.p if x['field_kind']=='unit_notes');n['source_ids']=['fake']
  with self.assertRaises(RuntimeError):m.census(self.b,self.l,self.p,self.z)
 def test_exact_retention(self):m.v09_retained(Metadata(),R,self.b,self.l,self.p,roots[2])
 def test_unselected_old_after_cannot_change(self):
  x=next(x for x in sel['fields'] if (x['path'],x['pointer']) not in newmap and x['field_kind']=='en');self.l[m.UNIT_PATHS.index(x['path'])]['segments'][int(x['pointer'].split('/')[2])]['en']='bad'
  with self.assertRaises(RuntimeError):m.v09_retained(Metadata(),R,self.b,self.l,self.p,roots[2])
 def test_non_en_retention_protected(self):
  x=next(x for x in sel['fields'] if x['field_kind']=='notes');self.l[m.UNIT_PATHS.index(x['path'])]['segments'][int(x['pointer'].split('/')[2])]['notes']='bad'
  with self.assertRaises(RuntimeError):m.v09_retained(Metadata(),R,self.b,self.l,self.p,roots[2])
 def test_missing_supersession(self):
  m.CONTRACT['superseded_afters']=m.CONTRACT['superseded_afters'][:-1]
  with self.assertRaises(RuntimeError):m.v09_retained(Metadata(),R,self.b,self.l,self.p,roots[2])
 def test_alien_volume_contract(self):
  c=copy.deepcopy(contract);c['roles'][2]['output_lock']['path']='data/editorial/m6/v09/alien/output-locks.json';c['roles'][2]['input_lock']['path']='data/editorial/m6/v09/alien/input-locks.json'
  with self.assertRaises(RuntimeError):m.configure(c)
if __name__=='__main__':unittest.main(verbosity=2)
