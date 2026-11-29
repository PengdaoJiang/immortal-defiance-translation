import unittest,tempfile,json,copy,hashlib
from pathlib import Path
from core import Core as SystemStore,Conflict,Pending,enc,rowsha,tsv_bytes,tsv_rows,view_identity
class SystemTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.e=SystemStore(Path(self.t.name)/'store',Path(self.t.name)/'fixture-project');self.e.root.mkdir()
  self.rows=[dict(kind='metadata',target_segment_id='META-EN-T0001',source_ids=['PT-1'],zh_critical=['title'],en='Title'),dict(kind='metadata',target_segment_id='META-EN-T0002',source_ids=['V01-H'],zh_critical=['volume'],en='Volume One'),dict(kind='chapter-heading',target_segment_id='SU-000001-H',source_ids=['SU-000001'],zh_critical=['chapter'],en='Chapter 1'),dict(kind='paragraph',target_segment_id='SU-000001-T0001',source_ids=['s1'],zh_critical=['source1'],en='The Seal fell.'),dict(kind='paragraph',target_segment_id='SU-000001-T0002',source_ids=['s2'],zh_critical=['source2'],en='Seal the gate.')]
  self.term={'term_id':'TERM-1','en_preferred':'Seal','status':'approved'};gloss=tsv_bytes([self.term]);v={'SU-000001':'V01'}
  h=dict(revision=0,base=self.e._put('base',b''.join((enc(r)+'\n').encode() for r in self.rows)),state=self.e._put('state',enc({'edits':{},'corrections':{}}).encode()),glossaries={'terms.tsv':self.e._put('terms',gloss)},plain=self.e._put('english',self.e.plain(self.rows,v)),volumes=self.e._put('volumes',enc(self.e.adapter_metadata(v)).encode()),dependencies=self.e._put('deps',b'{}'))
  h['status']={'kind':'imported-frozen-baseline','literarily_accepted':'inherited-not-newly-adjudicated','unknowns':[],'view_identity':view_identity(h)}
  self.e._write('CURRENT',enc(h).encode())
 def tearDown(self):self.t.cleanup()
 def plan(self):
  r=self.rows[3];n=dict(r,en='The Sigil fell.');return dict(expected_revision=0,experiment=True,unknowns=['Synthetic confirmed subset; no full semantic recall'],decision='SYNTHETIC',patches=[dict(id=r['target_segment_id'],before_sha256=rowsha(r),after=n)],reviewed={r['target_segment_id']:rowsha(n)},glossary_changes=[dict(file='terms.tsv',key='TERM-1',before=self.term,after=dict(self.term,en_preferred='Sigil'),coverage=dict(status='confirmed-subset',basis='synthetic judgment only',view_identity=self.e.snapshot()[0]['status']['view_identity'],ids=[r['target_segment_id']],confirmed_uses=[dict(id=r['target_segment_id'],before_sha256=rowsha(r),sense='synthetic seal artifact',decision_basis='fixture only',relation='confirmed-use',view_identity=self.e.snapshot()[0]['status']['view_identity'])]))])
 def test_consistent_views(self):
  p=self.e.prepare(self.plan());self.assertEqual(self.e._test_current_views(inspect_candidate=True)[0],0);self.e.publish(p);rev,rs,terms,plain,status=self.e._test_current_views(inspect_candidate=True);self.assertEqual(rev,1);self.assertEqual(rs['SU-000001-T0001']['en'],'The Sigil fell.');self.assertEqual(rs['SU-000001-T0002']['en'],'Seal the gate.');self.assertEqual(tsv_rows(terms['terms.tsv'])[0]['en_preferred'],'Sigil');self.assertIn(b'The Sigil fell.',plain)
 def test_conflicting_prepared_writers(self):
  a=self.e.prepare(self.plan());b=self.e.prepare(self.plan());self.e.publish(a)
  with self.assertRaises(Conflict):self.e.publish(b)
 def test_crash_before(self):
  p=self.e.prepare(self.plan())
  with self.assertRaises(RuntimeError):self.e.publish(p,'before')
  self.assertEqual(self.e._test_current_views(inspect_candidate=True)[0],0)
 def test_crash_after(self):
  p=self.e.prepare(self.plan())
  with self.assertRaises(RuntimeError):self.e.publish(p,'after')
  self.assertEqual(self.e._test_current_views(inspect_candidate=True)[0],1)
  with self.assertRaises(Conflict):self.e.publish(p)
 def test_unknown_coverage(self):
  p=self.plan();p['glossary_changes'][0]['coverage']['status']='unknown'
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_missing_review(self):
  p=self.plan();p['reviewed']={}
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_source_correction_bound(self):
  p=self.plan();p['glossary_changes']=[];n=p['patches'][0]['after'];n['zh_critical']=['new source'];p['reviewed'][n['target_segment_id']]=rowsha(n)
  with self.assertRaises(Conflict):self.e.prepare(p)
  p['source_corrections']={'s1':dict(before='source1',after='new source')};self.e.publish(self.e.prepare(p));self.assertEqual(self.e._test_current_views(inspect_candidate=True)[1][n['target_segment_id']]['zh_critical'],['new source'])
 def test_wrong_source_correction(self):
  p=self.plan();p['source_corrections']={'unknown':dict(before='x',after='y')}
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_stale_plan(self):
  p=self.plan();self.e.publish(self.e.prepare(p))
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_actual_deferred_note_dependency(self):
  # Import two reciprocal actual-format note rows, then attempt origin-only edit.
  digest=hashlib.sha256(b'Note text').hexdigest();r0=self.rows[3];r1=self.rows[4]
  r0['reader_note_refs']=[dict(after_target_id=r1['target_segment_id'],after_source_ids=r1['source_ids'],reader_sha256=digest)]
  r1['released_reader_notes']=[dict(origins=[dict(target_id=r0['target_segment_id'],source_ids=r0['source_ids'])],reader_sha256=digest,text='Note text')]
  h=self.e.snapshot()[0];h['base']=self.e._put('base',b''.join((enc(r)+'\n').encode() for r in self.rows));h['dependencies']=self.e._put('deps',enc(self.e.graph(self.rows)).encode());h['status']['view_identity']=view_identity(h);(self.e.root/'CURRENT').write_text(enc(h))
  p=self.plan()
  with self.assertRaises(Pending):self.e.prepare(p)
  p['reviewed'][r1['target_segment_id']]=rowsha(r1);self.e.publish(self.e.prepare(p));self.assertEqual(self.e._test_current_views(inspect_candidate=True)[0],1)
 def test_unresolved_active_views_block_candidate(self):
  p=self.plan();p['experiment']=False;p['unknowns']=['note uses not judged']
  with self.assertRaises(Pending):self.e.prepare(p)
  p['experiment']=True;prepared=self.e.prepare(p);self.e.publish(prepared)
  status=self.e.snapshot()[0]['status'];self.assertFalse(status['literarily_accepted']);self.assertEqual(status['kind'],'experiment')
 def test_new_annotation_edge_requires_review(self):
  p=self.plan();r0=p['patches'][0]['after'];r1=copy.deepcopy(self.rows[4]);digest=hashlib.sha256(b'Note').hexdigest()
  r0['reader_note_refs']=[dict(after_target_id=r1['target_segment_id'],after_source_ids=r1['source_ids'],reader_sha256=digest)]
  r1['released_reader_notes']=[dict(origins=[dict(target_id=r0['target_segment_id'],source_ids=r0['source_ids'])],reader_sha256=digest,text='Note')]
  p['patches'].append(dict(id=r1['target_segment_id'],before_sha256=rowsha(self.rows[4]),after=r1));p['reviewed'][r0['target_segment_id']]=rowsha(r0)
  with self.assertRaises(Pending):self.e.prepare(p)
  p['reviewed'][r1['target_segment_id']]=rowsha(r1);self.e.publish(self.e.prepare(p))
 def test_released_note_without_reciprocal_origin(self):
  p=self.plan();r=p['patches'][0]['after'];digest=hashlib.sha256(b'Invented note').hexdigest()
  r['released_reader_notes']=[dict(origins=[dict(target_id='SU-000000-T0001',source_ids=['missing'])],reader_sha256=digest,text='Invented note')];p['reviewed'][r['target_segment_id']]=rowsha(r)
  with self.assertRaises(Conflict):self.e.prepare(p)
 def test_default_reader_refuses_experiment_and_explicit_exposes_status(self):
  p=self.plan();p['experiment']=True;p['unknowns']=['unjudged annotation uses'];self.e.publish(self.e.prepare(p))
  with self.assertRaises(Pending):self.e._test_current_views()
  self.assertEqual(self.e._test_current_views(inspect_candidate=True)[4]['unknowns'],p['unknowns'])
if __name__=='__main__':unittest.main()
