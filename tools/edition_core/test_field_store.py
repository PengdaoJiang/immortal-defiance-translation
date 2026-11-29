import copy,json
import test_system_store as fixtures
from core import Core as FieldStore
from core import rowsha
class FieldTests(fixtures.SystemTests):
 def setUp(self):
  super().setUp();self.e=FieldStore(self.e.root,self.e.repo)
 def apply_row(self,row):
  h,s,b,rows,t,v=self.e.snapshot();i=row['target_segment_id'];self.e.publish(self.e.prepare(dict(expected_revision=h['revision'],experiment=True,decision='FIELD-FIXTURE',patches=[dict(id=i,before_sha256=rowsha(rows[i]),after=row)],reviewed={i:rowsha(row)})))
 def test_repeated_field_and_revert(self):
  base=copy.deepcopy(self.rows[3]);row=dict(base,en='The Sigil fell.',fixture_extra='x');self.apply_row(row)
  row=dict(base,en='The Rune fell.');self.apply_row(row);self.assertEqual(self.e._test_current_views(True)[1][row['target_segment_id']],row)
  h=self.e.snapshot()[0];state=json.loads(self.e.object_bytes(h['state']));self.assertEqual(len(state['field_edits']),1);self.assertNotIn('zh_critical',state['field_edits'][row['target_segment_id']]['set'])
  self.apply_row(base);h=self.e.snapshot()[0];self.assertEqual(json.loads(self.e.object_bytes(h['state']))['field_edits'],{})
 def test_exact_current_reader(self):
  from session import Session as ReadingSession
  self.e.publish(self.e.prepare(self.plan()));self.assertIn(b'Sigil',ReadingSession(self.e,True).chapter('SU-000001').preview_bytes())

 def test_process_exit_before_after_field_publication(self):
  import subprocess,sys
  code="""import json,sys,os
from pathlib import Path
from core import Core as FieldStore
e=FieldStore(sys.argv[1],sys.argv[2]);p=e.prepare(json.loads(sys.argv[3]));original=os.replace
mode=sys.argv[4]
def switch(src,dst):
 if Path(dst).name=='CURRENT':
  if mode=='before':os._exit(42)
  original(src,dst);os._exit(43)
 return original(src,dst)
os.replace=switch;e.publish(p)
"""
  for mode,revision in [('before',0),('after',1)]:
   result=subprocess.run([sys.executable,'-B','-c',code,str(self.e.root),str(self.e.repo),json.dumps(self.plan()),mode],timeout=20)
   self.assertEqual(result.returncode,42 if mode=='before' else 43);self.assertEqual(self.e._test_current_views(True)[0],revision);self.e.collect_abandoned()
  self.assertEqual(self.e._test_current_views(True)[1]['SU-000001-T0001']['en'],'The Sigil fell.')

 def test_json_types_do_not_collapse(self):
  from core import enc,view_identity
  self.rows[3].update(aux=1,nested={'flag':False,'list':[1,{'x':0}]})
  h=self.e.snapshot()[0];h['base']=self.e._put('base',b''.join((enc(r)+'\n').encode() for r in self.rows));h['status']['view_identity']=view_identity(h);(self.e.root/'CURRENT').write_text(enc(h),encoding='utf-8')
  changed=copy.deepcopy(self.rows[3]);changed.update(aux=True,nested={'flag':0,'list':[1.0,{'x':False}]});self.apply_row(changed)
  actual=self.e._test_current_views(True)[1][changed['target_segment_id']]
  self.assertIs(actual['aux'],True);self.assertIs(type(actual['nested']['flag']),int);self.assertIs(type(actual['nested']['list'][0]),float);self.assertIs(actual['nested']['list'][1]['x'],False)
 def test_type_sensitive_recursive_comparison(self):
  from core import same_json_value
  self.assertFalse(same_json_value(1,True));self.assertFalse(same_json_value({'a':[False]},{'a':[0]}));self.assertFalse(same_json_value(1,1.0));self.assertFalse(same_json_value(-0.0,0.0));self.assertTrue(same_json_value({'a':[True,1,1.0]},{'a':[True,1,1.0]}))

 def test_type_only_change_requires_review_and_dependency_closure(self):
  import hashlib
  from core import enc,view_identity,Pending
  r0=self.rows[3];r1=self.rows[4];r0['aux']=1;digest=hashlib.sha256(b'Note text').hexdigest()
  r0['reader_note_refs']=[dict(after_target_id=r1['target_segment_id'],after_source_ids=r1['source_ids'],reader_sha256=digest)]
  r1['released_reader_notes']=[dict(origins=[dict(target_id=r0['target_segment_id'],source_ids=r0['source_ids'])],reader_sha256=digest,text='Note text')]
  h=self.e.snapshot()[0];h['base']=self.e._put('base',b''.join((enc(r)+'\n').encode() for r in self.rows));h['dependencies']=self.e._put('deps',enc(self.e.graph(self.rows)).encode());h['status']['view_identity']=view_identity(h);(self.e.root/'CURRENT').write_text(enc(h),encoding='utf-8')
  n=copy.deepcopy(r0);n['aux']=True;p=dict(expected_revision=0,decision='TYPE-GATE',patches=[dict(id=r0['target_segment_id'],before_sha256=rowsha(r0),after=n)],reviewed={})
  with self.assertRaises(Pending):self.e.prepare(p)
  p['reviewed'][r0['target_segment_id']]=rowsha(n)
  with self.assertRaises(Pending):self.e.prepare(p)
  p['reviewed'][r1['target_segment_id']]=rowsha(r1);prepared=self.e.prepare(p)
  self.assertEqual(prepared['changed_rows'],1);self.assertEqual(prepared['closure'],2);self.e.publish(prepared);self.assertIs(self.e._test_current_views(True)[1][r0['target_segment_id']]['aux'],True)
