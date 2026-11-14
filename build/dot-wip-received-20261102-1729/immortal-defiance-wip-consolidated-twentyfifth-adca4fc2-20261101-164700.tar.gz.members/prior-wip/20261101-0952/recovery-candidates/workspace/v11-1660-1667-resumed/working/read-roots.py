from pathlib import Path
import json,sys,hashlib
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
b=Path('../v11-1660-1667-resumed');want={'ABILITIES.cultural-20261022':['NOM-001572'],'PLACES.m5-three-existing-20261022':['NOM-001083']}
for stem,ids in want.items():
 base=Path('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+stem);v=base.with_name(base.name+'.producer.reading.json');h=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),v,h['path'],h['sha256'],h['bytes'])
 cp=base.with_name(base.name+'-counter')/'counter-review.json';ap=base.with_name(base.name+'-adjudication')/'adjudication.json';C=json.loads(cp.read_text());A=json.loads(ap.read_text())
 for i,r in enumerate(d['item_records']):
  if r['item_id'] not in ids:continue
  o={'P_file':h,'index':i,'P':r,'C_file':{'path':str(cp),'sha256':hashlib.sha256(cp.read_bytes()).hexdigest().upper()},'C':next(a for a in C['item_reviews'] if a['item_id']==r['item_id']),'A_file':{'path':str(ap),'sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper()},'A':next(a for a in A['item_adjudications'] if a['item_id']==r['item_id'])};f=b/'working'/f'{r["item_id"]}.json';f.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n');print(r['item_id'],stem,i,len(f.read_bytes()),list(r))
