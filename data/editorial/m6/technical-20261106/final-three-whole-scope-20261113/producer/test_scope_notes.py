"""Isolated AST-extracted contract/census tests; no project import or real QA."""
import ast,copy,hashlib,json,pathlib,re,unittest
from datetime import datetime,timezone
HERE=pathlib.Path(__file__).resolve().parent
# Exact explicit base location; no repository or historical search.
BASE=pathlib.Path('[historical staging path omitted]')
old=ast.parse(BASE.read_bytes());new=ast.parse((HERE/'receive_volume.py').read_bytes())
def namespace(tree):
 env={'copy':copy,'hashlib':hashlib,'re':re,'datetime':datetime,'timezone':timezone,'Path':pathlib.Path}
 names={'WRITER','CONTRACT_FORMAT','STATUS','CONTROL','REGISTRY','CONTRACT','FINAL_WHOLE_SCOPES','EXISTING_NOTE_REPLACEMENTS'}
 funcs={'need','sha','strict_count','check_row','configure','census','census_existing_note'}
 for n in tree.body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in n.targets):exec(compile(ast.Module(body=[n],type_ignores=[]),'<constants-only>','exec'),env)
  if isinstance(n,ast.FunctionDef) and n.name in funcs:exec(compile(ast.Module(body=[n],type_ignores=[]),'<isolated-census>','exec'),env)
 return env

def contract(env,volume):
 a,b,paras={'V02':(57,125,3541),'V09':(1123,1467,19134),'V11':(1604,1784,9999),'V12':(1785,1991,11717)}[volume]
 counts=dict(units=b-a+1,paragraphs=paras,changed_en=1,changed_unit_files=1,present_segment_notes=1,missing_segment_notes=paras-1,retained_installed_afters=0)
 if volume in ('V11','V12'):counts['changed_segment_notes']=1
 roles=[]
 for i in range(3):
  roles.append({'task_id':'/root/toy_'+str(i),**{kind:{'path':'toy/'+str(i)+'/'+kind.replace('_','-')+'s.json','bytes':1,'sha256':'a'*64,'git_blob':'b'*40} for kind in ('output_lock','input_lock')}})
 return {'format':env['CONTRACT_FORMAT'],'formal_writer_task_id':env['WRITER'],'head':'a'*40,
  'pipeline_code':{'scripts_tree':'b'*40,'source_files':1,'source_bytes':1},'scope':{'scope_id':'TR-'+volume,'kind':'volume','volume_id':volume,'source_unit_ids':['SU-%06d'%i for i in range(a,b+1)]},'counts':counts,'base_subject_sha256':'A'*64,'final_subject_sha256':'B'*64,'roles':roles,'receipt_ids':['RCP-20261113-9001','RCP-20261113-9002','RCP-20261113-9003'],'created_at':'2026-11-13T00:00:00Z','contexts':['isolated-context','isolated-context','full-context'],'stage_notes':'TOY ONLY','receipt_notes':['TOY']*3,'retained_selection':{'role_input_index':2,'pointer':'/toy'},'superseded_afters':[]}

def toy_census(volume='V12'):
 env=namespace(new);path,ptr,tid,pid=env['EXISTING_NOTE_REPLACEMENTS'][volume];uid=path.rsplit('/',1)[1][:-5];n=int(ptr.split('/')[2])+1
 base={'source_unit_id':uid,'chapter_title_en':'TOY','notes':'unit note','status':'draft','segments':[{'target_segment_id':uid+'-T%04d'%(i+1),'source_paragraph_ids':[uid+'-P%04d'%(i+1)],'en':'old EN'} for i in range(n)]}
 base['segments'][-1]['notes']='完整旧注\nall previous clauses';after=copy.deepcopy(base)
 after['segments'][-1]['notes']='完整新注\nall revised clauses';after['segments'][0]['en']='new EN'
 def change(field,index):
  return {'path':path,'pointer':'/segments/%d/%s'%(index,field),'field_kind':field,'operation':'replace','before_present':True,'after_present':True,'target':base['segments'][index]['target_segment_id'],'source_ids':base['segments'][index]['source_paragraph_ids'],'before_sha256':env['sha'](base['segments'][index][field].encode()),'after_sha256':env['sha'](after['segments'][index][field].encode())}
 changes=[change('en',0),change('notes',n-1)]
 env.update(VOLUME_ID=volume,UNIT_PATHS=[path],COUNTS={'units':1,'changed_en':1,'changed_segment_notes':1,'changed_unit_files':1})
 return env,[base],[after],changes,{path:b'toy candidate bytes'}

class Tests(unittest.TestCase):
 def test_base_exact_identity(self):self.assertEqual(hashlib.sha256(BASE.read_bytes()).hexdigest(),'4f276cf979094115e3c34038cf680c772d46a446d805f9cbc631b41045ebd94a')
 def test_new_scopes_exact(self):
  for v in ('V09','V11','V12'):
   env=namespace(new);env['configure'](contract(env,v))
   self.assertEqual(env['VOLUME_ID'],v)
 def test_legacy_contract_unchanged(self):
  a,b=namespace(old),namespace(new);c=contract(a,'V02');a['configure'](c);b['configure'](c)
  for name in ('CONTRACT','UNIT_IDS','UNIT_PATHS','COUNTS','ALLOW','ROLE_IDS','ROLE_PATHS'):self.assertEqual(a[name],b[name])
 def test_exact_new_scope_boundaries(self):
  for v in ('V09','V11','V12'):
   env=namespace(new);c=contract(env,v);c['scope']['source_unit_ids']=['SU-%06d'%(int(x[3:])+1) for x in c['scope']['source_unit_ids']]
   with self.assertRaises(RuntimeError):env['configure'](c)
 def test_bad_new_paragraph_count(self):
  env=namespace(new);c=contract(env,'V12');c['counts']['paragraphs']+=1;c['counts']['missing_segment_notes']+=1
  with self.assertRaises(RuntimeError):env['configure'](c)
 def test_notes_count_exact_only_scopes(self):
  for value in (0,2,True,None):
   env=namespace(new);c=contract(env,'V11');c['counts']['changed_segment_notes']=value
   with self.assertRaises(RuntimeError):env['configure'](c)
  for v in ('V02','V09'):
   env=namespace(new);c=contract(env,v);c['counts']['changed_segment_notes']=1
   with self.assertRaises(RuntimeError):env['configure'](c)
 def test_distinct_role_guard_kept(self):
  env=namespace(new);c=contract(env,'V12');c['roles'][1]['task_id']=c['roles'][0]['task_id']
  with self.assertRaises(RuntimeError):env['configure'](c)
 def test_each_exact_note_and_en_pass(self):
  for v in ('V11','V12'):
   env,*args=toy_census(v);env['census'](*args)
 def test_add_delete_null_rejected(self):
  for kind in ('add','delete','null-before','null-after'):
   env,b,a,c,p=toy_census()
   if kind=='add':del b[0]['segments'][-1]['notes'];c[-1]['before_present']=False;c[-1]['operation']='add'
   if kind=='delete':del a[0]['segments'][-1]['notes'];c[-1]['after_present']=False;c[-1]['operation']='delete'
   if kind=='null-before':b[0]['segments'][-1]['notes']=None
   if kind=='null-after':a[0]['segments'][-1]['notes']=None
   with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_wrong_pointer_target_source_hash(self):
  for field,value in [('pointer','/segments/10/notes'),('target','wrong'),('source_ids',['wrong']),('before_sha256','0'*64),('after_sha256','0'*64),('field_kind','unit_notes')]:
   env,b,a,c,p=toy_census();c[-1][field]=value
   with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_other_notes_or_unit_notes_change_rejected(self):
  for kind in ('other-note','unit-note','title','status','source-binding'):
   env,b,a,c,p=toy_census()
   if kind=='other-note':a[0]['segments'][0]['notes']='unapproved add'
   if kind=='unit-note':a[0]['notes']='new whole unit note'
   if kind=='title':a[0]['chapter_title_en']='new title'
   if kind=='status':a[0]['status']='approved'
   if kind=='source-binding':a[0]['segments'][-1]['source_paragraph_ids']=['wrong']
   with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_duplicate_unselected_or_missing_notes_change_rejected(self):
  for mode in ('duplicate','unselected','unchanged','wrong-payload','wrong-count'):
   env,b,a,c,p=toy_census()
   if mode=='duplicate':c.append(copy.deepcopy(c[-1]))
   if mode=='unselected':c.pop()
   if mode=='unchanged':a[0]['segments'][-1]['notes']=b[0]['segments'][-1]['notes']
   if mode=='wrong-payload':p={}
   if mode=='wrong-count':env['COUNTS']['changed_en']=2
   with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_missing_and_empty_notes_distinct(self):
  env,b,a,c,p=toy_census();b[0]['segments'][0]['notes']='';a[0]['segments'][0]['notes']='';env['census'](b,a,c,p)
  del a[0]['segments'][0]['notes']
  with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_legacy_en_only_rejects_note(self):
  env,b,a,c,p=toy_census();env['VOLUME_ID']='V09'
  with self.assertRaises(RuntimeError):env['census'](b,a,c,p)
 def test_all_other_functions_AST_identical(self):
  a={n.name:ast.dump(n) for n in old.body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in new.body if isinstance(n,ast.FunctionDef)}
  self.assertEqual(set(b)-set(a),{'census_existing_note'})
  self.assertEqual({n for n in a if a[n]!=b[n]},{'configure','census'})
  # Includes actual prepare/apply, guards, full role proof and retained-after logic.
 def test_original_census_body_retained_after_dispatch(self):
  a=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='census')
  b=copy.deepcopy(next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='census'))
  del b.body[1]  # Remove only the new bounded dispatch after original docstring.
  self.assertEqual(ast.dump(a),ast.dump(b))
if __name__=='__main__':unittest.main(verbosity=2)
