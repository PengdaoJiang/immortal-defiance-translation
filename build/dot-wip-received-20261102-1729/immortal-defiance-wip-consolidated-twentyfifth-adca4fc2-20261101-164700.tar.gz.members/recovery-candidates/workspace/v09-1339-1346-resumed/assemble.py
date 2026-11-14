import json,csv,sys
from pathlib import Path
b=Path(__file__).parent;d=json.loads((b/'source-reading.json').read_text());issues={json.loads(x)['source_paragraph_id']:json.loads(x) for x in (b/'local-issues-01/producer/proposals.jsonl').read_text().splitlines()}
for n in map(int,sys.argv[1:]):
 u=f'SU-{n:06d}';ps=[r for r in d['paragraphs'] if r['source_unit_id']==u];en=(b/f'working/{n}-resolved-en.txt').read_text().splitlines();assert len(en)==len(ps) and all(en)
 title={1339:'Battle of the Flashing Thunder Clan! (VII)',1340:"Seven Sword Strokes Cleave Heaven's Mountain (I)",1341:"Seven Sword Strokes Cleave Heaven's Mountain (II)",1342:"Seven Sword Strokes Cleave Heaven's Mountain (III)"}[n]
 ss=[]
 for i,(p,e) in enumerate(zip(ps,en),1):
  r={'target_segment_id':f'{u}-T{i:04d}','source_paragraph_ids':[p['paragraph_id']],'en':e}
  if p['paragraph_id'] in issues:
   x=issues[p['paragraph_id']];assert e==x['target_en'];r['notes']=x['required_source_note']
  ss.append(r)
 out={'schema_version':1,'source_unit_id':u,'source_critical_sha256':d['units'][u]['critical_sha256'],'status':'draft','chapter_title_en':title,'notes':f'data/editorial/m5/local-20261030/v09-1339-1346/production-{u}.md','segments':ss}
 (b/f'candidates/{u}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (b/'candidate-status.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for p in sorted((b/'candidates').glob('SU-*.json')):
  x=json.loads(p.read_text());u=d['units'][x['source_unit_id']];w.writerow([u['source_unit_id'],'V09',u['declared_start'],'draft',u['critical_sha256'],'2026-10-30T19:00:00Z','Candidate mechanical validation only; no literary acceptance or formal installation.'])
