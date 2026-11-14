"""Supplement P's preserved failed reader check using the exact installed successor."""
from pathlib import Path
import importlib.util,json,hashlib,sys,datetime,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from scripts import read_master_chapter as reader
from scripts.master_note_text import note_digest
from scripts.translation_presentation import PresentationError
EXPECTED='9864C66A4411D1657D46DBA48743EA96E5DFB0477F6686168DB7E904FA19B865'
SUCCESSOR='data/editorial/m7/reader-notes/reception/chapter-end-reader-successor-check.json'
assert hashlib.sha256((ROOT/'scripts/read_master_chapter.py').read_bytes()).hexdigest().upper()==EXPECTED
assert hashlib.sha256((ROOT/SUCCESSOR).read_bytes()).hexdigest().upper()=='785C735E941DF4E5DD7BFE7FB8D383224F2F3419A0C00140CBC2B645BEE3B2C2'
# Do not overwrite or erase initial failed evidence. Re-execute exact-current validators under new reader pin.
spec=importlib.util.spec_from_file_location('qa_initial_check',HERE/'check_candidate.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
base.OUT=HERE/'reader-successor'
base.OUT.mkdir(exist_ok=False)
base.main()
lines=(ROOT/'build/master/immortal-defiance.bilingual.jsonl').read_text(encoding='utf-8').splitlines()
rows=[json.loads(x) for x in lines];chapters={}
for line,row in zip(lines,rows):
 if row['kind']!='metadata':chapters.setdefault(row['target_segment_id'][:9],[]).append(line)
htmls={};checks=[]
for row in rows:
 if 'chapter_end_reader_notes' not in row:continue
 origin=row['target_segment_id'];uid=origin[:9]
 page=htmls.setdefault(uid,reader.render_master_chapter(chapters[uid],uid).decode('utf-8'))
 footer=page.index('<section><h2>Chapter notes</h2>')
 if origin.endswith('-H'): origin_html=page.split('<h1 id="'+origin+'">',1)[1].split('<section>',1)[0]
 else: origin_html=page.split('<p id="'+origin+'">',1)[1].split('</section>',1)[0]
 for value in row['chapter_end_reader_notes']:
  sha=note_digest(value);note_id='chapter-note-'+origin+'-'+sha;rendered=reader._note_html(value,(origin,))
  assert 'href="#'+note_id+'"' in origin_html
  assert '--lookup-note '+origin+' --note-sha256 '+sha in origin_html
  assert rendered not in origin_html and rendered not in page[:footer]
  assert page.count('id="'+note_id+'"')==1 and page.index('id="'+note_id+'"')>footer
  looked=reader.lookup_master_note(chapters[uid],origin,sha).decode('utf-8')
  assert rendered in looked and looked.count('<aside>')==1
  checks.append({'target_id':origin,'reader_sha256':sha})
assert len(checks)==477
negative=[]
for origin in ['SU-001681-T0051','SU-001927-H','SU-001927-T0038']:
 for mode in ['wrong-hash','unbound-original']:
  try:
   if mode=='wrong-hash':reader.lookup_master_note(chapters[origin[:9]],origin,'f'*64)
   else:reader.lookup_master_original(chapters[origin[:9]],origin)
  except PresentationError as e:negative.append({'origin':origin,'test':mode,'rejected':True,'reason':str(e)})
  else:raise AssertionError('invalid lookup accepted')
# Verify historical failed-input comparison: only the reader changed among initial fixed inputs.
old=json.loads((HERE/'input-manifest.json').read_bytes());drifts=[]
for r in old['inputs']:
 h=hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest().upper()
 if h!=r['sha256']:drifts.append({'path':r['path'],'before':r['sha256'],'after':h})
assert [x['path'] for x in drifts]==['scripts/read_master_chapter.py'],drifts
report={'task_id':'/root/prepare_final_qa_p','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'successor_reader_sha256':EXPECTED,'root_successor_evidence':base.ref(SUCCESSOR),'initial_reader_failure_evidence':base.ref('data/editorial/m7/final-qa/producer/chapter-end-blocker-evidence.json'),'old_failure_preserved':True,'changed_input_comparison':drifts,'all_chapter_end_origins':477,'neutral_origin_links':477,'no_early_note_body':477,'exact_chapter_end_single_body':477,'explicit_full_note_lookups':477,'tested_set_sha256':base.p.canonical_payload_sha256(checks),'negative_lookups':negative,'previous_blocker_closed':True,'canonical_rebuild_and_full_reader_run':'reader-successor/machine-evidence.json','new_literary_approval':False,'formal_outputs_written':False}
base.save('chapter-end-supplement.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))