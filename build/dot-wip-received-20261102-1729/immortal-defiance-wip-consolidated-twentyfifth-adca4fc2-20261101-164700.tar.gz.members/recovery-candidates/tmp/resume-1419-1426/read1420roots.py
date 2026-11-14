import json,sys
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
for f,stem,ns in [('TECHNIQUES','m5-eight-source-20261023',[23,112,438]),('ABILITIES','cultural-20261022',[41,161])]:
 v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes']);a=json.loads(Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}-adjudication/adjudication.json').read_text())
 for i in ns:
  r=d['item_records'][i];p=r['exact_current_projection'];print('\n###',f,i,'original',o)
  print('record',json.dumps({k:v for k,v in r.items() if k not in ['exact_current_projection','evidence_refs','actual_use_contexts','name_evidence','form_records']},ensure_ascii=False))
  print('item',json.dumps(p['item'],ensure_ascii=False));print('selection',json.dumps(p['selection'],ensure_ascii=False));print('selected',json.dumps([c for c in p['rendering_candidates'] if c['rendering_id']==r['selected_rendering_id']],ensure_ascii=False));print('A',json.dumps(a['item_adjudications'][i],ensure_ascii=False))
