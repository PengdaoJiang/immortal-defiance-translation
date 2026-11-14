from pathlib import Path
import json,hashlib,sys
p=Path('[historical staging path omitted]');us=json.loads((p/'source-units.json').read_text());titles={1411:'Sealing the Realm of Incense Worship!',1412:'A Hero Among Men!',1413:'Dreaming the Dao, Planting an Inner Devil',1414:'Perhaps That Day Will Come...',1415:'On the Eve of Departure',1416:'An Unshakable Resolve!',1417:'A Mad Idea!',1418:'Draw the Moon from the Well!'}
for no in map(int,sys.argv[1:]):
 u=next(x for x in us if x['ordinal']==no);uid=u['source_unit_id'];en=(p/f'{no}-work.txt').read_text().strip().split('\n\n');assert len(en)==u['paragraph_count']
 f=p/(uid+'.json');assert not f.exists(),'Do not overwrite an existing candidate; explicit revision required'
 x={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':u['critical_sha256'],'status':'draft','chapter_title_en':titles[no],'segments':[{'target_segment_id':f'{uid}-T{i:04}','source_paragraph_ids':[f'{uid}-P{i:04}'],'en':v} for i,v in enumerate(en,1)],'notes':'data/editorial/m5/local-20261030/v09-1411-1418/production-notes.md'}
 ns=json.loads((p/'segment-notes.json').read_text()) if (p/'segment-notes.json').exists() else {}
 for k,v in ns.get(str(no),{}).items():x['segments'][int(k)-1]['notes']=v
 f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');b=f.read_bytes();print(uid,len(b),hashlib.sha256(b).hexdigest().upper())
