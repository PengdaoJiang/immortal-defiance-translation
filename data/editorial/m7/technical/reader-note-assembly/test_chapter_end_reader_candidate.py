import importlib.util,json,sys,unittest,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('scripts.read_master_chapter',Path(__file__).with_name('read_master_chapter_candidate.py')); m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
from scripts.translation_presentation import PresentationError
from tests.test_m7_chapter_presentation import ChapterPresentationTests,heading,paragraph,lines
class ChapterEndTests(unittest.TestCase):
 def rows(self):return [heading('SU-001600','Chapter'),paragraph('SU-001600',1,'Opening',chapter_end_reader_notes=['Secret later text.']),paragraph('SU-001600',2,'Final prose.')]
 def test_origin_and_delayed_body(self):
  rows=self.rows(); tid=rows[1]['target_segment_id'];sha=m.note_digest('Secret later text.')
  page=m.render_master_chapter(lines(rows),'SU-001600').decode();early=page[:page.index('Final prose.')]
  self.assertIn('--lookup-note '+tid+' --note-sha256 '+sha,early);self.assertNotIn('Secret later text.',early)
  self.assertEqual(page.count('Secret later text.'),1);self.assertIn('href="#chapter-note-'+tid+'-'+sha+'"',early)
  self.assertIn('Secret later text.',m.lookup_master_note(lines(rows),tid,sha).decode())
 def test_reject_wrong_hash_and_original(self):
  rows=self.rows();tid=rows[1]['target_segment_id']
  for fn in (lambda:m.lookup_master_note(lines(rows),tid,'0'*64),lambda:m.lookup_master_original(lines(rows),tid)):
   with self.assertRaises(PresentationError):fn()
 def test_invalid_and_duplicate_notes(self):
  for value in ('bad',[],['Same','Same'],['Opening']):
   rows=self.rows();rows[1]['chapter_end_reader_notes']=value
   with self.assertRaises(PresentationError):m.lookup_master_note(lines(rows),rows[1]['target_segment_id'])
 def test_multiple_notes_exact_hash(self):
  rows=self.rows();rows[1]['chapter_end_reader_notes']=['First secret.','Second secret.'];tid=rows[1]['target_segment_id']
  answer=m.lookup_master_note(lines(rows),tid,m.note_digest('Second secret.')).decode()
  self.assertIn('Second secret.',answer);self.assertNotIn('First secret.',answer)
 def test_actual_frozen_chapter_end_notes(self):
  count=0
  for group in ('v11','v12'):
   a=json.loads((ROOT/f'data/editorial/m7/reader-notes/{group}/adjudication/job-01/disposition.json').read_bytes())
   if group=='v11': tids=a['selection']['chapter_end_owner_ids']
   else:tids=[p['target_id'] for p in a['placements'] if p['position']=='chapter-end' and not p['target_id'].endswith('-H')]
   for tid in tids:
    uid=tid[:9];doc=json.loads((ROOT/f'translation/en/units/{uid}.json').read_bytes());seg=doc['segments'][int(tid[-4:])-1]
    # Test original whole-field rows; replacement/partial sources are separately covered by exporter tests.
    if group=='v12':
     p=next(p for p in a['placements'] if p['target_id']==tid)
     if p.get('source',{}).get('path')!=f'translation/en/units/{uid}.json':continue
    body=seg['notes'];rows=[heading(uid,'Chapter'),paragraph(uid,int(tid[-4:]),seg['en'],chapter_end_reader_notes=[body])]
    answer=m.lookup_master_note(lines(rows),tid,m.note_digest(body)).decode();self.assertIn(html.escape(body).split('\n')[0],answer);count+=1
  self.assertGreater(count,400)
if __name__=='__main__':unittest.main(verbosity=1)
