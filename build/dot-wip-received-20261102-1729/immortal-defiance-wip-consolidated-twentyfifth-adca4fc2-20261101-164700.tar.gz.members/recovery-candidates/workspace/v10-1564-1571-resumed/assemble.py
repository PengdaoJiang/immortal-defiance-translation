from pathlib import Path
import json,hashlib,sys
p=Path(__file__).resolve().parent;us=json.loads((p/'source-units.json').read_text());titles={1564:'The Secret of the Nineteenth Level',1565:'The Starting Point',1566:'How It Came to Be',1567:'Beyond the Region',1568:'A Change in the Heavens',1569:'The Venerable of the Sealed Realm’s Mortal Ordeal',1570:'Fierce Battle',1571:'Killing One'}
for no in map(int,sys.argv[1:]):
 u=next(x for x in us if x['ordinal']==no);uid=u['source_unit_id'];en=(p/f'{uid}-en.txt').read_text().strip().split('\n\n');assert len(en)==u['paragraph_count'];f=p/(uid+'.json');assert not f.exists()
 x={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':u['critical_sha256'],'status':'draft','chapter_title_en':titles[no],'segments':[{'target_segment_id':f'{uid}-T{i:04}','source_paragraph_ids':[f'{uid}-P{i:04}'],'en':v} for i,v in enumerate(en,1)],'notes':'data/editorial/m5/local-20261031/v10-1564-1571/production-notes.md'}
 ns=json.loads((p/'segment-notes.json').read_text()) if (p/'segment-notes.json').exists() else {}
 for k,v in ns.get(str(no),{}).items():x['segments'][int(k)-1]['notes']=v
 f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');b=f.read_bytes();print(uid,len(b),hashlib.sha256(b).hexdigest().upper())
