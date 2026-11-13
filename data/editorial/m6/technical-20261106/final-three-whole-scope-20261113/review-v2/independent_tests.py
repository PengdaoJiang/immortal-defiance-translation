"""Finite original-metadata parser and synthetic mutation tests; no prepare/QA.
Non-metadata target/source identities are compared as reference rows, NOT re-read
or newly certified. Existing runtime Snapshot remains responsible for their bytes.
"""
import ast,copy,hashlib,importlib.util,json,pathlib,re,types,unittest
HERE=pathlib.Path(__file__).resolve().parent;P=HERE.parent/'producer-v2';ROOT=P.parents[5]
spec=importlib.util.spec_from_file_location('factories',P/'test_parsers.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class Metadata:
 def __init__(self):self.raw=dict(f.RAW);self.refs=[]
 def verify(self,row):
  self.refs.append(row)
  if row['path'] in self.raw:
   b=self.raw[row['path']];f.need(len(b)==row['bytes'] and hashlib.sha256(b).hexdigest().lower()==row['sha256'].lower(),'original metadata hash')
 def doc(self,path):return json.loads(self.raw[path])
 def ref(self,path):
  values={x['git_blob'] for raw in self.raw.values() for x in f.collect(json.loads(raw)) if x['path']==path and 'git_blob' in x}
  f.need(len(values)==1,'conflicting/missing explicitly selected Git identity');return next(iter(values))
def safe(p):
 f.need(isinstance(p,str) and not p.startswith('/') and all(x not in ('','.','..') for x in p.split('/')),'path');return p

def combined():
 ns=dict(b=types.SimpleNamespace(need=f.need,safe_path=safe,collect_rows=f.collect,OID=re.compile('[0-9a-f]{40}\\Z')),re=re,HEX64=re.compile('[0-9a-fA-F]{64}\\Z'),COUNTER_TASK_ID=re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f-]{36})\Z'),V12_FINAL61_PINS=f.PINS)
 return f.extracted(P/'combined_adjudication.py',{'_rows','_same','_id','_role','_counter_lock_id','_counter_producer','_selected_edges','_v12_final61_observed','_v12_final61_edges'},ns)
def args(ns,s):
 a=s.doc(f.ROWS[4]['path']);ai=s.doc(f.ROWS[5]['path']);c=a['candidate']['components'][0]
 p,po,pi=ns['_role'](s,c['producer_output_lock'],c['producer_task_id'],'producer_task_id')
 q,qo,qi=ns['_role'](s,c['counter_output_lock'],c['counter_reviewer_task_id'],'counter_reviewer_task_id')
 ns['_counter_producer'](s,q,c['producer_task_id'],c['producer_output_lock'])
 groups=[ns['_rows'](s,ai[k],k) for k in ('target_bases','source_inputs','interfaces')]
 return [s,ai,c,p,po,pi,q,qo,qi,*groups]
class Tests(unittest.TestCase):
 def test_frozen_all_members_and_original_six_hashes(self):
  raw=(P/'FROZEN.json').read_bytes();self.assertEqual(len(raw),1769);self.assertEqual(hashlib.sha256(raw).hexdigest(),'ce5bd89d8b5cd9b2c6bc6e5cccac5a321f39297df31717da65f527095dd65643')
  for e in json.loads(raw)['files']:
   b=(P/e['path']).read_bytes();self.assertEqual(len(b),e['bytes']);self.assertEqual(hashlib.sha256(b).hexdigest(),e['sha256'])
  s=Metadata();ns=combined();self.assertTrue(ns['_v12_final61_observed'](s,f.ROWS[4]['path'],f.A))
 def test_actual_finite_metadata_role_and_edge_mapping(self):
  s=Metadata();ns=combined();aa=args(ns,s);pe,ce=ns['_v12_final61_edges'](*aa)
  self.assertEqual(len(aa[-3]),207);self.assertEqual(len(aa[4]),4);self.assertEqual(len(aa[7]),3)
  self.assertTrue(set(aa[-3])<=set(pe)&set(ce));self.assertTrue(set(aa[-1])<=set(pe)&set(ce))
 def test_actual_edge_mutations_fail_without_target_reads(self):
  for mode in ('C-manifest','P-target','A-child','C-source','P-interface','C-root'):
   ns=combined();s=Metadata();aa=args(ns,s)
   if mode=='C-manifest':aa[8]['input_locks']=[r for r in aa[8]['input_locks'] if r['path']!=aa[3]['input_lock']['path']]
   if mode=='P-target':aa[5]['target_bases'][0]=dict(aa[5]['target_bases'][0],sha256='0'*64)
   if mode=='A-child':aa[1]['direct_P_C_inputs'].pop()
   if mode=='C-source':aa[8]['source_inputs'][0]=dict(aa[8]['source_inputs'][0],sha256='0'*64)
   if mode=='P-interface':aa[5]['interface_bases'][0]=dict(aa[5]['interface_bases'][0],sha256='0'*64)
   if mode=='C-root':aa[2]['counter_output_lock']=dict(aa[2]['counter_output_lock'],sha256='0'*64)
   with self.subTest(mode=mode),self.assertRaises(ValueError):ns['_v12_final61_edges'](*aa)
 def test_actual_wrapper_and_receipt_parser_agree_without_fabrication(self):
  g=f.extracted(P/'pipeline_governance.py',{'_v12_p61_observed_subject','_parse_dossier_subject_sha256'},dict(json=json,hashlib=hashlib,re=re,Any=object))
  w=f.extracted(P/'receive_volume.py',{'producer_freeze_fields'},dict(json=json,need=f.need))
  result=w['producer_freeze_fields'](f.P,types.SimpleNamespace(**g),f.P['producer_task_id'])
  self.assertEqual(result,(f.P['first_frozen_at_utc'],f.P['current_installed_subject_sha256'],f.P['candidate_subject_sha256']))
  for producer in ('/root/other',):
   with self.assertRaises(ValueError):w['producer_freeze_fields'](f.P,types.SimpleNamespace(**g),producer)
 def test_actual_A_annotation_is_nonzero_and_exact_not_retention(self):
  a=f.A;c=a['candidate']['components'];self.assertEqual(len(c),1);c=c[0]
  self.assertEqual(c['retained_scope']['target_bases_reference'],a['input_lock']['path']+'#/target_bases')
  self.assertEqual(c['accepted_change_pointers'],['/changes/'+str(i) for i in range(61)])
 def test_exact_61_delta_structural_envelope_and_base_reference_binding(self):
  a=f.A;component=a['candidate']['components'][0];row=component['change_file'];raw=(ROOT/row['path']).read_bytes()
  self.assertEqual(len(raw),row['bytes']);self.assertEqual(hashlib.sha256(raw).hexdigest(),row['sha256'])
  d=json.loads(raw);self.assertEqual(d['change_count'],61);self.assertEqual(len(d['changes']),61)
  ns=combined();ns=f.extracted(P/'combined_adjudication.py',{'_nested_base_view','_flat_patch_view'},ns)
  bases={r['path']:r for r in json.loads(f.RAW[f.ROWS[1]['path']])['target_bases']};seen=set();notes=[];en=[]
  for change in d['changes']:
   c=ns['_flat_patch_view'](ns['_nested_base_view'](change,d['base_git_revision']),d['base_git_revision'])
   self.assertEqual(c,change);self.assertEqual(c['producer_task_id'],component['producer_task_id']);self.assertEqual(c['base_git_revision'],d['base_git_revision'])
   identity=bases[c['path']];self.assertEqual(c['base_file_bytes'],identity['bytes']);self.assertEqual(c['base_file_sha256'].lower(),identity['sha256'].lower());self.assertEqual(c['base_git_blob'],identity['git_blob'])
   key=(c['path'],c['pointer']);self.assertNotIn(key,seen);seen.add(key)
   self.assertEqual(c['op'],'replace');self.assertIs(c['before_present'],True);self.assertIs(c['after_present'],True)
   self.assertIsInstance(c['before'],str);self.assertIsInstance(c['after'],str);self.assertNotEqual(c['before'],c['after'])
   (notes if c['pointer'].endswith('/notes') else en).append(key)
  self.assertEqual(len(en),60);self.assertEqual(notes,[('translation/en/units/SU-001787.json','/segments/11/notes')])
 def test_wrong_A_path_cannot_trigger_new_branch(self):
  ns=combined();s=Metadata();self.assertFalse(ns['_v12_final61_observed'](s,'elsewhere.json',f.A));self.assertEqual(s.refs,[])
if __name__=='__main__':unittest.main(verbosity=2)
