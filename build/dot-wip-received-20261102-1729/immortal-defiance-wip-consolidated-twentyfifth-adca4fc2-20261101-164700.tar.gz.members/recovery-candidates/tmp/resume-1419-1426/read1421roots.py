import json,sys
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
for f,inds in [('PERSONS',[14,35,76]),('TITLES',[62,87]),('CULTURE',[19,49,55]),('ARTIFACTS',[303,120]),('ALLUSIONS',[22]),('ORGANIZATIONS',[11,59,70]),('TECHNIQUES',[105])]:
 stem='m5-eight-source-20261023' if f in ['ARTIFACTS','TECHNIQUES'] else 'cultural-20261022';v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes']);a=json.loads(Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}-adjudication/adjudication.json').read_text())
 print('\nORIGINAL',f,o)
 for i in inds:
  r=d['item_records'][i];p=r['exact_current_projection'];print('\nITEM',i,json.dumps(p['item'],ensure_ascii=False));print('SELECTION',json.dumps(p['selection'],ensure_ascii=False));print('DESIGN',json.dumps([c for c in p['rendering_candidates'] if c['rendering_id']==r['selected_rendering_id']],ensure_ascii=False));print('A',json.dumps(a['item_adjudications'][i],ensure_ascii=False))
