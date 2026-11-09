"""Synthetic complete direct-P/C/A adapter tests, no real literary approval."""
import copy,hashlib,unittest
import mainline_bridge as b
class Fixture(b.Snapshot):
 def __init__(self,operation):
  self.commit='1'*40;self.repo=None;self.cache={};self.refs={};self.read_bytes=0;self.admitted={};self.admission_guards={'仙逆.txt':'2'*40};self.data={}
  def put(path,value):self.data[path]=b.canonical(value);return self.evidence(path)
  target={'schema_version':1,'source_unit_id':'SU-000001','source_critical_sha256':'A'*64,'status':'draft','segments':[{'target_segment_id':'SU-000001-T0001','source_paragraph_ids':['SU-000001-P0001'],'en':'Synthetic old text.'}]}
  if operation['before_present']:target['segments'][0]['notes']=operation['before']
  self.data['仙逆.txt']=b'synthetic source guard'
  base=put('translation/en/units/SU-000001.json',target)
  rows=[]
  for role,identity in [('producer','/root/synthetic_p'),('counter','/root/synthetic_c')]:
   for name in ['output-locks.json','report.json','reading.json','input-locks.json']:
    rows.append(put('fixture/'+role+'/'+name,{'task_id':identity,'role':role,'synthetic':True}))
  change={'path':base['path'],'pointer':'/segments/0/notes','target_segment_id':'SU-000001-T0001','source_paragraph_ids':['SU-000001-P0001'],'source_critical_sha256':'B'*64,**operation}
  delta=put('fixture/changes.json',{'changes':[change]})
  inputs=put('fixture/final/input-locks.json',{'files':rows,'candidate_bases':[base],'source_inputs':[],'interfaces':[]})
  outputs=[inputs,put('fixture/final/adjudication.json',{'synthetic':'accepted exact note operation'}),put('fixture/final/reading.json',{'synthetic':'whole fixture read'})]
  put('fixture/final/output-locks.json',{'status':'completed-final-literary-adjudication; exact selected candidate accepted; not installed','producer_task_id':'/root/synthetic_p','counter_reviewer_task_id':'/root/synthetic_c','adjudicator_task_id':'/root/synthetic_a','author_confirmation':{'confirmed_by':'/root/synthetic_a'},'outputs':outputs,'candidate':{'change_file':delta,'accepted_change_pointers':['/changes/0'],'new_mandatory_revisions':0,'new_local_holds':0}})
 def ref(self,path):
  raw=self.data[path];return hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
 def read(self,path):self.read_bytes+=len(self.data[path]);return self.data[path]
 def unchanged_head(self):pass
class NotesChainTests(unittest.TestCase):
 def operation(self,op='add',bp=False,before=None,ap=True,after='Synthetic note.'):
  return {'op':op,'before_present':bp,'before':before,'after_present':ap,'after':after}
 def check(self,op):
  s=Fixture(op);plan,files=b.prepare_existing_adjudication(s,'fixture/final/output-locks.json');doc=b.strict_json(next(iter(files.values())));self.assertFalse(plan['new_approval']);self.assertFalse(plan['changes'][0]['native_mutation_supported']);return doc['segments'][0]
 def test_complete_chain_adds_absent_note(self):self.assertEqual(self.check(self.operation())['notes'],'Synthetic note.')
 def test_complete_chain_removes_note(self):self.assertNotIn('notes',self.check(self.operation('remove',True,'old',False,None)))
 def test_complete_chain_keeps_empty_as_present(self):self.assertEqual(self.check(self.operation(after=''))['notes'],'')
 def test_complete_chain_replaces_null_exactly(self):self.assertEqual(self.check(self.operation('replace',True,None))['notes'],'Synthetic note.')
 def test_ambiguous_presence_rejected(self):
  op=self.operation();del op['after_present'];s=Fixture(op)
  with self.assertRaises(b.Rejected):b.prepare_existing_adjudication(s,'fixture/final/output-locks.json')
if __name__=='__main__':unittest.main(verbosity=2)
