from pathlib import Path
import json,csv,sys
b=Path(__file__).parent;d=json.loads((b/'source-reading.json').read_text());outdir=b/'later-candidates';outdir.mkdir(exist_ok=True)
for n in map(int,sys.argv[1:]):
 u=f'SU-{n:06}';ps=[p for p in d['paragraphs'] if p['source_unit_id']==u];en=(b/f'working/{n}-resolved-en.txt').read_text().splitlines();assert len(ps)==len(en) and all(en)
 title={1343:"Seven Sword Strokes Cleave Heaven's Mountain (IV)",1344:"Seven Sword Strokes Cleave Heaven's Mountain (Conclusion)",1345:'Legend…',1346:'The Pillar of Their Spirit Collapses!'}[n]
 ss=[{'target_segment_id':f'{u}-T{i:04}','source_paragraph_ids':[p['paragraph_id']],'en':e} for i,(p,e) in enumerate(zip(ps,en),1)]
 x={'schema_version':1,'source_unit_id':u,'source_critical_sha256':d['units'][u]['critical_sha256'],'status':'draft','chapter_title_en':title,'notes':f'data/editorial/m5/local-20261030/v09-1339-1346/production-{u}.md','segments':ss};(outdir/f'{u}.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
with (b/'later-status.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for p in sorted(outdir.glob('SU-*.json')):
  x=json.loads(p.read_text());u=d['units'][x['source_unit_id']];w.writerow([u['source_unit_id'],'V09',u['declared_start'],'draft',u['critical_sha256'],'2026-10-30T19:27:00Z','Candidate validation only; M5 draft.'])
