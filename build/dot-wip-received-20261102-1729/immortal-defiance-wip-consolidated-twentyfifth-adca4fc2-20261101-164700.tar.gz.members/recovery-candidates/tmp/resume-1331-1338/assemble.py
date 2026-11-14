from pathlib import Path
import json,hashlib,sys
r=Path('.');o=Path('[historical staging path omitted]');us=json.loads((o/'source-units.json').read_text())
for no in map(int,sys.argv[1:]):
 uid=f'SU-{no:06}';u=next(x for x in us if x['ordinal']==no);en=(o/f'{no}-work.txt').read_text().strip().split('\n\n');assert len(en)==u['paragraph_count'];roman={1334:'II',1335:'III',1336:'IV',1337:'V',1338:'VI'}[no]
 x={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':u['critical_sha256'],'status':'draft','chapter_title_en':f'Battle of the Flashing Thunder Clan! ({roman})','segments':[{'target_segment_id':f'{uid}-T{i:04}','source_paragraph_ids':[f'{uid}-P{i:04}'],'en':v} for i,v in enumerate(en,1)],'notes':'data/editorial/m5/local-20261030/v09-1331-1338/production-notes.md'}
 p=o/(uid+'.json');p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n'); print(uid,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper(),u['critical_sha256'],u['source_anchor_sha256'])
