import copy
from unittest.mock import patch
from test_system_store import SystemTests
from core import *
class ConsolidationTests(SystemTests):
 def test_glossary_only_reuses_english(self):
  h=self.e.snapshot()[0];p=self.plan();p['patches']=[];p['reviewed']={self.rows[3]['target_segment_id']:rowsha(self.rows[3])};g=p['glossary_changes'][0];g['after']=dict(g['before'],status='research');g['coverage']['ids']=[self.rows[3]['target_segment_id']]
  with patch.object(self.e,'plain',side_effect=AssertionError('unneeded rendering')):prepared=self.e.prepare(p)
  self.assertEqual(h['plain'],prepared['head']['plain']);self.assertFalse(self.e.metrics['english_rendered']);self.e.discard(prepared)
 def test_review_hash_computed_once_per_current_row(self):
  p=self.plan();prepared=self.e.prepare(p);self.assertEqual(self.e.metrics['review_row_hashes'],1);self.e.discard(prepared)
 def test_after_object_not_retained_by_reference(self):
  p=self.plan();prepared=self.e.prepare(p);p['patches'][0]['after']['en']='mutated externally';self.e.publish(prepared)
  self.assertEqual(self.e._test_current_views(True)[1]['SU-000001-T0001']['en'],'The Sigil fell.')
 def test_source_only_reuses_plain_and_keeps_old_review_basis(self):
  p=self.plan();p['glossary_changes']=[];old=self.rows[3];new=copy.deepcopy(old);new['zh_critical']=['fixed'];p['patches'][0]['after']=new;p['source_corrections']={'s1':{'before':'source1','after':'fixed'}};p['reviewed']={new['target_segment_id']:rowsha(new)}
  with patch.object(self.e,'plain',side_effect=AssertionError('source is not English')):prepared=self.e.prepare(p)
  self.e.publish(prepared);self.assertEqual(self.e._test_current_views(True)[1][new['target_segment_id']]['zh_critical'],['fixed'])

 def test_real_adapter_render_dependencies(self):
  h,state,base,rows,terms,vols=self.e.snapshot();i='SU-000001-T0001';before=self.e.plain(list(rows.values()),vols)
  release={'origins':[{'target_id':i,'source_ids':rows[i]['source_ids']}],'reader_sha256':'a'*64,'text':'Released note.'}
  cases=[('en','Different target.'),('reader_note','Local note.'),('reader_notes',['Local plural note.']),('chapter_end_reader_notes',['Chapter ending note.']),('reader_note_refs',[{'after_target_id':'SU-000001-T0002'}]),('released_reader_notes',[release]),('zh_critical',['Different source.']),('source_correction_metadata',{'test':True}),('presentation',{'test':'conservative invalidation'})]
  for field,value in cases:
   with self.subTest(field=field):
    new=dict(rows);new[i]=copy.deepcopy(rows[i]);new[i][field]=value
    rendered=self.e.plain(list(new.values()),vols);dirty=self.e.english_changed(rows,new,{i})
    if rendered!=before:self.assertTrue(dirty)
    if not dirty:self.assertEqual(rendered,before)
