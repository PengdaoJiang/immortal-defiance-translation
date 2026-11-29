import argparse
import json,time,tempfile,copy,hashlib
from pathlib import Path
from core import Core,rowsha,enc
from session import Session
from small_book_adapter import SmallBookAdapter
parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();repo=args.repo.resolve()
if args.report.exists():parser.error('report already exists; choose a new path')
report={'scope':'two explicit adapters; synthetic changes; no new literary acceptance','books':[]}
with tempfile.TemporaryDirectory(prefix='core-two-books-') as td:
 root=Path(td);project=root/'small';project.mkdir()
 doc={'title':'The Paper Orchard','paragraphs':[{'id':'scene.a.p1','unit':'opening','source_id':'source.a.1','source':'灯还亮着。','target':'The lamp was still lit.','note':'The light may be literal.'},{'id':'scene.a.p2','unit':'opening','source_id':'source.a.2','source':'她没有回头。','target':'She did not look back.'},{'id':'scene.b.p1','unit':'return','source_id':'source.b.1','source':'那盏灯熄了。','target':'That lamp had gone out.'}]}
 (project/'book.json').write_text(enc(doc),encoding='utf-8');(project/'vocabulary.tsv').write_text('id\tsource\ttarget\nlamp\t灯\tlamp\n',encoding='utf-8')
 for name,e,unit in [('real',Core(root/'real',repo),'SU-000001'),('small',Core(root/'small-store',adapter=SmallBookAdapter(project)),'opening')]:
  t=time.perf_counter();imported=e.import_project();import_seconds=time.perf_counter()-t;before=e.payload();t=time.perf_counter();s=Session(e,True);chapter=s.chapter(unit).preview_bytes();capture=time.perf_counter()-t
  if name=='real':assert s.english().unsafe_raw_bytes()==(e.repo/'translation/en/master/immortal-defiance.en.txt').read_bytes()
  h,state,base,rows,terms,v=e.snapshot();i=next(i for i,r in rows.items() if r['kind']=='paragraph' and 'presentation' not in r);new=copy.deepcopy(rows[i]);new['en']+=' [ISOLATED CONTRACT TEST]'
  graph=json.loads(e.object_bytes(h['dependencies']));closure={i};q=[i]
  while q:
   for j in graph.get(q.pop(),[]):
    if j not in closure:closure.add(j);q.append(j)
  reviewed={j:rowsha(new if j==i else rows[j]) for j in closure};plan=dict(expected_revision=0,experiment=True,unknowns=['mechanical test'],decision='CONTRACT-FIXTURE',patches=[dict(id=i,before_sha256=rowsha(rows[i]),after=new)],reviewed=reviewed)
  t=time.perf_counter();p=e.prepare(plan);prepare=time.perf_counter()-t;peak=e.payload();t=time.perf_counter();e.publish(p);publish=time.perf_counter()-t;t=time.perf_counter();after=Session(e,True);preview=after.chapter(unit).preview_bytes();read=time.perf_counter()-t
  assert b'ISOLATED CONTRACT TEST' in preview and b'UNACCEPTED DRAFT' in preview
  assert b'ISOLATED CONTRACT TEST' in after.english().unsafe_raw_bytes()
  report['books'].append(dict(book=name,imported=imported,import_seconds=import_seconds,initial_session_chapter_seconds=capture,prepare_seconds=prepare,publish_seconds=publish,updated_session_chapter_seconds=read,before_payload=before,prepared_payload=peak,after_payload=e.payload(),ratio=peak/before,contract=e.contract,chapter_bytes=len(preview)))
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=True,indent=2))
