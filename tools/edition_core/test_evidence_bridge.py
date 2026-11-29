import unittest,copy
import test_system_store as fixtures
from session import Session
from core import *
class EvidenceTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.SystemTests();self.f.setUp();self.e=self.f.e;self.s=Session(self.e);self.b=self.s.evidence();self.row=self.f.rows[3];self.i=self.row['target_segment_id']
 def tearDown(self):self.f.tearDown()
 def use(self,relation='confirmed-use'):
  return self.b.adjudicate_use(row_id=self.i,before_sha256=rowsha(self.row),sense='synthetic seal artifact',decision_basis='fixture judgment, not actual literary acceptance',relation=relation)
 def test_subset_glossary_and_target_are_one_experiment(self):
  use=self.use();change=self.b.glossary_change(file='terms.tsv',key='TERM-1',after=dict(self.f.term,en_preferred='Sigil'),confirmed_uses=[use],basis='fixture subset')
  n=dict(self.row,en='The Sigil fell.');p=self.b.plan(patches=[dict(id=self.i,before_sha256=rowsha(self.row),after=n)],reviewed={self.i:rowsha(n)},decision='SYNTHETIC',glossary_changes=[change]);self.e.publish(self.e.prepare(p))
  with self.assertRaises(Pending):Session(self.e)
  s=Session(self.e,True);self.assertIn(b'Sigil',s.english().unsafe_raw_bytes());self.assertIn(b'Sigil',s.glossary('terms.tsv').unsafe_raw_bytes());self.assertTrue(s.descriptor['status']['unknowns'])
 def test_interpretation_cannot_become_confirmed_use(self):
  with self.assertRaises(Pending):self.b.glossary_change(file='terms.tsv',key='TERM-1',after=self.f.term,confirmed_uses=[self.use('interpretive-relation')],basis='not an occurrence')
 def test_empty_is_not_zero_coverage(self):
  with self.assertRaises(Pending):self.b.glossary_change(file='terms.tsv',key='TERM-1',after=self.f.term,confirmed_uses=[],basis='none')
 def test_unproved_complete_is_rejected(self):
  p=self.f.plan();p['glossary_changes'][0]['coverage']['status']='complete'
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_core_rejects_interpretive_claim_even_without_bridge(self):
  p=self.f.plan();p['glossary_changes'][0]['coverage']['confirmed_uses'][0]['relation']='interpretive-relation'
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_stale_semantic_claim_refused(self):
  p=self.f.plan();self.e.publish(self.e.prepare(p));h,state,base,rows,terms,v=self.e.snapshot();p['expected_revision']=h['revision'];p['patches']=[];p['reviewed']={self.i:rowsha(rows[self.i])};p['glossary_changes'][0]['before']=tsv_rows(terms['terms.tsv'])[0]
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_lexical_query_requires_project_evidence_adapter(self):
  with self.assertRaises(Pending):self.b.query('TERM-1')

 def test_domain_locator_must_match_project(self):
  with self.assertRaises(Pending):self.s.evidence(self.e.root)
 def test_malformed_unknown_status_refused_before_write(self):
  p=self.f.plan();p['unknowns']='not a list'
  with self.assertRaises(Pending):self.e.prepare(p)

 def test_context_does_not_alias_frozen_session(self):
  from evidence_locator import EvidenceLocator
  locator=object.__new__(EvidenceLocator);locator.rows=list(self.s._rows.values());locator.byid={r['target_segment_id']:n for n,r in enumerate(locator.rows)}
  c={'id':self.i,'kind':'source_only','source_surfaces':['source1']};packet=locator.context(c)
  saved=self.s.chapter('SU-000001').unsafe_raw_bytes();saved_plain=self.s.english().unsafe_raw_bytes()
  for row in packet['context']:
   row['en']='CORRUPTED';row['zh_critical'].append('CORRUPTED')
  packet['source_surfaces'].append('CORRUPTED')
  self.assertEqual(self.s.chapter('SU-000001').unsafe_raw_bytes(),saved);self.assertEqual(self.s.english().unsafe_raw_bytes(),saved_plain);self.assertEqual(c['source_surfaces'],['source1'])
 def test_noop_inherits_unresolved_experiment(self):
  self.e.publish(self.e.prepare(self.f.plan()));before=Session(self.e,True).descriptor['status']
  for explicit in (False,True):
   h=self.e.snapshot()[0];plan={'expected_revision':h['revision'],'decision':'NOOP','unknowns':[],'experiment':explicit}
   self.e.publish(self.e.prepare(plan));after=Session(self.e,True).descriptor['status']
   self.assertEqual(after['kind'],'experiment');self.assertEqual(after['unknowns'],before['unknowns'])
   with self.assertRaises(Pending):Session(self.e)
 def test_unrelated_edit_preserves_and_unions_unknowns(self):
  self.e.publish(self.e.prepare(self.f.plan()));before=Session(self.e,True).descriptor['status'];h,state,base,rows,terms,v=self.e.snapshot();r=dict(rows[self.i],en='Another experimental sentence.')
  plan={'expected_revision':h['revision'],'decision':'EDIT','experiment':True,'unknowns':['new ambiguity'],'patches':[{'id':self.i,'before_sha256':rowsha(rows[self.i]),'after':r}],'reviewed':{self.i:rowsha(r)}}
  self.e.publish(self.e.prepare(plan));after=Session(self.e,True).descriptor['status'];self.assertEqual(after['unknowns'],before['unknowns']+['new ambiguity'])

 def test_query_domain_packet_cannot_pollute_later_queries(self):
  from evidence_locator import EvidenceLocator
  locator=object.__new__(EvidenceLocator);locator.repo=self.e.repo;locator.rows=list(self.s._rows.values());locator.byid={r['target_segment_id']:n for n,r in enumerate(locator.rows)}
  locator.owners={'TERM-X':{'term_id':'TERM-X','zh':'source1','en_preferred':'Seal'}};locator.aliases=[];locator.items=[];locator.forms=[];locator.dossiers=[];locator.origins=[];locator.precedents=[];locator.sources={}
  first=locator.query('TERM-X');first['definition']['en_preferred']='POLLUTED';first['known_en_surfaces'].append('POLLUTED');first['examples'][0]['context'][0]['en']='POLLUTED'
  second=locator.query('TERM-X');self.assertEqual(second['definition']['en_preferred'],'Seal');self.assertEqual(second['known_en_surfaces'],['Seal']);self.assertEqual(second['candidate_rows'],2)
  self.assertNotIn('POLLUTED',str(second))
