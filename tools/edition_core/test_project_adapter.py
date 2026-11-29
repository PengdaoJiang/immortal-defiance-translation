import unittest,tempfile,json,copy
from pathlib import Path
from core import Core
from small_book_adapter import SmallBookAdapter
from session import Session
def AdaptedFieldStore(path,adapter):return Core(path,adapter=adapter)
def project_view(e,inspect_draft=False):
 s=Session(e,inspect_draft);return dict(native_draft=s.native_preview().unsafe_raw_bytes(),plain=s.english().unsafe_raw_bytes())
from core import rowsha,Pending,Conflict
class AdapterTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.project=self.root/'book';self.project.mkdir()
  doc=dict(title='The Paper Orchard',paragraphs=[dict(id='scene.a.p1',unit='opening',source_id='source.a.1',source='灯还亮着。',target='The lamp was still lit.',note='The light may be literal; no new allusion is established.'),dict(id='scene.a.p2',unit='opening',source_id='source.a.2',source='她没有回头。',target='She did not look back.'),dict(id='scene.b.p1',unit='return',source_id='source.b.1',source='那盏灯熄了。',target='That lamp had gone out.')])
  (self.project/'book.json').write_text(json.dumps(doc,ensure_ascii=False),encoding='utf-8');(self.project/'vocabulary.tsv').write_text('id\tsource\ttarget\nlight-object\t灯\tlamp\n',encoding='utf-8')
  self.adapter=SmallBookAdapter(self.project);self.e=AdaptedFieldStore(self.root/'store',self.adapter);self.e.import_project()
 def tearDown(self):self.t.cleanup()
 def plan(self):
  h,s,b,rows,t,v=self.e.snapshot();i='scene.a.p1';r=copy.deepcopy(rows[i]);r['en']='The lantern was still lit.'
  return dict(expected_revision=h['revision'],experiment=True,unknowns=['Synthetic fixture, no literary adjudication'],decision='ADAPTER-FIXTURE',patches=[dict(id=i,before_sha256=rowsha(rows[i]),after=r)],reviewed={i:rowsha(r)})
 def test_new_book_native_and_master_consistent(self):
  self.e.publish(self.e.prepare(self.plan()));view=project_view(self.e,inspect_draft=True);doc=json.loads(view['native_draft']);self.assertEqual(doc['status'],'unaccepted-draft');self.assertEqual(doc['paragraphs'][0]['target'],'The lantern was still lit.');self.assertIn(b'That lamp had gone out.',view['plain']);self.assertIn(b'no new allusion',view['plain']);self.assertIn(b'lantern',view['plain'])
  with self.assertRaises(Pending):project_view(self.e,)
 def test_changed_adapter_source_identity_refused(self):
  p=self.project/'book.json';doc=json.loads(p.read_bytes());doc['title']='Another Book';p.write_text(json.dumps(doc),encoding='utf-8');wrong=AdaptedFieldStore(self.e.root,SmallBookAdapter(self.project))
  with self.assertRaises(Conflict):project_view(wrong,inspect_draft=True)
 def test_unsupported_style_refused(self):
  p=self.plan();r=p['patches'][0]['after'];r['presentation']={'unknown':'style'};p['reviewed'][r['target_segment_id']]=rowsha(r)
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_missing_judgment_review_refused(self):
  p=self.plan();p['reviewed']={}
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_short_source_correction_preserves_input(self):
  original=(self.project/'book.json').read_bytes();p=self.plan();r=p['patches'][0]['after'];before=r['zh_critical'][0];r['zh_critical']=['灯仍亮着。'];p['source_corrections']={'source.a.1':dict(before=before,after=r['zh_critical'][0])};p['reviewed'][r['target_segment_id']]=rowsha(r)
  self.e.publish(self.e.prepare(p));v=project_view(self.e,inspect_draft=True);self.assertEqual(json.loads(v['native_draft'])['paragraphs'][0]['source'],'灯仍亮着。');self.assertEqual((self.project/'book.json').read_bytes(),original)

 def test_nontext_source_correction_rejected(self):
  p=self.plan();r=p['patches'][0]['after'];old=r['zh_critical'][0];r['zh_critical']=[True];p['source_corrections']={'source.a.1':dict(before=old,after=True)};p['reviewed'][r['target_segment_id']]=rowsha(r)
  with self.assertRaises(Conflict):self.e.prepare(p)

 def test_declared_dependency_add_delete_and_no_text_rescan(self):
  class LinkedAdapter(SmallBookAdapter):
   identity='small-book-linked-v1'
   dependency_fields=('linked_to',)
   allowed_fields=SmallBookAdapter.allowed_fields|{'linked_to'}
   def dependencies(self,records,validate_ids=None):
    self.calls=getattr(self,'calls',0)+1;by={r['target_segment_id']:r for r in records};self.validate_affected(by,validate_ids or set(by));graph={}
    for i,r in by.items():
     targets=r.get('linked_to',[])
     if not isinstance(targets,list):raise Conflict('links must be a list')
     for j in targets:
      if j not in by:raise Conflict('missing linked endpoint')
      graph.setdefault(i,[]).append(j);graph.setdefault(j,[]).append(i)
    return graph
  adapter=LinkedAdapter(self.project);e=AdaptedFieldStore(self.root/'linked',adapter);e.import_project();a='scene.a.p1';b='scene.a.p2'
  def plan(row,review_b=False):
   h,s,base,rows,t,v=e.snapshot();review={a:rowsha(row)}
   if review_b:review[b]=rowsha(rows[b])
   return dict(expected_revision=h['revision'],experiment=True,decision='LINK-GATE',patches=[dict(id=a,before_sha256=rowsha(rows[a]),after=row)],reviewed=review)
  added=copy.deepcopy(e.snapshot()[3][a]);added['linked_to']=[b]
  with self.assertRaises(Pending):e.prepare(plan(added))
  prepared=e.prepare(plan(added,True));self.assertEqual(prepared['closure'],2);e.publish(prepared);h=e.snapshot()[0];self.assertIn(b,json.loads(e.object_bytes(h['dependencies']))[a])
  with self.assertRaises(Pending):Session(e,True).native_preview()
  removed=copy.deepcopy(e.snapshot()[3][a]);removed.pop('linked_to')
  with self.assertRaises(Pending):e.prepare(plan(removed))
  prepared=e.prepare(plan(removed,True));self.assertEqual(prepared['closure'],2);e.publish(prepared);self.assertEqual(json.loads(e.object_bytes(e.snapshot()[0]['dependencies'])),{})
  calls=adapter.calls;text=copy.deepcopy(e.snapshot()[3][a]);text['en']+=' Draft.';e.publish(e.prepare(plan(text)));self.assertEqual(adapter.calls,calls)
 def test_dependency_declaration_required(self):
  class Missing(SmallBookAdapter):dependency_fields=None
  with self.assertRaises(Conflict):AdaptedFieldStore(self.root/'missing',Missing(self.project))
 def test_undeclared_link_field_refused_by_small_adapter(self):
  p=self.plan();r=p['patches'][0]['after'];r['linked_to']=['scene.a.p2'];p['reviewed'][r['target_segment_id']]=rowsha(r)
  with self.assertRaises(Pending):self.e.prepare(p)
 def test_changed_dependency_contract_refuses_reopen(self):
  class Different(SmallBookAdapter):dependency_fields=('reader_note',)
  other=AdaptedFieldStore(self.e.root,Different(self.project))
  with self.assertRaises(Conflict):project_view(other,inspect_draft=True)

 def test_unknown_native_link_not_silently_dropped(self):
  path=self.project/'book.json';doc=json.loads(path.read_bytes());doc['paragraphs'][0]['linked_to']=['scene.a.p2'];path.write_text(json.dumps(doc),encoding='utf-8');other=AdaptedFieldStore(self.root/'unknown-native',SmallBookAdapter(self.project))
  with self.assertRaises(Pending):other.import_project()

 def test_unified_session_chapter_notes_and_glossary(self):
  with self.assertRaises(Pending):Session(self.e)
  session=Session(self.e,True)
  self.assertIn(b'UNACCEPTED DRAFT',session.chapter('opening').preview_bytes())
  self.assertIn(b'no new allusion',session.note_lookup('scene.a.p1').preview_bytes())
  with self.assertRaises(Pending):session.note_lookup('scene.a.p1',True)
  self.assertIn(b'UNACCEPTED DRAFT',session.glossary('vocabulary.tsv').preview_bytes())
  self.assertEqual(session.source_overlay()['descriptor']['view_identity'],session.descriptor['view_identity'])
 def test_mutated_live_contract_refused(self):
  self.adapter.dependency_fields=('reader_note',)
  with self.assertRaises(Conflict):Session(self.e,True)
 def test_changed_render_contract_refused(self):
  class Different(SmallBookAdapter):english_ignored_fields=('en',)
  with self.assertRaises(Conflict):Core(self.e.root,adapter=Different(self.project))

 def test_initial_wrong_ignored_contract_refused(self):
  for field in ('en','reader_note','reader_notes','released_reader_notes','reader_note_refs','chapter_end_reader_notes','presentation','unit_id','kind','source_ids','target_segment_id','custom_output'):
   with self.subTest(field=field):
    class Wrong(SmallBookAdapter):english_ignored_fields=(field,)
    with self.assertRaises(Conflict):Core(self.root/('wrong-'+field),adapter=Wrong(self.project))
 def test_small_adapter_render_dependencies(self):
  h,state,base,rows,terms,vols=self.e.snapshot();i='scene.a.p1';before=self.e.plain(list(rows.values()),vols)
  for field,value in [('en','Different target.'),('reader_note','Different note.'),('unit_id','other-unit'),('zh_critical',['Different source.']),('source_correction_metadata',{'test':True})]:
   with self.subTest(field=field):
    new=dict(rows);new[i]=copy.deepcopy(rows[i]);new[i][field]=value
    rendered=self.e.plain(list(new.values()),vols);dirty=self.e.english_changed(rows,new,{i})
    if rendered!=before:self.assertTrue(dirty)
    if not dirty:self.assertEqual(rendered,before)
  # End-to-end note-only changes must update the plain master as well as chapter.
  p=self.plan();r=p['patches'][0]['after'];r['en']=rows[i]['en'];r['reader_note']='Different note.';p['reviewed'][i]=rowsha(r)
  self.e.publish(self.e.prepare(p));session=Session(self.e,True)
  self.assertIn(b'Different note.',session.english().unsafe_raw_bytes())
  self.assertIn(b'Different note.',session.chapter('opening').preview_bytes())
