import unittest,copy
import test_system_store as fixtures
from core import *
from session import Session
class LocalQuestionTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.SystemTests();self.f.setUp();self.e=self.f.e;self.i=self.f.rows[3]['target_segment_id']
 def tearDown(self):self.f.tearDown()
 def open(self):
  h,st,b,rs,t,v=self.e.snapshot()
  p={'expected_revision':h['revision'],'decision':'SYNTHETIC OPEN','experiment':True,'unknowns':['All-project semantic coverage remains unknown'],'reviewed':{self.i:rowsha(rs[self.i])},'open_local_questions':[{'id':'q1','kind':'local-judgment','question':'Is this local target rendering to be retained?','ids':[self.i]}]}
  self.e.publish(self.e.prepare(p))
 def resolution(self):
  h,st,b,rs,t,v=self.e.snapshot();r=rs[self.i];quote=r['zh_critical'][0]
  return {'expected_revision':h['revision'],'decision':'SYNTHETIC LOCAL JUDGMENT','experiment':True,'reviewed':{self.i:rowsha(r)},'resolve_local_questions':[{'id':'q1','view_identity':view_identity(h),'ids':[self.i],'decision_basis':'Synthetic caller judgment only, no authentic acceptance','disposition':'retain','evidence':[{'id':self.i,'field':'zh_critical','quote':quote,'row_sha256':rowsha(r),'quote_sha256':sha(quote.encode())}]}]}
 def test_local_resolution_preserves_global_unknown_and_experiment(self):
  self.open();self.e.publish(self.e.prepare(self.resolution()));s=Session(self.e,True);self.assertEqual(s.descriptor['status']['unknowns'],['All-project semantic coverage remains unknown']);self.assertEqual(s.descriptor['status']['kind'],'experiment')
  with self.assertRaises(Pending):Session(self.e)
 def test_stale_view_rejected(self):
  self.open();p=self.resolution();p['resolve_local_questions'][0]['view_identity']='bad'
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_fake_quote_rejected(self):
  self.open();p=self.resolution();p['resolve_local_questions'][0]['evidence'][0]['quote']='not present'
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_missing_scope_evidence_and_review_rejected(self):
  self.open();p=self.resolution();p['reviewed']={}
  with self.assertRaises(Pending):self.e.prepare(p)
  p=self.resolution();p['resolve_local_questions'][0]['evidence']=[]
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_conflicts_and_complete_claim_rejected(self):
  self.open()
  for key,value in [('conflicts',['unsettled']),('scope_complete',True),('accepted',True),('coverage','complete')]:
   p=self.resolution();p['resolve_local_questions'][0][key]=value
   with self.assertRaises(Pending):self.e.prepare(p)
 def test_cannot_resolve_arbitrary_legacy_unknown(self):
  self.open();p=self.resolution();p['resolve_local_questions'][0]['id']='All-project semantic coverage remains unknown'
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_revise_binds_before_evidence_and_after_review(self):
  self.open();p=self.resolution();h,st,b,rs,t,v=self.e.snapshot();new=dict(rs[self.i],en='Revised experimental target.');p['patches']=[{'id':self.i,'before_sha256':rowsha(rs[self.i]),'after':new}];p['reviewed'][self.i]=rowsha(new);p['resolve_local_questions'][0]['disposition']='revise';self.e.publish(self.e.prepare(p));state=self.e.snapshot()[1]
  self.assertEqual(state['local_questions']['q1']['resolution']['result_row_hashes'][self.i],rowsha(new))
 def test_later_edit_reopens_resolved_question(self):
  self.open();self.e.publish(self.e.prepare(self.resolution()));h,st,b,rs,t,v=self.e.snapshot();new=dict(rs[self.i],en='New unjudged edit.');p={'expected_revision':h['revision'],'decision':'EDIT','patches':[{'id':self.i,'before_sha256':rowsha(rs[self.i]),'after':new}],'reviewed':{self.i:rowsha(new)}};self.e.publish(self.e.prepare(p));s=Session(self.e,True)
  self.assertIn('local-question:q1',s.descriptor['status']['unknowns'])
 def test_cannot_inject_managed_marker(self):
  with self.assertRaises(Pending):self.e.prepare({'expected_revision':0,'decision':'BAD','experiment':True,'unknowns':['local-question:fake']})

 def test_dependency_expansion_reopens_local_judgment(self):
  from local_questions import apply_questions
  self.open();self.e.publish(self.e.prepare(self.resolution()));h,state,base,rows,t,v=self.e.snapshot();other=self.f.rows[4]['target_segment_id'];graph={self.i:[other],other:[self.i]}
  unknowns=apply_questions(state,{'experiment':True},h,rows,rows,graph,{},list(h['status']['unknowns']),{other},True)
  self.assertIn('local-question:q1',unknowns);self.assertEqual(set(state['local_questions']['q1']['row_basis']),{self.i,other})
 def test_stale_basis_cannot_be_resolved(self):
  self.open();h,st,b,rows,t,v=self.e.snapshot();r=dict(rows[self.i],en='Changed without resolving');self.e.publish(self.e.prepare({'expected_revision':h['revision'],'decision':'OTHER EDIT','patches':[{'id':self.i,'before_sha256':rowsha(rows[self.i]),'after':r}],'reviewed':{self.i:rowsha(r)}}))
  with self.assertRaises(Conflict):self.e.prepare(self.resolution())
