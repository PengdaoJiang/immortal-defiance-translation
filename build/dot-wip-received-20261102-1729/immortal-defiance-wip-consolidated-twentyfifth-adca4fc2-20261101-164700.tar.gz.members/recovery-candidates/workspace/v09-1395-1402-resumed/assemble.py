from pathlib import Path
import json,csv,sys
b=Path(__file__).parent;d=json.loads((b/'source-reading.json').read_text());od=b/'candidates';od.mkdir(exist_ok=True)
titles={1395:'If the Soul Grieves',1396:'I Refuse!',1397:'Karmic Fire Rises in the Soul!',1398:'Cang Incense Burns, Its Smoke Like a War Beacon!',1399:'A Shocking Turn',1400:'The Fourth Awakening!',1401:'Nine Colors Become One!',1402:'The Heaven-Defiance Bead Transforms!'}
notes={1397:{31:'The source says 化作业障, “turn into karmic obstructions,” in this warning. That wording is retained; it has not been changed to “form a seed of karmic fire.” The statement remains the old Vermilion Bird’s warning, not an independently established rule.'},1399:{53:'The source says “outside Great Emperor Planet” here, whereas surrounding passages place the events on the planet. “Outside” is retained without reconciling the spectators’ location.'},1400:{16:'The source lists 赤橙红绿 here: “red, orange, red, and green.” The repeated red is retained. Nearby lists instead have yellow as the third color; this translation does not correct this list or determine the author’s intended color.'}}
for number, carrier_path in [(1401, 'local-surfaces-01/producer/carriers.jsonl'), (1402, 'local-surfaces-02/producer/carrier.jsonl')]:
 notes.setdefault(number,{})
 for line in (b/carrier_path).read_text().splitlines():
  carrier=json.loads(line); i=int(carrier['source_paragraph_id'].split('P')[1]); notes[number][i]=carrier['segment_notes']
notes[1402][41]='The source places the hidden bead “outside his body” and then describes its power erupting “within his body” in the same sentence. Both locations are retained; no movement between them or correction of either wording has been supplied.'
for n in map(int,sys.argv[1:]):
 u=f'SU-{n:06}';p=od/(u+'.json');assert not p.exists(),f'Refusing overwrite: {p}';ps=[p for p in d['paragraphs'] if p['source_unit_id']==u];en=(b/f'working/{n}-en.txt').read_text().splitlines();assert len(ps)==len(en) and all(en)
 ss=[]
 for i,(sp,e) in enumerate(zip(ps,en),1):
  s={'target_segment_id':f'{u}-T{i:04}','source_paragraph_ids':[sp['paragraph_id']],'en':e}
  if i in notes.get(n,{}):s['notes']=notes[n][i]
  ss.append(s)
 x={'schema_version':1,'source_unit_id':u,'source_critical_sha256':d['units'][u]['critical_sha256'],'status':'draft','chapter_title_en':titles[n],'notes':f'data/editorial/m5/local-20261030/v09-1395-1402/production-{u}.md','segments':ss};p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
with (b/'candidate-status.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for p in sorted(od.glob('SU-*.json')):
  x=json.loads(p.read_text());u=d['units'][x['source_unit_id']];w.writerow([u['source_unit_id'],'V09',u['declared_start'],'draft',u['critical_sha256'],'2026-10-30','Candidate validation only; M5 draft.'])
