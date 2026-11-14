import json,sys,hashlib
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
for f,inds in [('PERSONS',[63,74,180]),('TITLES',[210,316]),('ORGANIZATIONS',[79,100]),('PLACES',[128,136]),('ARTIFACTS',[91,195]),('0079',[41,51])]:
 stem='m5-eight-source-20261023' if f=='ARTIFACTS' else 'm5-three-existing-20261022' if f=='PLACES' else 'cultural-20261022';v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes']);ap=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}-adjudication/adjudication.json');a=json.loads(ap.read_text());print('\nORIGINAL',f,o,'A',len(ap.read_bytes()),hashlib.sha256(ap.read_bytes()).hexdigest().upper())
 for i in inds:
  r=d['item_records'][i];p=r['exact_current_projection'];print('ITEM',i,json.dumps(p['item'],ensure_ascii=False));print('SELECTION',json.dumps(p['selection'],ensure_ascii=False));print('DESIGN',json.dumps([c for c in p['rendering_candidates'] if c['rendering_id']==r['selected_rendering_id']],ensure_ascii=False));print('A',json.dumps(a['item_adjudications'][i],ensure_ascii=False))
