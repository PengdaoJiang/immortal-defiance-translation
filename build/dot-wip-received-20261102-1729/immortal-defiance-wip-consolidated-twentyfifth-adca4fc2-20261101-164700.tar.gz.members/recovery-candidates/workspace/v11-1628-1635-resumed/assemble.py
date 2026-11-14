from pathlib import Path
import json,hashlib,sys
from note_input_validation import normalize_segment_notes
p=Path(__file__).resolve().parent;us=json.loads((p/'source-units.json').read_text());titles={1628:'The Seal Appears',1629:"An Immortal's Memories",1630:'The School of the Seven Ways',1631:'So Much for Immortals',1632:'The Tiger Roars over Mountains and Rivers',1633:'Unable to Dismount the Tiger',1634:'Silence!',1635:'A Bargain'}
ns=normalize_segment_notes(json.loads((p/'segment-notes.json').read_text()),{u['source_unit_id']:u['paragraph_count'] for u in us})
for no in map(int,sys.argv[1:]):
 u=next(x for x in us if x['ordinal']==no);uid=u['source_unit_id'];en=(p/f'{uid}-en.txt').read_text().strip().split('\n\n');assert len(en)==u['paragraph_count'];f=p/(uid+'.json');assert not f.exists()
 d={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':u['critical_sha256'],'status':'draft','chapter_title_en':titles[no],'segments':[],'notes':'data/editorial/m5/local-20261101/v11-1628-1635/production-notes.md'}
 for i,e in enumerate(en,1):
  pid=f'{uid}-P{i:04}';z={'target_segment_id':f'{uid}-T{i:04}','source_paragraph_ids':[pid],'en':e}
  if pid in ns:z['notes']=ns[pid]
  d['segments'].append(z)
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');bb=f.read_bytes();print(uid,len(bb),hashlib.sha256(bb).hexdigest().upper())
